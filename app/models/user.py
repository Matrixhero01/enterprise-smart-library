
class User:
    """Represents a library user."""

    def __init__(
        self,
        user_id,
        name,
        email,
        role,
        active_loans=0
    ):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.role = role
        self.active_loans = active_loans

    def to_dict(self):
        """Convert user object into a dictionary."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "active_loans": self.active_loans
        }
