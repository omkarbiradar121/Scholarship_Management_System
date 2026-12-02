"""Student dashboard, scholarship browsing, application, and history model operations."""

from datetime import date

from models import fetch_records, insert_record
from models.scholarship_model import get_category_filter_options


def get_student_dashboard_stats(user_id):
    params = {"user_id": user_id}
    total_applications = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications WHERE student_id = :user_id",
        params,
    )[0][0]
    approved_applications = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications "
        "WHERE student_id = :user_id AND status = 'Approved'",
        params,
    )[0][0]
    granted_scholarships = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications "
        "WHERE student_id = :user_id AND status = 'Completed'",
        params,
    )[0][0]
    if granted_scholarships == 0:
        granted_scholarships = fetch_records(
            "SELECT COUNT(*) FROM scholarship_history "
            "WHERE student_id = :user_id AND status = 'Completed'",
            params,
        )[0][0]
    active_applications = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications "
        "WHERE student_id = :user_id AND status IN ('Pending', 'Approved')",
        params,
    )[0][0]

    return {
        "total_applications": int(total_applications),
        "approved_applications": int(approved_applications),
        "granted_scholarships": int(granted_scholarships),
        "active_applications": int(active_applications),
    }


def get_current_scholarship_application_status(user_id):
    rows = fetch_records(
        "SELECT scholarship_applications.id, scholarships.scholarship_name, "
        "scholarship_applications.application_date, scholarship_applications.status "
        "FROM scholarship_applications "
        "JOIN scholarships ON scholarship_applications.scholarship_id = scholarships.id "
        "WHERE scholarship_applications.student_id = :user_id "
        "AND scholarship_applications.status IN ('Pending', 'Approved') "
        "ORDER BY scholarship_applications.application_date DESC, "
        "scholarship_applications.id DESC",
        {"user_id": user_id},
    )

    applications = []
    for row in rows:
        row_id, scholarship_name, application_date, status = row
        if hasattr(application_date, "strftime"):
            application_date = application_date.strftime("%Y-%m-%d")
        else:
            application_date = str(application_date)
        applications.append(
            {
                "id": int(row_id),
                "scholarship_name": scholarship_name,
                "application_date": application_date,
                "status_label": status,
                "status_class": str(status).lower(),
            }
        )
    return applications


def get_browse_scholarship_records(
    user_id, scholarship_name_search="", category_filter="", amount_filter=""
):
    applied_rows = fetch_records(
        "SELECT scholarship_id FROM scholarship_applications "
        "WHERE student_id = :user_id AND status IN ('Pending', 'Approved')",
        {"user_id": user_id},
    )
    applied_ids = {int(row[0]) for row in applied_rows}

    conditions = []
    params = {}
    search = (scholarship_name_search or "").strip()
    category = (category_filter or "").strip()
    amount = (amount_filter or "").strip()

    if search:
        conditions.append("LOWER(scholarship_name) LIKE :search")
        params["search"] = f"%{search.lower()}%"
    if category and category not in ("all", "All Categories"):
        conditions.append("category = :category")
        params["category"] = category
    amount_conditions = {
        "under_3000": "amount < 3000",
        "Under $3,000": "amount < 3000",
        "3000_5000": "amount >= 3000 AND amount <= 5000",
        "$3,000 - $5,000": "amount >= 3000 AND amount <= 5000",
        "over_5000": "amount > 5000",
        "Over $5,000": "amount > 5000",
    }
    if amount and amount not in ("all", "All Amounts"):
        amount_condition = amount_conditions.get(amount)
        if amount_condition:
            conditions.append(amount_condition)

    query = (
        "SELECT id, scholarship_name, category, amount, eligibility, status "
        "FROM scholarships"
    )
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY id ASC"

    rows = fetch_records(query, params)
    records = []
    for row in rows:
        row_id, scholarship_name, category, amount, eligibility, status = row
        numeric_amount = float(amount)
        is_active = status != "Inactive"
        is_applied = int(row_id) in applied_ids
        records.append(
            {
                "id": int(row_id),
                "scholarship_name": scholarship_name,
                "category": category,
                "amount": numeric_amount,
                "amount_formatted": f"₹{numeric_amount:,.2f}",
                "eligibility": eligibility,
                "status_label": "Inactive" if not is_active else "Active",
                "status_class": "inactive" if not is_active else "active",
                "is_active": bool(is_active),
                "is_applied": bool(is_applied),
                "can_apply": bool(is_active and not is_applied),
            }
        )
    return records


def get_scholarships_for_apply_select(user_id):
    rows = fetch_records(
        "SELECT id, scholarship_name, category, amount FROM scholarships "
        "WHERE status != 'Inactive' AND id NOT IN ("
        "SELECT scholarship_id FROM scholarship_applications "
        "WHERE student_id = :user_id AND status IN ('Pending', 'Approved')"
        ") ORDER BY scholarship_name ASC",
        {"user_id": user_id},
    )
    return [
        {
            "id": int(row[0]),
            "scholarship_name": row[1],
            "category": row[2],
            "amount": float(row[3]),
        }
        for row in rows
    ]


def validate_scholarship_application_form(user_id, scholarship_id, application_reason):
    scholarship_id = (scholarship_id or "").strip()
    application_reason = (application_reason or "").strip()
    errors = []

    if not scholarship_id:
        errors.append("Please select a scholarship.")
    else:
        scholarship_rows = fetch_records(
            "SELECT id, status FROM scholarships WHERE id = :scholarship_id",
            {"scholarship_id": scholarship_id},
        )
        if not scholarship_rows or scholarship_rows[0][1] == "Inactive":
            errors.append("Selected scholarship is not available.")
        else:
            existing_rows = fetch_records(
                "SELECT 1 FROM scholarship_applications "
                "WHERE student_id = :user_id AND scholarship_id = :scholarship_id "
                "AND status IN ('Pending', 'Approved') LIMIT 1",
                {"user_id": user_id, "scholarship_id": scholarship_id},
            )
            if existing_rows:
                errors.append("You have already applied for this scholarship.")

    if not application_reason:
        errors.append("Application reason is required.")
    return errors


def insert_scholarship_application(user_id, scholarship_id, application_reason):
    return insert_record(
        "INSERT INTO scholarship_applications "
        "(student_id, scholarship_id, application_date, status, application_reason) "
        "VALUES (:student_id, :scholarship_id, :application_date, :status, :application_reason)",
        {
            "student_id": user_id,
            "scholarship_id": scholarship_id,
            "application_date": date.today().isoformat(),
            "status": "Pending",
            "application_reason": application_reason.strip(),
        },
    )


def get_student_scholarship_applications(user_id):
    rows = fetch_records(
        "SELECT scholarship_applications.id, scholarships.scholarship_name, "
        "scholarship_applications.application_date, scholarship_applications.status "
        "FROM scholarship_applications "
        "JOIN scholarships ON scholarship_applications.scholarship_id = scholarships.id "
        "WHERE scholarship_applications.student_id = :user_id "
        "ORDER BY scholarship_applications.application_date DESC, "
        "scholarship_applications.id DESC",
        {"user_id": user_id},
    )
    applications = []
    for row in rows:
        row_id, scholarship_name, application_date, status = row
        if hasattr(application_date, "strftime"):
            application_date = application_date.strftime("%Y-%m-%d")
        else:
            application_date = str(application_date)
        applications.append(
            {
                "id": int(row_id),
                "scholarship_name": scholarship_name,
                "application_date": application_date,
                "status_label": status,
                "status_class": str(status).lower(),
            }
        )
    return applications


def get_student_scholarship_history(user_id):
    rows = fetch_records(
        "SELECT sh.id, s.scholarship_name, sh.processed_date, sh.status "
        "FROM scholarship_history sh "
        "JOIN scholarships s ON sh.scholarship_id = s.id "
        "WHERE sh.student_id = :user_id "
        "ORDER BY sh.processed_date DESC, sh.id DESC",
        {"user_id": user_id},
    )
    history = []
    for row in rows:
        row_id, scholarship_name, processed_date, status = row
        completed_date = processed_date.strftime("%Y-%m-%d") if hasattr(processed_date, "strftime") else str(processed_date)
        history.append({
            "id": int(row_id),
            "scholarship_name": scholarship_name,
            "completed_date": completed_date,
            "status_label": status,
            "status_class": str(status).lower(),
        })
    return history
