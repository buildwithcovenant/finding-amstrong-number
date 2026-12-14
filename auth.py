import os
from functools import wraps

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db
from forms import RegisterForm

auth_bp = Blueprint("auth", __name__)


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
                "SELECT id, name, email, username, password_hash FROM users WHERE username = ?",
                (username,),
            ).fetchone()
            conn.close()

            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                session["name"] = user["name"]
                session["email"] = user["email"]
                session["username"] = user["username"]
                return redirect(url_for("attempts.dashboard"))

        error = "Username or password is incorrect."

    return render_template("auth/login.html", error=error, username=username)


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