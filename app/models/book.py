
class Book:
    """Represents a book in the library catalog."""

    def __init__(
        self,
        book_id,
        title,
        author,
        isbn,
        total_copies,
        available_copies
    ):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.total_copies = total_copies
        self.available_copies = available_copies

    def to_dict(self):
        """Convert book object into a dictionary."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies
        }
