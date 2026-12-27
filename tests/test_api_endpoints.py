import pytest

from app import create_app
from database.db import db


@pytest.fixture
def client():
    db.reset()

    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    with app.test_client() as test_client:
        with test_client.session_transaction() as session:
            session["account_id"] = 1
            session["account_name"] = "Test Admin"
            session["account_role"] = "Admin"

        yield test_client

    db.reset()


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["status"] == "UP"


def test_get_books_endpoint(client):
    response = client.get("/api/books")

    assert response.status_code == 200
    assert response.json["count"] == 2


def test_get_users_endpoint(client):
    response = client.get("/api/users")

    assert response.status_code == 200
    assert response.json["count"] == 2


def test_add_book_endpoint(client):
    response = client.post(
        "/api/books",
        json={
            "book_id": "B003",
            "title": "Python Programming",
            "author": "John Smith",
            "isbn": "978-1234567890",
            "total_copies": 4
        }
    )

    assert response.status_code == 201
    assert response.json["book"]["book_id"] == "B003"


def test_add_user_endpoint(client):
    response = client.post(
        "/api/users",
        json={
            "user_id": "U103",
            "name": "Test Student",
            "email": "student@test.com",
            "role": "Student"
        }
    )

    assert response.status_code == 201
    assert response.json["user"]["user_id"] == "U103"


def test_borrow_book_endpoint(client):
    response = client.post(
        "/api/borrow",
        json={
            "user_id": "U101",
            "book_id": "B001"
        }
    )

    assert response.status_code == 200
    assert response.json["loan"]["status"] == "Borrowed"


def test_return_book_endpoint(client):
    client.post(
        "/api/borrow",
        json={
            "user_id": "U101",
            "book_id": "B001"
        }
    )

    response = client.post(
        "/api/return",
        json={
            "user_id": "U101",
            "book_id": "B001"
        }
    )

    assert response.status_code == 200
    assert response.json["loan"]["status"] == "Returned"


def test_unauthenticated_api_access():
    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    with app.test_client() as test_client:
        response = test_client.get("/api/books")

    assert response.status_code == 401


def test_member_cannot_add_book():
    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    with app.test_client() as test_client:
        with test_client.session_transaction() as session:
            session["account_id"] = 2
            session["account_role"] = "Member"

        response = test_client.post(
            "/api/books",
            json={
                "book_id": "B004",
                "title": "Restricted Book",
                "author": "Test Author",
                "total_copies": 1
            }
        )

    assert response.status_code == 403
