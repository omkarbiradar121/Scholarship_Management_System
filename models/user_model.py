"""User lookup, student account creation, and authentication model operations."""

from models import fetch_records, insert_record


def get_user_by_email(email):
    rows = fetch_records(
        "SELECT id, name, email, password, role, student_id FROM users WHERE email = :email",
        {"email": email},
    )
    return rows[0] if rows else None


def create_student_user(name, email, password, student_id):
    return insert_record(
        "INSERT INTO users (name, email, password, role, student_id) "
        "VALUES (:name, :email, :password, :role, :student_id)",
        {
            "name": name,
            "email": email,
            "password": password,
            "role": "Student",
            "student_id": student_id,
        },
    )


def authenticate_user(email, password):
    user = get_user_by_email(email)
    if user is None:
        return None

    def read_value(row, key):
        try:
            return getattr(row, key)
        except AttributeError:
            return row[key]

    if read_value(user, "password") == password:
        return {
            "id": read_value(user, "id"),
            "name": read_value(user, "name"),
            "email": read_value(user, "email"),
            "role": read_value(user, "role"),
        }
    return None
