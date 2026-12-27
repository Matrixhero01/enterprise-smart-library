import re

from werkzeug.security import check_password_hash, generate_password_hash

from database.auth_db import get_connection


class AuthService:
    """Manage website account registration and authentication."""

    @staticmethod
    def register(name, email, password, role="Member"):
        name = (name or "").strip()
        email = (email or "").strip().lower()

        if not name or not email or not password:
            raise ValueError("All fields are required.")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("Enter a valid email address.")

        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")

        if role not in ("Admin", "Member"):
            raise ValueError("Invalid account role.")

        password_hash = generate_password_hash(password)

        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO accounts (name, email, password_hash, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, email, password_hash, role)
                )
                connection.commit()
                return cursor.lastrowid
        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                raise ValueError("An account with this email already exists.")
            raise

    @staticmethod
    def authenticate(email, password):
        email = (email or "").strip().lower()

        if not email or not password:
            return None

        with get_connection() as connection:
            account = connection.execute(
                "SELECT * FROM accounts WHERE email = ?",
                (email,)
            ).fetchone()

        if account and check_password_hash(
            account["password_hash"], password
        ):
            return {
                "id": account["id"],
                "name": account["name"],
                "email": account["email"],
                "role": account["role"]
            }

        return None
