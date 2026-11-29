"""Main controller for the application entry route."""

from flask import Blueprint, redirect

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
# Handles the corresponding HTTP request and returns its response.
def home():
    return redirect("/login")
