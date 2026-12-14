from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from db import get_db

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    return render_template("main/home.html")


@main_bp.route("/contact")
def contact():
    return render_template("main/contact.html")


@main_bp.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        try:
            rating = int(request.form.get("rating", ""))
        except (TypeError, ValueError):
            rating = None

        if not name or not email or not message:
            flash("Please enter your name, email, and message.", "error")
            return render_template("main/feedback.html")

        if rating is None or not 1 <= rating <= 5:
            flash("Please choose a rating from 1 to 5.", "error")
            return render_template("main/feedback.html")

        conn = get_db()
        try:
            conn.execute(
                """
                INSERT INTO feedback (user_id, name, email, rating, message)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    session.get("user_id"),
                    name,
                    email,
                    rating,
                    message,
                ),
            )
            conn.commit()
        finally:
            conn.close()
        flash("Thank you! Your feedback has been submitted.", "success")
        return redirect(url_for("main.feedback_success"))

    return render_template("main/feedback.html")


@main_bp.route("/feedback/success")
def feedback_success():
    return render_template("main/feedback_success.html")