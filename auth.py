import hashlib
import os
import secrets
import smtplib
import ssl
import time
from email.message import EmailMessage
from functools import wraps
from urllib.parse import urlparse

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db
from forms import ForgotPasswordForm, RegisterForm, ResetPasswordForm

auth_bp = Blueprint("auth", __name__)
PASSWORD_RESET_TTL = 3600


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "info")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("attempts.dashboard"))

    error = None
    username = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username and password:
            conn = get_db()
            user = conn.execute(
                "SELECT id, name, username, password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()
            conn.close()

            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                session["name"] = user["name"]
                session["username"] = user["username"]
                return redirect(url_for("attempts.dashboard"))

        error = "Username or password is incorrect."

    return render_template("auth/login.html", error=error, username=username)


def _get_smtp_settings():
    smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_username = os.environ.get("SMTP_USERNAME", "").strip()
    smtp_password = os.environ.get("SMTP_PASSWORD", "")
    smtp_from = os.environ.get("SMTP_FROM", "").strip() or smtp_username
    app_base_url = os.environ.get("APP_BASE_URL", "").strip().rstrip("/")

    if not all((smtp_host, smtp_username, smtp_password, smtp_from, app_base_url)):
        raise RuntimeError("Password reset email settings are incomplete.")

    try:
        smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    except ValueError as exc:
        raise RuntimeError("SMTP_PORT must be a valid port number.") from exc

    try:
        parsed_base_url = urlparse(app_base_url)
        parsed_base_url.port
    except ValueError as exc:
        raise RuntimeError("APP_BASE_URL must be a valid absolute URL.") from exc

    is_local_url = parsed_base_url.hostname in ("localhost", "127.0.0.1", "::1")
    if (
        not 1 <= smtp_port <= 65535
        or parsed_base_url.scheme not in ("http", "https")
        or not parsed_base_url.netloc
        or parsed_base_url.username
        or parsed_base_url.password
        or parsed_base_url.query
        or parsed_base_url.fragment
        or (parsed_base_url.scheme != "https" and not is_local_url)
    ):
        raise RuntimeError("Password reset email settings are invalid.")

    return smtp_host, smtp_port, smtp_username, smtp_password, smtp_from, app_base_url


def _send_password_reset_email(email, reset_url, smtp_settings):
    smtp_host, smtp_port, smtp_username, smtp_password, smtp_from, _ = smtp_settings
    message = EmailMessage()
    message["Subject"] = "Reset your ArmstrongLab password"
    message["From"] = smtp_from
    message["To"] = email
    message.set_content(
        "We received a request to reset your ArmstrongLab password.\n\n"
        f"Use this link within one hour to choose a new password:\n{reset_url}\n\n"
        "If you did not request a reset, you can ignore this email."
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as smtp:
        smtp.ehlo()
        smtp.starttls(context=ssl.create_default_context())
        smtp.ehlo()
        smtp.login(smtp_username, smtp_password)
        smtp.send_message(message)


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    form = ForgotPasswordForm()

    if form.validate_on_submit():
        try:
            smtp_settings = _get_smtp_settings()
        except RuntimeError as exc:
            current_app.logger.error("Password reset email configuration error: %s", exc)
            return render_template(
                "auth/forgot_password.html",
                form=form,
                error="Password reset is not configured. Please contact the site administrator.",
            )

        email = form.email.data.strip().lower()
        conn = get_db()
        try:
            user = conn.execute(
                "SELECT id FROM users WHERE lower(email) = ?",
                (email,),
            ).fetchone()
        finally:
            conn.close()

        if user:
            token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
            expires_at = int(time.time()) + PASSWORD_RESET_TTL

            conn = get_db()
            try:
                conn.execute(
                    """
                    INSERT INTO password_reset_tokens (user_id, token_hash, expires_at)
                    VALUES (?, ?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET
                        token_hash = excluded.token_hash,
                        expires_at = excluded.expires_at
                    """,
                    (user["id"], token_hash, expires_at),
                )
                conn.commit()
            finally:
                conn.close()

            reset_path = url_for("auth.reset_password", token=token)
            reset_url = f"{smtp_settings[5]}{reset_path}"
            try:
                _send_password_reset_email(email, reset_url, smtp_settings)
            except (OSError, smtplib.SMTPException):
                current_app.logger.exception("Failed to send a password reset email.")
                conn = get_db()
                try:
                    conn.execute(
                        "DELETE FROM password_reset_tokens WHERE user_id = ? AND token_hash = ?",
                        (user["id"], token_hash),
                    )
                    conn.commit()
                finally:
                    conn.close()

        return render_template(
            "auth/forgot_password.html",
            form=form,
            submitted=True,
        )

    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    conn = get_db()
    try:
        reset_token = conn.execute(
            "SELECT user_id, expires_at FROM password_reset_tokens WHERE token_hash = ?",
            (token_hash,),
        ).fetchone()
    finally:
        conn.close()

    if not reset_token or reset_token["expires_at"] <= int(time.time()):
        flash("This password reset link is invalid or has expired.", "error")
        return redirect(url_for("auth.forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        conn = get_db()
        try:
            conn.execute("BEGIN IMMEDIATE")
            reset_token = conn.execute(
                """
                SELECT user_id FROM password_reset_tokens
                WHERE token_hash = ? AND expires_at > ?
                """,
                (token_hash, int(time.time())),
            ).fetchone()

            if not reset_token:
                conn.rollback()
                flash("This password reset link is invalid or has expired.", "error")
                return redirect(url_for("auth.forgot_password"))

            conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (generate_password_hash(form.password.data), reset_token["user_id"]),
            )
            conn.execute(
                "DELETE FROM password_reset_tokens WHERE user_id = ? AND token_hash = ?",
                (reset_token["user_id"], token_hash),
            )
            conn.commit()
        finally:
            if conn.in_transaction:
                conn.rollback()
            conn.close()

        flash("Your password has been reset. You can now log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", form=form)


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    # Already logged in? No need to register again
    if session.get("user_id"):
        return redirect(url_for("attempts.dashboard"))

    form = RegisterForm()

    if form.validate_on_submit():
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (name, email, contact, username, password_hash) VALUES (?, ?, ?, ?, ?)",
                (
                    form.name.data.strip(),
                    form.email.data.strip().lower(),
                    form.contact.data.strip(),
                    form.username.data.strip(),
                    generate_password_hash(form.password.data),
                ),
            )
            conn.commit()
        finally:
            conn.close()
        return redirect(url_for("auth.register_success"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/register/success")
def register_success():
    return render_template("auth/register_success.html")