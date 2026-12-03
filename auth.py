from flask import Blueprint, render_template, redirect, url_for
from werkzeug.security import generate_password_hash

from db import get_db
from forms import RegisterForm

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login")
def login():
    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        conn = get_db()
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
        conn.close()
        return redirect(url_for("auth.register_success"))

    return render_template("auth/register.html", form=form)
    
@auth_bp.route("/register/success")
def register_success():
    return render_template("auth/register_success.html")
