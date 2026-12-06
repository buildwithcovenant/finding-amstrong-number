from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, ValidationError
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp

from db import get_db
class RegisterForm(FlaskForm):
    name = StringField("Full name", validators=[
        DataRequired(message="Please enter your full name."),
        Length(min=2, max=100, message="Name must be 2 to 100 characters")
    ])

    email = StringField("Email address", validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Enter a  valid email")
    ])

    contact = StringField("Phone Number", validators=[
        DataRequired(message="Please enter your phone number."),
        Regexp(r"^\+?[0-9_]+$", message="Enter a valid phone number with country code.")
    ])

    username = StringField("Username", validators=[
        DataRequired(message="Please choose a username."),
        Length(min=3, max=20, message="Username must be 3 to 20 charracters"),
        Regexp(r"^[A-Za-z0-9_]+$", message="Use letters, numbers and underscores only.")
    ])

    password = PasswordField("Password", validators=[
        DataRequired(message="Please create a password"),
        Length(min=8, message="Password must be at least 8 characters long.")
    ])

    confirm_password = PasswordField("Confirm Password", validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo("password", message="Passwords do not match")
    ])

    def validate_username(self, field):
        conn = get_db()
        row = conn.execute("SELECT id FROM users WHERE username = ?", (field.data,)).fetchone()
        conn.close()
        if row:
            raise ValidationError("This username is already taken.")

    def validate_email(self, field):
        field.data = field.data.strip().lower()
        conn = get_db()
        try:
            row = conn.execute(
                "SELECT id FROM users WHERE lower(email) = ?",
                (field.data,),
            ).fetchone()
        finally:
            conn.close()
        if row:
            raise ValidationError("An account with this email already exists.")


class ForgotPasswordForm(FlaskForm):
    email = StringField("Email address", validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Enter a valid email address."),
    ])


class ResetPasswordForm(FlaskForm):
    password = PasswordField("New password", validators=[
        DataRequired(message="Please create a password."),
        Length(min=8, message="Password must be at least 8 characters long."),
    ])

    confirm_password = PasswordField("Confirm new password", validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo("password", message="Passwords do not match."),
    ])