"""Admin MVC controller for scholarship management and application workflow routes."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from controllers.auth_helpers import admin_required
from models.admin_model import (
    get_admin_scholarship_history,
    approve_application_request, get_all_application_requests,
    get_approved_application_requests, grant_scholarship_application,
    reject_application_request,
)
from models.scholarship_model import (
    get_category_filter_options,
    get_scholarship_records,
    get_scholarship_by_id,
    delete_scholarship,
    insert_scholarship_record,
    update_scholarship,
    validate_scholarship_form,
)

admin_bp = Blueprint("admin_bp", __name__)


@admin_bp.get("/admin/scholarships")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def admin_scholarships():
    search_scholarship_name = request.args.get("search_scholarship_name", "").strip()
    category = request.args.get("category", "").strip()
    amount = request.args.get("amount", "").strip()
    scholarships = get_scholarship_records(
        scholarship_name_search=search_scholarship_name,
        category_filter=category,
        amount_filter=amount,
    )
    category_options = get_category_filter_options()
    return render_template(
        "admin_scholarships.html",
        user_name=session.get("user_name"),
        scholarships=scholarships,
        category_options=category_options,
        search_scholarship_name=search_scholarship_name,
        selected_category=category,
        selected_amount=amount,
    )

@admin_bp.route("/admin/scholarships/add", methods=["GET", "POST"])
# Handles the corresponding HTTP request and returns its response.
@admin_required
def add_scholarship():
    if request.method == "GET":
        return render_template(
            "admin_add_scholarship.html",
            user_name=session.get("user_name"),
            form_data={"scholarship_name": "", "category": "", "amount": "", "eligibility": "", "status": ""},
        )

    scholarship_name = request.form.get("scholarship_name")
    category = request.form.get("category")
    amount = request.form.get("amount")
    eligibility = request.form.get("eligibility")
    status = request.form.get("status")

    errors = validate_scholarship_form(
        scholarship_name, category, amount, eligibility, status
    )
    if errors:
        for error in errors:
            flash(error, "error")
        return render_template(
            "admin_add_scholarship.html",
            user_name=session.get("user_name"),
            form_data={"scholarship_name": scholarship_name or "", "category": category or "", "amount": amount or "", "eligibility": eligibility or "", "status": status or ""},
        )

    insert_scholarship_record(
        scholarship_name.strip(),
        category.strip(),
        amount.strip(),
        eligibility.strip(),
        status.strip(),
    )
    flash("Scholarship added successfully.", "success")
    return redirect("/admin/scholarships")


@admin_bp.route("/admin/scholarships/<int:scholarship_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_scholarship(scholarship_id):
    scholarship = get_scholarship_by_id(scholarship_id)
    if scholarship is None:
        flash("Scholarship not found.", "error")
        return redirect("/admin/scholarships")

    if request.method == "GET":
        return render_template("admin_edit_scholarship.html", user_name=session.get("user_name"), scholarship=scholarship, form_data=scholarship)

    form_data = {
        "scholarship_name": request.form.get("scholarship_name", ""),
        "category": request.form.get("category", ""),
        "amount": request.form.get("amount", ""),
        "eligibility": request.form.get("eligibility", ""),
        "status": request.form.get("status", ""),
    }
    errors = validate_scholarship_form(
        form_data["scholarship_name"], form_data["category"], form_data["amount"],
        form_data["eligibility"], form_data["status"],
    )
    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("admin_edit_scholarship.html", user_name=session.get("user_name"), scholarship=scholarship, form_data=form_data)

    update_scholarship(
        scholarship_id, form_data["scholarship_name"].strip(), form_data["category"].strip(),
        form_data["amount"].strip(), form_data["eligibility"].strip(),
        form_data["status"].strip(),
    )
    flash("Scholarship updated successfully.", "success")
    return redirect("/admin/scholarships")


@admin_bp.post("/admin/scholarships/<int:scholarship_id>/delete")
@admin_required
def delete_scholarship_route(scholarship_id):
    deleted, result = delete_scholarship(scholarship_id)
    if deleted:
        flash("Scholarship deleted successfully.", "success")
    elif result == "has_records":
        flash(
            "This scholarship cannot be deleted because application or history records are associated with it.",
            "error",
        )
    else:
        flash("Scholarship not found.", "error")
    return redirect(url_for("admin_bp.admin_scholarships"))


@admin_bp.get("/admin/application-requests")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def admin_application_requests():
    requests_list = get_all_application_requests()
    return render_template("admin_application_requests.html", user_name=session.get("user_name"), requests=requests_list)


@admin_bp.get("/admin/scholarship-processing")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def admin_scholarship_processing():
    approved_requests = get_approved_application_requests()
    return render_template("admin_scholarship_processing.html", user_name=session.get("user_name"), approved_requests=approved_requests)


@admin_bp.get("/admin/history")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def admin_history():
    history_records = get_admin_scholarship_history()
    return render_template("admin_history.html", user_name=session.get("user_name"), history_records=history_records)


@admin_bp.post("/admin/application-requests/<int:request_id>/approve")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def approve_request(request_id):
    success, result = approve_application_request(request_id)
    if success:
        flash("Scholarship application approved.", "success")
    elif result == "completed":
        flash("Completed scholarship applications cannot be modified.", "error")
    elif result == "not_found":
        flash("Scholarship application not found.", "error")
    else:
        flash("This scholarship application can no longer be modified.", "error")
    return redirect("/admin/application-requests")


@admin_bp.post("/admin/application-requests/<int:request_id>/reject")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def reject_request(request_id):
    success, result = reject_application_request(request_id)
    if success:
        flash("Scholarship application rejected.", "success")
    elif result == "completed":
        flash("Completed scholarship applications cannot be modified.", "error")
    elif result == "not_found":
        flash("Scholarship application not found.", "error")
    else:
        flash("This scholarship application can no longer be modified.", "error")
    return redirect("/admin/application-requests")


@admin_bp.post("/admin/scholarship-processing/<int:request_id>/grant")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def grant_request(request_id):
    success, result = grant_scholarship_application(request_id)
    if success:
        flash("Scholarship granted successfully.", "success")
    elif result == "completed":
        flash("Completed scholarship applications cannot be modified.", "error")
    elif result == "not_found":
        flash("Scholarship application not found.", "error")
    else:
        flash("This scholarship application can no longer be modified.", "error")
    return redirect("/admin/scholarship-processing")
