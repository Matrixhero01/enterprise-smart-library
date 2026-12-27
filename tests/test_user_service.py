import pytest

from app.services.library_service import library_service
from database.db import db


@pytest.fixture(autouse=True)
def reset_database():
    db.reset()
    yield
    db.reset()


def test_get_existing_user():
    user = library_service.get_user("U101")

    assert user is not None
    assert user["name"] == "Alice Johnson"


def test_get_non_existing_user():
    user = library_service.get_user("U999")

    assert user is None


def test_get_all_users():
    users = library_service.get_all_users()

    assert len(users) == 2


def test_add_user_successfully():
    user_data = {
        "user_id": "U103",
        "name": "John Smith",
        "email": "john@test.com",
        "role": "Student"
    }

    user = library_service.add_user(user_data)

    assert user["user_id"] == "U103"
    assert user["active_loans"] == 0


def test_add_duplicate_user():
    user_data = {
        "user_id": "U101",
        "name": "Duplicate User",
        "email": "duplicate@test.com",
        "role": "Student"
    }

    with pytest.raises(ValueError):
        library_service.add_user(user_data)


def test_add_user_with_invalid_role():
    user_data = {
        "user_id": "U104",
        "name": "Invalid User",
        "email": "invalid@test.com",
        "role": "Guest"
    }

    with pytest.raises(ValueError):
        library_service.add_user(user_data)
