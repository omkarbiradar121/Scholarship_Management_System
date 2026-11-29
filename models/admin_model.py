"""Admin dashboard statistics and application workflow model operations."""

from datetime import date

from models import fetch_records, insert_record, update_record


def get_admin_dashboard_stats():
    total_scholarships = fetch_records("SELECT COUNT(*) FROM scholarships")[0][0]
    available_scholarships = fetch_records(
        "SELECT COUNT(*) FROM scholarships WHERE status = 'Active'"
    )[0][0]
    pending_applications = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications WHERE status = 'Pending'"
    )[0][0]
    active_applications = fetch_records(
        "SELECT COUNT(*) FROM scholarship_applications WHERE status = 'Approved'"
    )[0][0]

    return {
        "total_scholarships": int(total_scholarships),
        "available_scholarships": int(available_scholarships),
        "pending_applications": int(pending_applications),
        "active_applications": int(active_applications),
    }


def get_recent_application_requests(limit=5):
    rows = fetch_records(
        "SELECT scholarship_applications.id, users.name, scholarships.scholarship_name, "
        "scholarship_applications.application_date, scholarship_applications.status "
        "FROM scholarship_applications "
        "JOIN users ON scholarship_applications.student_id = users.id "
        "JOIN scholarships ON scholarship_applications.scholarship_id = scholarships.id "
        "ORDER BY scholarship_applications.application_date DESC, "
        "scholarship_applications.id DESC LIMIT :limit",
        {"limit": limit},
    )

    requests = []
    for row in rows:
        row_id, student_name, scholarship_name, application_date, status = row
        if hasattr(application_date, "strftime"):
            application_date = application_date.strftime("%Y-%m-%d")
        else:
            application_date = str(application_date)

        requests.append(
            {
                "id": int(row_id),
                "request_id": f"APP-{int(row_id):03d}",
                "student_name": student_name,
                "scholarship_name": scholarship_name,
                "application_date": application_date,
                "status_label": status,
                "status_class": str(status).lower(),
            }
        )
    return requests


def can_approve_or_reject_request(status):
    return (status or "").strip() in ("Pending", "Under Review")


def _get_workflow_requests(status_filter=None):
    query = (
        "SELECT sa.id, sa.student_id, u.name AS student_name, sa.scholarship_id, "
        "s.scholarship_name, sa.application_date, sa.status "
        "FROM scholarship_applications sa "
        "JOIN users u ON sa.student_id = u.id "
        "JOIN scholarships s ON sa.scholarship_id = s.id"
    )
    params = {}
    if status_filter is not None:
        query += " WHERE sa.status = :status"
        params["status"] = status_filter
    query += " ORDER BY sa.application_date DESC, sa.id DESC"

    output = []
    for row in fetch_records(query, params):
        row_id, student_id, student_name, scholarship_id, scholarship_name, application_date, status = row
        if hasattr(application_date, "strftime"):
            application_date = application_date.strftime("%Y-%m-%d")
        else:
            application_date = str(application_date)
        output.append({
            "id": int(row_id),
            "request_id": f"APP-{int(row_id):03d}",
            "student_id": student_id,
            "student_name": student_name,
            "scholarship_id": scholarship_id,
            "scholarship_name": scholarship_name,
            "application_date": application_date,
            "status": status,
            "status_label": status,
            "status_class": status.lower().replace(" ", "-"),
            "can_review": can_approve_or_reject_request(status),
        })
    return output


def get_all_application_requests():
    return _get_workflow_requests()


def get_approved_application_requests():
    return _get_workflow_requests("Approved")


def get_application_request_by_id(request_id):
    rows = fetch_records("SELECT id, student_id, scholarship_id, application_date, status FROM scholarship_applications WHERE id = :id", {"id": request_id})
    if not rows:
        return None
    rid, sid, shid, app_date, status = rows[0]
    return {"id": int(rid), "student_id": sid, "scholarship_id": shid, "application_date": app_date, "status": status}


def approve_application_request(request_id):
    req = get_application_request_by_id(request_id)
    if req is None: return False, "not_found"
    if req["status"] == "Completed": return False, "completed"
    if not can_approve_or_reject_request(req["status"]): return False, "locked"
    update_record("UPDATE scholarship_applications SET status = 'Approved' WHERE id = :id", {"id": request_id})
    return True, "approved"


def reject_application_request(request_id):
    req = get_application_request_by_id(request_id)
    if req is None: return False, "not_found"
    if req["status"] == "Completed": return False, "completed"
    if not can_approve_or_reject_request(req["status"]): return False, "locked"
    update_record("UPDATE scholarship_applications SET status = 'Rejected' WHERE id = :id", {"id": request_id})
    return True, "rejected"


def grant_scholarship_application(request_id):
    req = get_application_request_by_id(request_id)
    if req is None: return False, "not_found"
    if req["status"] == "Completed": return False, "completed"
    if req["status"] != "Approved": return False, "locked"
    update_record("UPDATE scholarship_applications SET status = 'Completed' WHERE id = :id", {"id": request_id})
    insert_record("INSERT INTO scholarship_history (student_id, scholarship_id, processed_date, status) VALUES (:student_id, :scholarship_id, :processed_date, :status)", {"student_id": req["student_id"], "scholarship_id": req["scholarship_id"], "processed_date": date.today().isoformat(), "status": "Completed"})
    return True, "granted"

def get_admin_scholarship_history():
    rows = fetch_records(
        "SELECT sh.id, u.name AS student_name, s.scholarship_name, "
        "sh.processed_date, sh.status "
        "FROM scholarship_history sh "
        "JOIN users u ON sh.student_id = u.id "
        "JOIN scholarships s ON sh.scholarship_id = s.id "
        "ORDER BY sh.processed_date DESC, sh.id DESC"
    )
    history = []
    for row in rows:
        row_id, student_name, scholarship_name, processed_date, status = row
        completed_date = processed_date.strftime("%Y-%m-%d") if hasattr(processed_date, "strftime") else str(processed_date)
        history.append({
            "id": int(row_id),
            "history_id": f"HIS-{int(row_id):03d}",
            "student_name": student_name,
            "scholarship_name": scholarship_name,
            "completed_date": completed_date,
            "status_label": status,
            "status_class": str(status).lower(),
        })
    return history
