
from database.db import db


class LibraryService:
    """Handles core library operations and business rules."""

    def __init__(self):
        self.db = db

    def get_user(self, user_id):
        return self.db.users.get(user_id)

    def get_book(self, book_id):
        return self.db.books.get(book_id)

    def get_all_users(self):
        return list(self.db.users.values())

    def get_all_books(self):
        return list(self.db.books.values())

    def add_user(self, user_data):
        user_id = user_data.get("user_id")

        if not user_id:
            raise ValueError("User ID is required.")

        if user_id in self.db.users:
            raise ValueError("User already exists.")

        if user_data.get("role") not in ["Student", "Faculty"]:
            raise ValueError("Invalid user role.")

        user = {
            "user_id": user_id,
            "name": user_data.get("name"),
            "email": user_data.get("email"),
            "role": user_data.get("role"),
            "active_loans": 0
        }

        self.db.users[user_id] = user
        return user

    def add_book(self, book_data):
        book_id = book_data.get("book_id")

        if not book_id:
            raise ValueError("Book ID is required.")

        if book_id in self.db.books:
            raise ValueError("Book already exists.")

        total_copies = book_data.get("total_copies", 1)

        if not isinstance(total_copies, int) or total_copies < 1:
            raise ValueError("Total copies must be a positive integer.")

        book = {
            "book_id": book_id,
            "title": book_data.get("title"),
            "author": book_data.get("author"),
            "isbn": book_data.get("isbn"),
            "total_copies": total_copies,
            "available_copies": total_copies
        }

        self.db.books[book_id] = book
        return book

    def borrow_book(self, user_id, book_id):
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        if not user:
            raise ValueError("User not found.")

        if not book:
            raise ValueError("Book not found.")

        if book["available_copies"] <= 0:
            raise ValueError("Book is not available.")

        loan_limit = 3 if user["role"] == "Student" else 5

        if user["active_loans"] >= loan_limit:
            raise ValueError("User has reached the borrowing limit.")

        book["available_copies"] -= 1
        user["active_loans"] += 1

        loan = {
            "user_id": user_id,
            "book_id": book_id,
            "status": "Borrowed"
        }

        self.db.loans.append(loan)

        return loan

    def return_book(self, user_id, book_id):
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        if not user:
            raise ValueError("User not found.")

        if not book:
            raise ValueError("Book not found.")

        loan = next(
            (
                loan for loan in self.db.loans
                if loan["user_id"] == user_id
                and loan["book_id"] == book_id
                and loan["status"] == "Borrowed"
            ),
            None
        )

        if not loan:
            raise ValueError("No active loan found.")

        loan["status"] = "Returned"
        user["active_loans"] -= 1
        book["available_copies"] += 1

        return loan


library_service = LibraryService()
