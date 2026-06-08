"""Entry point for the Cargo Tracking System."""

from auth import AuthManager
from database import DatabaseManager
from gui import MainAppWindow


def main():
    db = DatabaseManager("cargo.db")
    db.initialize_schema()
    db.insert_dummy_data()

    auth = AuthManager(db)
    app = MainAppWindow(db, auth)
    app.mainloop()


if __name__ == "__main__":
    main()
