import getpass
import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
sys.path.insert(0, PROJECT_ROOT)

from app.services.auth_service import AuthService  # noqa: E402
from database.auth_db import init_auth_db  # noqa: E402


def main():
    """Create an administrator account securely."""
    print("\n=== Smart Library Administrator Setup ===\n")

    name = input("Administrator name: ").strip()
    email = input("Administrator email: ").strip()

    password = getpass.getpass("Administrator password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if password != confirm_password:
        print("\nError: Passwords do not match.")
        sys.exit(1)

    try:
        init_auth_db()

        AuthService.register(
            name=name,
            email=email,
            password=password,
            role="Admin"
        )

        print("\nAdministrator account created successfully.")

    except ValueError as error:
        print(f"\nError: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
