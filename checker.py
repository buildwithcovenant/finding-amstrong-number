from flask import Blueprint, jsonify, render_template, request, session

from auth import login_required
from db import get_db
from armstrong_logic import (
    MAX_DIGITS, MAX_NUMBER, MAX_RANGE_SPAN,
    find_armstrong, armstrong_working, is_armstrong,
)

checker_bp = Blueprint("checker", __name__, url_prefix="/checker")

TEMPLATE = "checker/amstrong_checker.html"


def save_attempt(user_id, attempt_type, result, min_value=None, max_value=None, number_checked=None):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO attempts (user_id, attempt_type, min_value, max_value, number_checked, result) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, attempt_type, min_value, max_value, number_checked, result),
        )
        conn.commit()
    finally:
        conn.close()


def parse_whole_number(value):
    """Returns an int, or None if the value isn't a non-negative whole number."""
    text = "" if value is None else str(value).strip()
    if text.isascii() and text.isdigit():
        return int(text)
    return None


def error(message):
    return jsonify(ok=False, error=message), 400


@checker_bp.route("/")
@login_required
def index():
    return render_template(TEMPLATE)


@checker_bp.route("/range", methods=["POST"])
@login_required
def check_range():
    data = request.get_json(silent=True) or {}
    min_value = parse_whole_number(data.get("min"))
    max_value = parse_whole_number(data.get("max"))

    if min_value is None or max_value is None:
        return error("Use non-negative whole numbers only.")
    if min_value > max_value:
        return error(f"Min: {min_value} / Max: {max_value}. Min must be less than or equal to Max.")
    if max_value > MAX_NUMBER:
        return error(f"Numbers can have at most {MAX_DIGITS} digits.")
    if max_value - min_value > MAX_RANGE_SPAN:
        return error(f"Search up to {MAX_RANGE_SPAN:,} numbers at a time (Max minus Min).")

    found = find_armstrong(min_value, max_value)

    summary = f"{len(found)} found" + (": " + ", ".join(map(str, found)) if found else "")
    save_attempt(session["user_id"], "range", summary, min_value=min_value, max_value=max_value)

    return jsonify(ok=True, min=min_value, max=max_value, found=found, total=len(found))


@checker_bp.route("/single", methods=["POST"])
@login_required
def check_single():
    data = request.get_json(silent=True) or {}
    number = parse_whole_number(data.get("number"))

    if number is None:
        return error("Use non-negative whole numbers only.")
    if number > MAX_NUMBER:
        return error(f"Numbers can have at most {MAX_DIGITS} digits.")

    power, working = armstrong_working(number)
    match = is_armstrong(number)

    save_attempt(session["user_id"], "single",
                 "Armstrong" if match else "Not Armstrong", number_checked=number)

    return jsonify(ok=True, number=number, power=power, digits=power,
                   working=working, is_armstrong=match)