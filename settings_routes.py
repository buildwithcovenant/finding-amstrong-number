import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from auth import login_required
from db import get_db
from forms import AddressForm, DeleteProfileForm, ProfileSettingsForm

settings_bp = Blueprint("settings", __name__)


def _get_profile(user_id):
    conn = get_db()
    try:
        return conn.execute(
            """
            SELECT id, name, email, contact, username, password_hash
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()
    finally:
        conn.close()


def _get_addresses(user_id):
    conn = get_db()
    try:
        return conn.execute(
            """
            SELECT id, street, city, state, postal_code, country
            FROM addresses
            WHERE user_id = ?
            ORDER BY id
            """,
            (user_id,),
        ).fetchall()
    finally:
        conn.close()


def _validate_profile_values(form, user_id):
    email = form.email.data.strip().lower()
    username = form.username.data.strip()
    conn = get_db()
    try:
        email_user = conn.execute(
            "SELECT id FROM users WHERE lower(email) = ? AND id != ?",
            (email, user_id),
        ).fetchone()
        username_user = conn.execute(
            "SELECT id FROM users WHERE username = ? AND id != ?",
            (username, user_id),
        ).fetchone()
    finally:
        conn.close()

    if email_user:
        form.email.errors.append("An account with this email already exists.")
    if username_user:
        form.username.errors.append("This username is already taken.")
    return not email_user and not username_user


@settings_bp.route("/settings", methods=["GET", "POST"])
@login_required
def index():
    user_id = session["user_id"]
    profile = _get_profile(user_id)
    if profile is None:
        session.clear()
        flash("Your account could not be found. Please log in again.", "error")
        return redirect(url_for("auth.login"))

    profile_form = ProfileSettingsForm()
    address_form = AddressForm()
    delete_form = DeleteProfileForm()

    if request.method == "POST":
        if profile_form.validate_on_submit() and _validate_profile_values(profile_form, user_id):
            conn = get_db()
            try:
                conn.execute(
                    """
                    UPDATE users
                    SET name = ?, email = ?, contact = ?, username = ?
                    WHERE id = ?
                    """,
                    (
                        profile_form.name.data.strip(),
                        profile_form.email.data.strip().lower(),
                        profile_form.contact.data.strip(),
                        profile_form.username.data.strip(),
                        user_id,
                    ),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                conn.rollback()
                flash("Those profile details are already in use.", "error")
                return redirect(url_for("settings.index"))
            finally:
                conn.close()

            session["name"] = profile_form.name.data.strip()
            session["username"] = profile_form.username.data.strip()
            flash("Your profile changes have been saved.", "success")
            return redirect(url_for("settings.index"))

        flash("Please correct the profile errors below.", "error")
    else:
        profile_form.name.data = profile["name"]
        profile_form.email.data = profile["email"]
        profile_form.contact.data = profile["contact"]
        profile_form.username.data = profile["username"]

    return render_template(
        "settings/settings.html",
        profile=profile,
        addresses=_get_addresses(user_id),
        profile_form=profile_form,
        address_form=address_form,
        delete_form=delete_form,
    )


@settings_bp.route("/settings/addresses", methods=["POST"])
@login_required
def add_address():
    form = AddressForm()
    if not form.validate_on_submit():
        flash("Please complete every required address field.", "error")
        return redirect(url_for("settings.index"))

    conn = get_db()
    try:
        conn.execute(
            """
            INSERT INTO addresses (user_id, street, city, state, postal_code, country)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                form.street.data.strip(),
                form.city.data.strip(),
                form.state.data.strip(),
                form.postal_code.data.strip() or None,
                form.country.data.strip(),
            ),
        )
        conn.commit()
    finally:
        conn.close()

    flash("Address added.", "success")
    return redirect(url_for("settings.index"))


@settings_bp.route("/settings/addresses/<int:address_id>", methods=["POST"])
@login_required
def edit_address(address_id):
    form = AddressForm()
    if not form.validate_on_submit():
        flash("Please complete every required address field.", "error")
        return redirect(url_for("settings.index"))

    conn = get_db()
    try:
        cursor = conn.execute(
            """
            UPDATE addresses
            SET street = ?, city = ?, state = ?, postal_code = ?, country = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                form.street.data.strip(),
                form.city.data.strip(),
                form.state.data.strip(),
                form.postal_code.data.strip() or None,
                form.country.data.strip(),
                address_id,
                session["user_id"],
            ),
        )
        conn.commit()
    finally:
        conn.close()

    if cursor.rowcount == 0:
        flash("That address could not be found.", "error")
    else:
        flash("Address updated.", "success")
    return redirect(url_for("settings.index"))


@settings_bp.route("/settings/addresses/<int:address_id>/delete", methods=["POST"])
@login_required
def delete_address(address_id):
    conn = get_db()
    try:
        cursor = conn.execute(
            "DELETE FROM addresses WHERE id = ? AND user_id = ?",
            (address_id, session["user_id"]),
        )
        conn.commit()
    finally:
        conn.close()

    if cursor.rowcount == 0:
        flash("That address could not be found.", "error")
    else:
        flash("Address deleted.", "success")
    return redirect(url_for("settings.index"))


@settings_bp.route("/settings/delete", methods=["POST"])
@login_required
def delete_profile():
    form = DeleteProfileForm()
    profile = _get_profile(session["user_id"])

    if profile is None:
        session.clear()
        flash("Your account could not be found. Please log in again.", "error")
        return redirect(url_for("auth.login"))

    if not form.validate_on_submit() or not check_password_hash(
        profile["password_hash"], form.password.data
    ):
        flash("Enter your current password to delete your profile.", "error")
        return redirect(url_for("settings.index"))

    conn = get_db()
    try:
        conn.execute("DELETE FROM users WHERE id = ?", (session["user_id"],))
        conn.commit()
    finally:
        conn.close()

    session.clear()
    flash("Your profile has been deleted.", "success")
    return redirect(url_for("auth.login"))
