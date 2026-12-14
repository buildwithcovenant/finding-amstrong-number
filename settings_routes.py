from flask import Blueprint, render_template, request

settings_bp = Blueprint("settings", __name__)

DEFAULT_PROFILE = {
    "full_name": "Maya Patel",
    "email": "maya.patel@example.com",
    "phone": "+1 415 555 0132",
    "username": "maya_numbers",
    "role": "Student",
}

DEFAULT_ADDRESSES = [
    {
        "label": "Home · Primary",
        "line1": "42 Cedar Lane, Apt 3B",
        "line2": "San Francisco, CA 94107, United States",
    },
    {
        "label": "School",
        "line1": "280 Learning Way",
        "line2": "San Francisco, CA 94103, United States",
    },
]


@settings_bp.route("/settings", methods=["GET", "POST"])
def index():
    profile = DEFAULT_PROFILE.copy()
    status_message = "Your profile is up to date."

    if request.method == "POST":
        profile["full_name"] = request.form.get("full_name", profile["full_name"]).strip() or profile["full_name"]
        profile["email"] = request.form.get("email", profile["email"]).strip() or profile["email"]
        profile["phone"] = request.form.get("phone", profile["phone"]).strip() or profile["phone"]
        profile["username"] = request.form.get("username", profile["username"]).strip() or profile["username"]
        status_message = "Profile changes saved."

    return render_template(
        "settings/settings.html",
        profile=profile,
        addresses=DEFAULT_ADDRESSES,
        status_message=status_message,
    )