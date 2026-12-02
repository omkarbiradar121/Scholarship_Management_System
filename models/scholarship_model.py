"""Scholarship validation, catalog queries, and persistence operations."""

import math

from models import delete_record, fetch_records, insert_record, update_record


def validate_scholarship_form(scholarship_name, category, amount, eligibility, status):
    scholarship_name = (scholarship_name or "").strip()
    category = (category or "").strip()
    amount = (amount or "").strip()
    eligibility = (eligibility or "").strip()
    status = (status or "").strip()

    errors = []
    if not scholarship_name:
        errors.append("Scholarship name is required.")
    if not category:
        errors.append("Category is required.")
    if not amount:
        errors.append("Amount is required.")
    else:
        try:
            numeric_amount = float(amount)
            if not math.isfinite(numeric_amount) or numeric_amount < 0:
                errors.append("Amount must be a valid number.")
        except ValueError:
            errors.append("Amount must be a valid number.")
    if not eligibility:
        errors.append("Eligibility is required.")
    if not status:
        errors.append("Status is required.")
    elif status not in ("Active", "Inactive"):
        errors.append("Please select a valid status.")

    return errors


def create_scholarship(scholarship_name, category, amount, eligibility, status):
    return insert_record(
        "INSERT INTO scholarships "
        "(scholarship_name, category, amount, eligibility, status) "
        "VALUES (:scholarship_name, :category, :amount, :eligibility, :status)",
        {
            "scholarship_name": scholarship_name,
            "category": category,
            "amount": float(amount),
            "eligibility": eligibility,
            "status": status,
        },
    )


def insert_scholarship_record(scholarship_name, category, amount, eligibility, status):
    return create_scholarship(scholarship_name, category, amount, eligibility, status)


def update_scholarship(scholarship_id, scholarship_name, category, amount, eligibility, status):
    return update_record(
        "UPDATE scholarships SET scholarship_name = :scholarship_name, category = :category, "
        "amount = :amount, eligibility = :eligibility, status = :status "
        "WHERE id = :id",
        {
            "id": scholarship_id,
            "scholarship_name": scholarship_name,
            "category": category,
            "amount": float(amount),
            "eligibility": eligibility,
            "status": status,
        },
    )


def delete_scholarship(scholarship_id):
    """Delete an unreferenced scholarship; preserve application and history records."""
    scholarship_rows = fetch_records(
        "SELECT id FROM scholarships WHERE id = :id", {"id": scholarship_id}
    )
    if not scholarship_rows:
        return False, "not_found"

    application_rows = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications WHERE scholarship_id = :id",
        {"id": scholarship_id},
    )
    history_rows = fetch_records(
        "SELECT COUNT(*) FROM scholarship_history WHERE scholarship_id = :id",
        {"id": scholarship_id},
    )
    if application_rows[0][0] or history_rows[0][0]:
        return False, "has_records"

    deleted_count = delete_record(
        "DELETE FROM scholarships WHERE id = :id", {"id": scholarship_id}
    )
    return (True, "deleted") if deleted_count else (False, "not_found")


def get_scholarship_records(
    scholarship_name_search="", category_filter="", amount_filter=""
):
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
        whole_amount = numeric_amount.is_integer()
        records.append(
            {
                "id": int(row_id),
                "scholarship_code": f"SCH-{int(row_id):03d}",
                "scholarship_name": scholarship_name,
                "category": category,
                "amount": numeric_amount,
                "amount_formatted": (
                    f"₹{int(numeric_amount):,}"
                    if whole_amount
                    else f"₹{numeric_amount:,.2f}"
                ),
                "eligibility": eligibility,
                "status_label": "Inactive" if status == "Inactive" else "Active",
                "status_class": "inactive" if status == "Inactive" else "active",
            }
        )
    return records


def get_all_scholarships():
    return get_scholarship_records()


def get_scholarship_by_id(scholarship_id):
    rows = fetch_records(
        "SELECT id, scholarship_name, category, amount, eligibility, status "
        "FROM scholarships WHERE id = :id",
        {"id": scholarship_id},
    )
    if not rows:
        return None
    row_id, name, category, amount, eligibility, status = rows[0]
    numeric_amount = float(amount)
    return {
        "id": int(row_id), "scholarship_name": name, "category": category,
        "amount": numeric_amount, "amount_formatted": f"₹{numeric_amount:,.2f}",
        "eligibility": eligibility, "status": status,
        "status_label": "Inactive" if status == "Inactive" else "Active",
        "status_class": "inactive" if status == "Inactive" else "active",
    }


def get_category_filter_options():
    rows = fetch_records(
        "SELECT DISTINCT category FROM scholarships "
        "WHERE category IS NOT NULL AND TRIM(category) != '' "
        "ORDER BY category ASC"
    )
    return [("", "All Categories")] + [(row[0], row[0]) for row in rows]
