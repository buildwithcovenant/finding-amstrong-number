from flask import Blueprint

attempts_bp = Blueprint("attempts", __name__)

@attempts_bp.route("/dashboard")
def dashboard():
    return "Dashboard page"

@attempts_bp.route("/attempts")
def index():
    return "Attempt page"
