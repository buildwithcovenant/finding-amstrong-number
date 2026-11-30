from flask import Blueprint

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def home():
    return "Home page"

@main_bp.route("/contact")
def contact():
    return "Contact page"

@main_bp.route("/feedback")
def feedback():
    return "Feedback page"