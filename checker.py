from flask import Blueprint, render_template

checker_bp = Blueprint("checker", __name__, url_prefix="/checker")

@checker_bp.route("/")
def index():
    return render_template("checker/amstrong_checker.html")    

