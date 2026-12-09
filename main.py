from flask import Blueprint, flash, redirect, render_template, request, url_for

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

        if not message:
            flash("Please write a message before submitting.", "error")
            return render_template("main/feedback.html")

        # TODO: save to database here once db schema is ready
        flash("Thank you! Your feedback has been submitted.", "success")
        return redirect(url_for("main.feedback_success"))

    return render_template("main/feedback.html")


@main_bp.route("/feedback/success")
def feedback_success():
    return render_template("main/feedback_success.html")