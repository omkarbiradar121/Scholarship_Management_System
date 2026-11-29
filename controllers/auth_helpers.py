"""Authentication and role-protection helpers for controller routes."""

from functools import wraps

from flask import redirect, session


# Checks authentication or applies the required role guard.
def is_logged_in():
    return bool("user_id" in session)


# Checks authentication or applies the required role guard.
def is_scholarship_officer():
    return is_logged_in() and session.get("role") == "Scholarship Officer"


# Checks authentication or applies the required role guard.
def is_student():
    return is_logged_in() and session.get("role") == "Student"


# Checks authentication or applies the required role guard.
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            return redirect("/login")
        if not is_scholarship_officer():
            return redirect("/student/dashboard")
        return f(*args, **kwargs)

    return decorated_function


# Checks authentication or applies the required role guard.
def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            return redirect("/login")
        if not is_student():
            return redirect("/admin/dashboard")
        return f(*args, **kwargs)

    return decorated_function
