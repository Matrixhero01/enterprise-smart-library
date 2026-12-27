import pytest

from app.services.library_service import library_service
from database.db import db


@pytest.fixture(autouse=True)
def reset_database():
    db.reset()
    yield
    db.reset()


def test_borrow_book_successfully():
    loan = library_service.borrow_book("U101", "B001")

    assert loan["status"] == "Borrowed"
    assert db.books["B001"]["available_copies"] == 4
    assert db.users["U101"]["active_loans"] == 1


def test_return_book_successfully():
    library_service.borrow_book("U101", "B001")

    loan = library_service.return_book("U101", "B001")

    assert loan["status"] == "Returned"
    assert db.books["B001"]["available_copies"] == 5
    assert db.users["U101"]["active_loans"] == 0


def test_borrow_book_with_invalid_user():
    with pytest.raises(ValueError, match="User not found"):
        library_service.borrow_book("U999", "B001")


def test_borrow_book_with_invalid_book():
    with pytest.raises(ValueError, match="Book not found"):
        library_service.borrow_book("U101", "B999")


def test_borrowing_limit_for_student():
    for book_id in ["B001", "B002", "B001"]:
        library_service.borrow_book("U101", book_id)

    with pytest.raises(ValueError, match="borrowing limit"):
        library_service.borrow_book("U101", "B002")


def test_return_book_without_active_loan():
    with pytest.raises(ValueError, match="No active loan found"):
        library_service.return_book("U101", "B001")
