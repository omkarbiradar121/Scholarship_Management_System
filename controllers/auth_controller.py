"""Authentication controller for student registration, login, and logout routes."""

from flask import Blueprint, flash, redirect, render_template, request, session

from models.user_model import authenticate_user, create_student_user, get_user_by_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
# Handles the corresponding HTTP request and returns its response.
def register():
    if request.method == "GET":
        return render_template("register.html")

    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip()
    password = (request.form.get("password") or "").strip()
    student_id = (request.form.get("student_id") or "").strip()

    if not name or not email or not password or not student_id:
        flash("All fields are required.", "error")
        return render_template("register.html")

    if "@" not in email:
        flash("Please enter a valid email address.", "error")
        return render_template("register.html")

    if get_user_by_email(email):
        flash("Email already registered.", "error")
        return render_template("register.html")

    create_student_user(name, email, password, student_id)
    flash('Registration successful. Please <strong>login</strong> to continue.', "success")
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
# Handles the corresponding HTTP request and returns its response.
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = (request.form.get("email") or "").strip()
    password = request.form.get("password") or ""

    if not email or not password:
        flash("Email and password are required.", "error")
        return render_template("login.html")

    user = authenticate_user(email, password)
    if user is None:
        flash("Invalid email or password.", "error")
        return render_template("login.html")

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    session["role"] = user["role"]

    if user["role"] == "Scholarship Officer":
        return redirect("/admin/dashboard")
    if user["role"] == "Student":
        return redirect("/student/dashboard")


@auth_bp.get("/logout")
# Handles the corresponding HTTP request and returns its response.
def logout():
    session.clear()
    session.modified = True
    return redirect("/login")
