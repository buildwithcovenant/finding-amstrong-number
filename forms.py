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
        Email(message="Enter a valid email")
    ])

    contact = StringField("Phone Number", validators=[
        DataRequired(message="Please enter your phone number."),
        Length(max=30, message="Phone number is too long."),
        Regexp(
            r"^\+?[0-9][0-9 ()-]{5,24}$",
            message="Enter a valid phone number with country code."
        )
    ])

    username = StringField("Username", validators=[
        DataRequired(message="Please choose a username."),
        Length(min=3, max=20, message="Username must be 3 to 20 characters"),
        Regexp(
            r"^[A-Za-z0-9_]+$",
            message="Use letters, numbers and underscores only."
        )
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
        try:
            row = conn.execute(
                "SELECT id FROM users WHERE username = ?",
                (field.data,)
            ).fetchone()
        finally:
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
            raise ValidationError(
                "An account with this email already exists."
            )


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


class ProfileSettingsForm(FlaskForm):
    name = StringField("Full name", validators=[
        DataRequired(message="Please enter your full name."),
        Length(min=2, max=100, message="Name must be 2 to 100 characters."),
    ])

    email = StringField("Email address", validators=[
        DataRequired(message="Please enter your email address."),
        Email(message="Enter a valid email address."),
        Length(max=254, message="Email address is too long."),
    ])

    contact = StringField("Phone number", validators=[
        DataRequired(message="Please enter your phone number."),
        Length(max=30, message="Phone number is too long."),
        Regexp(
            r"^\+?[0-9][0-9 ()-]{5,24}$",
            message="Enter a valid phone number.",
        ),
    ])

    username = StringField("Username", validators=[
        DataRequired(message="Please choose a username."),
        Length(min=3, max=20, message="Username must be 3 to 20 characters."),
        Regexp(
            r"^[A-Za-z0-9_]+$",
            message="Use letters, numbers and underscores only.",
        ),
    ])


class AddressForm(FlaskForm):
    street = StringField("Street address", validators=[
        DataRequired(message="Please enter a street address."),
        Length(max=200, message="Street address is too long."),
    ])

    city = StringField("City", validators=[
        DataRequired(message="Please enter a city."),
        Length(max=100, message="City is too long."),
    ])

    state = StringField("State / region", validators=[
        DataRequired(message="Please enter a state or region."),
        Length(max=100, message="State or region is too long."),
    ])

    postal_code = StringField("Postal code", validators=[
        Length(max=20, message="Postal code is too long."),
    ])

    country = StringField("Country", validators=[
        DataRequired(message="Please enter a country."),
        Length(max=100, message="Country is too long."),
    ])


class DeleteProfileForm(FlaskForm):
    password = PasswordField("Confirm with your password", validators=[
        DataRequired(message="Enter your password to delete your account."),
    ])
