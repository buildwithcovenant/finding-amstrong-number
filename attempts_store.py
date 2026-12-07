import re
from datetime import datetime

from armstrong_logic import armstrong_working
from db import get_db

PER_PAGE = 5

SINGLE_MATCH = "Armstrong" 

TYPE_LABELS = {"single": "Single number", "range": "Range"}


def get_stats(user_id):
    
    conn = get_db()
    try:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(attempt_type = 'single' AND result = ?), 0) AS matches,
                COALESCE(SUM(attempt_type = 'range'), 0) AS ranges
            FROM attempts
            WHERE user_id = ?
            """,
            (SINGLE_MATCH, user_id),
        ).fetchone()
    finally:
        conn.close()
    return {"total": row["total"], "matches": row["matches"], "ranges": row["ranges"]}


def get_latest_discoveries(user_id, limit=3):
    conn = get_db()
    try:
        rows = conn.execute(
            """
            SELECT number_checked, result FROM attempts
            WHERE user_id = ? AND attempt_type = 'single'
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    finally:
        conn.close()

    discoveries = []
    for row in rows:
        number = row["number_checked"]
        _, working = armstrong_working(number)
        discoveries.append({
            "number": number,
            "calculation": working.split(" = ")[0],
            "is_match": row["result"] == SINGLE_MATCH,
        })
    return discoveries


def _format_input(row):
    if row["attempt_type"] == "single":
        return str(row["number_checked"])
    return f"{row['min_value']} \u2013 {row['max_value']}"


def _format_result(row):
    result = row["result"]
    if row["attempt_type"] == "single":
        return "Armstrong number" if result == SINGLE_MATCH else "Not Armstrong"

    found = re.match(r"\s*(\d+) found", result)
    return f"{found.group(1)} found" if found else result


def _format_when(created_at):

    try:
        moment = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return None, str(created_at)
    text = f"{moment:%b} {moment.day}, {moment:%Y} \u00b7 {moment:%H:%M}"
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ"), text


def get_attempts_page(user_id, attempt_type, page, per_page=PER_PAGE):

    conn = get_db()
    try:
        total = conn.execute(
            """
            SELECT COUNT(*) FROM attempts
            WHERE user_id = ? AND (? IS NULL OR attempt_type = ?)
            """,
            (user_id, attempt_type, attempt_type),
        ).fetchone()[0]

        pages = max(1, -(-total // per_page))  # ceiling division
        page = min(max(page, 1), pages)

        rows = conn.execute(
            """
            SELECT * FROM (
                SELECT id, attempt_type, min_value, max_value, number_checked,
                       result, created_at,
                       ROW_NUMBER() OVER (ORDER BY id) AS seq
                FROM attempts
                WHERE user_id = ?
            )
            WHERE (? IS NULL OR attempt_type = ?)
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (user_id, attempt_type, attempt_type, per_page, (page - 1) * per_page),
        ).fetchall()
    finally:
        conn.close()

    attempts = []
    for row in rows:
        iso, when_text = _format_when(row["created_at"])
        attempts.append({
            "seq": row["seq"],
            "type_label": TYPE_LABELS[row["attempt_type"]],
            "input_text": _format_input(row),
            "result_text": _format_result(row),
            "iso": iso,
            "when_text": when_text,
        })

    return {
        "attempts": attempts,
        "total": total,
        "page": page,
        "pages": pages,
        "first": (page - 1) * per_page + 1 if total else 0,
        "last": (page - 1) * per_page + len(attempts),
    }


def page_items(page, pages):

    if pages <= 5:
        return list(range(1, pages + 1))

    shown = {1, pages, page - 1, page, page + 1}
    if page <= 2:
        shown |= {2, 3}
    if page >= pages - 1:
        shown |= {pages - 2, pages - 1}

    items = []
    previous = 0
    for number in sorted(n for n in shown if 1 <= n <= pages):
        if previous and number - previous > 1:
            items.append(None)
        items.append(number)
        previous = number
    return items