"""Student controller for scholarship browsing, applications, and history routes."""

from flask import Blueprint, flash, redirect, render_template, request, session

from controllers.auth_helpers import student_required
from models.scholarship_model import get_category_filter_options
from models.student_model import (
    get_student_scholarship_history,
    get_browse_scholarship_records,
    get_scholarships_for_apply_select,
    get_student_scholarship_applications,
    insert_scholarship_application,
    validate_scholarship_application_form,
)

student_bp = Blueprint("student_bp", __name__)


@student_bp.get("/student/scholarships")
# Handles the corresponding HTTP request and returns its response.
@student_required
def student_scholarships():
    user_id = session.get("user_id")
    search_scholarship_name = request.args.get("search_scholarship_name", "").strip()
    category = request.args.get("category", "").strip()
    amount = request.args.get("amount", "").strip()
    scholarships = get_browse_scholarship_records(
        user_id,
        scholarship_name_search=search_scholarship_name,
        category_filter=category,
        amount_filter=amount,
    )
    category_options = get_category_filter_options()
    return render_template(
        "student_scholarships.html",
        user_name=session.get("user_name"),
        scholarships=scholarships,
        category_options=category_options,
        search_scholarship_name=search_scholarship_name,
        selected_category=category,
        selected_amount=amount,
    )


@student_bp.route("/student/scholarships/apply", methods=["GET", "POST"])
# Handles the corresponding HTTP request and returns its response.
@student_required
def apply_for_scholarship():
    user_id = session.get("user_id")

    if request.method == "GET":
        selected_scholarship_id = request.args.get("scholarship_id", "").strip()
        available_scholarships = get_scholarships_for_apply_select(user_id)
        return render_template(
            "student_application_form.html",
            user_name=session.get("user_name"),
            available_scholarships=available_scholarships,
            selected_scholarship_id=selected_scholarship_id,
            application_reason="",
        )

    scholarship_id = request.form.get("scholarship_id", "").strip()
    application_reason = request.form.get("application_reason", "").strip()
    errors = validate_scholarship_application_form(
        user_id, scholarship_id, application_reason
    )
    if errors:
        for error in errors:
            flash(error, "error")
        available_scholarships = get_scholarships_for_apply_select(user_id)
        return render_template(
            "student_application_form.html",
            user_name=session.get("user_name"),
            available_scholarships=available_scholarships,
            selected_scholarship_id=scholarship_id,
            application_reason=application_reason,
        )

    insert_scholarship_application(user_id, int(scholarship_id), application_reason)
    flash("Scholarship application submitted successfully.", "success")
    return redirect("/student/applications")


@student_bp.get("/student/applications")
# Handles the corresponding HTTP request and returns its response.
@student_required
def student_applications():
    user_id = session.get("user_id")
    applications = get_student_scholarship_applications(user_id)
    return render_template(
        "student_applications.html",
        user_name=session.get("user_name"),
        applications=applications,
    )


@student_bp.get("/student/history")
# Handles the corresponding HTTP request and returns its response.
@student_required
def student_history():
    history_records = get_student_scholarship_history(session.get("user_id"))
    return render_template("student_history.html", user_name=session.get("user_name"), history_records=history_records)
