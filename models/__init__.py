"""Shared SQLAlchemy database object and public model helper exports."""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.db_helpers import (
    delete_record,
    execute_query,
    fetch_records,
    insert_record,
    update_record,
)

__all__ = [
    "db",
    "execute_query",
    "insert_record",
    "update_record",
    "delete_record",
    "fetch_records",
]
 