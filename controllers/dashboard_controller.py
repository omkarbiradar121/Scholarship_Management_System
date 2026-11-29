"""Dashboard controller for role-specific overview pages."""

from flask import Blueprint, render_template, session

from controllers.auth_helpers import admin_required, student_required
from models.admin_model import get_admin_dashboard_stats, get_recent_application_requests
from models.student_model import (
    get_current_scholarship_application_status,
    get_student_dashboard_stats,
)

dashboard_bp = Blueprint("dashboard_bp", __name__)


@dashboard_bp.get("/admin/dashboard")
# Handles the corresponding HTTP request and returns its response.
@admin_required
def admin_dashboard():
    stats = get_admin_dashboard_stats()
    recent_requests = get_recent_application_requests()
    return render_template(
        "admin_dashboard.html",
        user_name=session.get("user_name"),
        stats=stats,
        recent_requests=recent_requests,
    )


@dashboard_bp.get("/student/dashboard")
# Handles the corresponding HTTP request and returns its response.
@student_required
def student_dashboard():
    user_id = session.get("user_id")
    user_name = session.get("user_name")
    stats = get_student_dashboard_stats(user_id)
    current_applications = get_current_scholarship_application_status(user_id)
    return render_template(
        "student_dashboard.html",
        user_name=user_name,
        stats=stats,
        current_applications=current_applications,
    )