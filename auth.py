"""Authentication and session management."""

from database import DatabaseManager
from models import Courier, Seller, User


class AuthManager:
    """Handles login logic and verifies user roles from the DB."""

    def __init__(self, db):
        self.db = db

    def login(self, username, password):
        """Authenticate the user and return a user instance on success."""
        row = self.db.fetch_one(
            "SELECT user_id, username, password, role FROM Users WHERE username = ?",
            (username,),
        )
        if row is None:
            return None
        if row[2] != password:
            return None
        role = row[3]
        if role == "seller":
            return Seller(row[0], row[1], row[2])
        if role == "courier":
            return Courier(row[0], row[1], row[2])
        return User(row[0], row[1], row[2], role)

    def load_user(self, user_id):
        """Load a user by id and return a user instance."""
        row = self.db.fetch_one(
            "SELECT user_id, username, password, role FROM Users WHERE user_id = ?",
            (user_id,),
        )
        if row is None:
            return None
        role = row[3]
        if role == "seller":
            return Seller(row[0], row[1], row[2])
        if role == "courier":
            return Courier(row[0], row[1], row[2])
        return User(row[0], row[1], row[2], role)

    def verify_role(self, user, role):
        """Return whether the user has the required role."""
        return user.role == role


class UserSession:
    """Singleton or state manager keeping track of the currently logged-in user."""

    def __init__(self):
        self.current_user = None

    def login(self, user):
        """Set the current user."""
        self.current_user = user

    def logout(self):
        """Clear the current user."""
        self.current_user = None


_SESSION = None


def get_session():
    """Return a shared session object."""
    global _SESSION
    if _SESSION is None:
        _SESSION = UserSession()
    return _SESSION
