import pytest

from app.services.library_service import library_service
from database.db import db


@pytest.fixture(autouse=True)
def reset_database():
    db.reset()
    yield
    db.reset()


def test_get_existing_book():
    book = library_service.get_book("B001")

    assert book is not None
    assert book["title"] == "Cloud Native DevOps Architecture"


def test_get_non_existing_book():
    book = library_service.get_book("B999")

    assert book is None


def test_get_all_books():
    books = library_service.get_all_books()

    assert len(books) == 2


def test_add_book_successfully():
    book_data = {
        "book_id": "B003",
        "title": "Python Programming",
        "author": "John Smith",
        "isbn": "1234567890",
        "total_copies": 5
    }

    book = library_service.add_book(book_data)

    assert book["book_id"] == "B003"
    assert book["available_copies"] == 5


def test_add_duplicate_book():
    book_data = {
        "book_id": "B001",
        "title": "Duplicate Book",
        "author": "Unknown",
        "isbn": "1111111111",
        "total_copies": 2
    }

    with pytest.raises(ValueError):
        library_service.add_book(book_data)


def test_add_book_with_invalid_copies():
    book_data = {
        "book_id": "B004",
        "title": "Invalid Book",
        "author": "Unknown",
        "isbn": "2222222222",
        "total_copies": 0
    }

    with pytest.raises(ValueError):
        library_service.add_book(book_data)
