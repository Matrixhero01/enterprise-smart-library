import pytest

from app import create_app
from database.db import db


@pytest.fixture
def client():
    db.reset()

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as test_client:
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
            "isbn": "1234567890",
            "total_copies": 5
        }
    )

    assert response.status_code == 201
    assert response.json["book"]["book_id"] == "B003"


def test_add_user_endpoint(client):
    response = client.post(
        "/api/users",
        json={
            "user_id": "U103",
            "name": "John Smith",
            "email": "john@test.com",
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


def test_borrow_book_missing_data(client):
    response = client.post(
        "/api/borrow",
        json={"user_id": "U101"}
    )

    assert response.status_code == 400
