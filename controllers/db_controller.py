"""Database connectivity controller exposing the health-check route."""

from flask import Blueprint, jsonify

from models import db, fetch_records

db_bp = Blueprint("db_bp", __name__)


@db_bp.get("/test-db")
# Handles the corresponding HTTP request and returns its response.
def test_db():
    try:
        fetch_records("SELECT 1")
        return jsonify({"status": "success", "message": "Database Connected"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify(
            {
                "status": "error",
                "message": "Database Connection Failed",
                "detail": str(e),
            }
        ), 500
