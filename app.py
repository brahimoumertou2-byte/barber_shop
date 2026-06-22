from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for

from database import Database


app = Flask(__name__)
app.secret_key = "change-this-secret-key"
db = Database()
database_ready, database_error = db.initialize()
ADMIN_PASSWORD = "BRAHIM@@"


SERVICES = [
    "Classic Haircut",
    "Skin Fade",
    "Beard Trim",
    "Haircut + Beard",
    "Hot Towel Shave",
    "Kids Haircut",
]


def admin_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please enter the admin password first.", "error")
            return redirect(url_for("admin_login"))
        return route_function(*args, **kwargs)

    return wrapper


@app.route("/")
def home():
    if not database_ready:
        flash(f"Database setup error: {database_error}", "error")

    reviews, error = db.get_reviews(limit=6)
    if error:
        flash(f"Database error: {error}", "error")

    return render_template("index.html", services=SERVICES, reviews=reviews)


@app.route("/book", methods=["POST"])
def book_appointment():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    service = request.form.get("service", "").strip()
    appointment_date = request.form.get("appointment_date", "").strip()
    appointment_time = request.form.get("appointment_time", "").strip()

    if not all([name, phone, service, appointment_date, appointment_time]):
        flash("Please fill in all appointment fields.", "error")
        return redirect(url_for("home") + "#appointment")

    if service not in SERVICES:
        flash("Please choose a valid service.", "error")
        return redirect(url_for("home") + "#appointment")

    saved, error = db.create_appointment(
        name, phone, service, appointment_date, appointment_time
    )

    if not saved:
        flash(f"Database error: {error}", "error")
        return redirect(url_for("home") + "#appointment")

    return render_template("success.html", name=name, appointment_date=appointment_date)


@app.route("/review", methods=["POST"])
def add_review():
    name = request.form.get("review_name", "").strip()
    rating = request.form.get("rating", "").strip()
    comment = request.form.get("comment", "").strip()

    if not all([name, rating, comment]):
        flash("Please fill in your name, rating, and comment.", "error")
        return redirect(url_for("home") + "#reviews")

    try:
        rating_value = int(rating)
    except ValueError:
        flash("Please choose a valid star rating.", "error")
        return redirect(url_for("home") + "#reviews")

    if rating_value < 1 or rating_value > 5:
        flash("Star rating must be between 1 and 5.", "error")
        return redirect(url_for("home") + "#reviews")

    saved, error = db.create_review(name, rating_value, comment)

    if not saved:
        flash(f"Database error: {error}", "error")
        return redirect(url_for("home") + "#reviews")

    flash("Thank you for your review.", "success")
    return redirect(url_for("home") + "#reviews")


@app.route("/admin")
@admin_required
def admin():
    search = request.args.get("search", "").strip()
    appointments, error = db.get_appointments(search)
    reviews, reviews_error = db.get_reviews()

    if error:
        flash(f"Database error: {error}", "error")
    if reviews_error:
        flash(f"Database error: {reviews_error}", "error")

    return render_template(
        "admin.html",
        appointments=appointments,
        reviews=reviews,
        search=search,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Welcome to the admin dashboard.", "success")
            return redirect(url_for("admin"))

        flash("Wrong admin password.", "error")

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("admin_login"))


@app.route("/admin/delete/<int:appointment_id>", methods=["POST"])
@admin_required
def delete_appointment(appointment_id):
    deleted, error = db.delete_appointment(appointment_id)

    if deleted:
        flash("Appointment deleted successfully.", "success")
    else:
        flash(f"Database error: {error}", "error")

    return redirect(url_for("admin"))


@app.route("/admin/review/delete/<int:review_id>", methods=["POST"])
@admin_required
def delete_review(review_id):
    deleted, error = db.delete_review(review_id)

    if deleted:
        flash("Review deleted successfully.", "success")
    else:
        flash(f"Database error: {error}", "error")

    return redirect(url_for("admin") + "#reviews-admin")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
