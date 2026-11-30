from flask import Blueprint

checker_bp = Blueprint("checker", __name__, url_prefix="/checker")

@checker_bp.route("/")
def index():
    return "Checker page"

