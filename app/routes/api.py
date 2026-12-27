from flask import Blueprint, jsonify, request

from app.routes.auth import api_admin_required, api_login_required
from app.services.library_service import library_service

api_bp = Blueprint("api", __name__)


@api_bp.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "UP",
        "service": "Enterprise Smart Library Management Platform"
    }), 200


@api_bp.route("/books", methods=["GET"])
@api_login_required
def list_books():
    books = library_service.get_all_books()

    return jsonify({
        "count": len(books),
        "books": books
    }), 200


@api_bp.route("/users", methods=["GET"])
@api_login_required
def list_users():
    users = library_service.get_all_users()

    return jsonify({
        "count": len(users),
        "users": users
    }), 200


@api_bp.route("/books", methods=["POST"])
@api_admin_required
def add_book():
    data = request.get_json(silent=True) or {}

    try:
        book = library_service.add_book(data)
        return jsonify({
            "message": "Book added successfully",
            "book": book
        }), 201
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@api_bp.route("/users", methods=["POST"])
@api_admin_required
def add_user():
    data = request.get_json(silent=True) or {}

    try:
        user = library_service.add_user(data)
        return jsonify({
            "message": "User registered successfully",
            "user": user
        }), 201
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@api_bp.route("/borrow", methods=["POST"])
@api_admin_required
def borrow_book():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    book_id = data.get("book_id")

    if not user_id or not book_id:
        return jsonify({
            "error": "user_id and book_id are required"
        }), 400

    try:
        loan = library_service.borrow_book(user_id, book_id)

        return jsonify({
            "message": "Book checked out successfully",
            "loan": loan
        }), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@api_bp.route("/return", methods=["POST"])
@api_admin_required
def return_book():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    book_id = data.get("book_id")

    if not user_id or not book_id:
        return jsonify({
            "error": "user_id and book_id are required"
        }), 400

    try:
        loan = library_service.return_book(user_id, book_id)

        return jsonify({
            "message": "Book returned successfully",
            "loan": loan
        }), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
