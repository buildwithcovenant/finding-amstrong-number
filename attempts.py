from flask import Blueprint, render_template, request, session

from attempts_store import get_attempts_page, get_latest_discoveries, get_stats, page_items
from auth import login_required

attempts_bp = Blueprint("attempts", __name__)

@attempts_bp.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    return render_template(
        "dashboard/dashboard.html",
        stats=get_stats(user_id),
        discoveries=get_latest_discoveries(user_id),
    )

@attempts_bp.route("/attempts")
@login_required
def index():
    user_id = session["user_id"]

    attempt_type = request.args.get("type")
    if attempt_type not in ("single", "range"):
        attempt_type = None
    page = request.args.get("page", 1, type=int)

    data = get_attempts_page(user_id, attempt_type, page)
    return render_template(
        "attempts/attempts.html",
        stats=get_stats(user_id),
        data=data,
        attempt_type=attempt_type,
        page_items=page_items(data["page"], data["pages"]),
    )
