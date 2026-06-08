"""SQLite database handling for the Cargo Tracking System."""

import sqlite3
from datetime import datetime
from models import Branch, Cargo, TrackingRecord


class DatabaseManager:
    """Handles SQLite connection, creating tables, and executing queries."""

    def __init__(self, db_path):
        self.db_path = db_path
        self.connection = None

    def connect(self):
        """Open a database connection."""
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)

    def close(self):
        """Close the database connection."""
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def initialize_schema(self):
        """Create database tables if they do not exist."""
        self.connect()
        cursor = self.connection.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                branch_id INTEGER,
                FOREIGN KEY (branch_id) REFERENCES Branches(branch_id)
            );

            CREATE TABLE IF NOT EXISTS Branches (
                branch_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                address TEXT
            );

            CREATE TABLE IF NOT EXISTS Cargos (
                cargo_id INTEGER PRIMARY KEY AUTOINCREMENT,
                tracking_id TEXT NOT NULL UNIQUE,
                sender_name TEXT NOT NULL,
                receiver_name TEXT NOT NULL,
                carrier_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                receiver_address TEXT NOT NULL,
                FOREIGN KEY (carrier_id) REFERENCES Branches(branch_id)
            );

            CREATE TABLE IF NOT EXISTS TrackingHistory (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                cargo_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL,
                location TEXT NOT NULL,
                status TEXT NOT NULL,
                notes TEXT,
                FOREIGN KEY (cargo_id) REFERENCES Cargos(cargo_id)
            );
            """
        )
        self.connection.commit()

    def execute(self, query, params=None):
        """Execute a write query."""
        self.connect()
        cursor = self.connection.cursor()
        cursor.execute(query, params or [])
        self.connection.commit()

    def fetch_one(self, query, params=None):
        """Execute a query and fetch a single row."""
        self.connect()
        cursor = self.connection.cursor()
        cursor.execute(query, params or [])
        return cursor.fetchone()

    def fetch_all(self, query, params=None):
        """Execute a query and fetch all rows."""
        self.connect()
        cursor = self.connection.cursor()
        cursor.execute(query, params or [])
        return cursor.fetchall()

    def insert_dummy_data(self):
        """Insert basic test users and branches if missing."""
        self.connect()
        cursor = self.connection.cursor()

        branches = {
            "PTT": "PTT Main Branch",
            "ARAS": "Aras Main Branch",
            "JET": "JET Main Branch",
        }

        branch_ids = {}
        for name, address in branches.items():
            cursor.execute("SELECT branch_id FROM Branches WHERE name = ?", (name,))
            row = cursor.fetchone()
            if row is None:
                cursor.execute(
                    "INSERT INTO Branches (name, address) VALUES (?, ?)",
                    (name, address),
                )
                branch_ids[name] = int(cursor.lastrowid)
            else:
                branch_ids[name] = int(row[0])

        cursor.execute("SELECT user_id FROM Users WHERE username = ?", ("ahmet",))
        if cursor.fetchone() is None:
            cursor.execute(
                "INSERT INTO Users (username, password, role, branch_id) VALUES (?, ?, ?, NULL)",
                ("ahmet", "Ahmet123", "seller"),
            )

        courier_users = [
            ("PTT", "Ptt123", "PTT"),
            ("ARAS", "Aras123", "ARAS"),
            ("JET", "Jet123", "JET"),
        ]
        for username, password, branch_name in courier_users:
            cursor.execute("SELECT user_id FROM Users WHERE username = ?", (username,))
            if cursor.fetchone() is None:
                cursor.execute(
                    "INSERT INTO Users (username, password, role, branch_id) VALUES (?, ?, ?, ?)",
                    (username, password, "courier", branch_ids[branch_name]),
                )

        self.connection.commit()

    def get_branches(self):
        """Return all branches."""
        rows = self.fetch_all("SELECT branch_id, name, address FROM Branches ORDER BY name")
        branches = []
        for row in rows:
            branches.append(Branch(row[0], row[1], row[2]))
        return branches

    def get_branch_name(self, branch_id):
        """Return the branch name for a given id."""
        row = self.fetch_one("SELECT name FROM Branches WHERE branch_id = ?", (branch_id,))
        if row is None:
            return None
        return row[0]

    def get_user_branch_id(self, user_id):
        """Return the branch id for a user if assigned."""
        row = self.fetch_one("SELECT branch_id FROM Users WHERE user_id = ?", (user_id,))
        if row is None:
            return None
        return row[0]

    def insert_cargo(self, tracking_id, sender_name, receiver_name, carrier_id, status, receiver_address=""):
        """Insert a new cargo and return its id."""
        self.connect()
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO Cargos
                (tracking_id, sender_name, receiver_name, carrier_id, status, receiver_address)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                tracking_id,
                sender_name,
                receiver_name,
                carrier_id,
                status,
                receiver_address,
            ),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def delete_cargo(self, tracking_id):
        """Delete a cargo and its tracking history from the database."""
        cargo = self.fetch_one("SELECT cargo_id FROM Cargos WHERE tracking_id = ?", (tracking_id,))
        if cargo:
            cargo_id = cargo[0]
            self.execute("DELETE FROM TrackingHistory WHERE cargo_id = ?", (cargo_id,))
            self.execute("DELETE FROM Cargos WHERE tracking_id = ?", (tracking_id,))

    def update_cargo_details(self, tracking_id, new_receiver, new_address, new_branch_id):
        """Update the receiver, address, and carrier for an existing cargo."""
        self.execute(
            """
            UPDATE Cargos 
            SET receiver_name = ?, receiver_address = ?, carrier_id = ?
            WHERE tracking_id = ?
            """,
            (new_receiver, new_address, new_branch_id, tracking_id)
        )

    def get_cargo_status(self, tracking_id):
        """Return cargo info and its tracking history by tracking id."""
        cargo = self.fetch_one(
            """
            SELECT c.*, b.name AS carrier
            FROM Cargos c
            JOIN Branches b ON c.carrier_id = b.branch_id
            WHERE c.tracking_id = ?
            """,
            (tracking_id,),
        )
        if cargo is None:
            return None, []
        history = self.fetch_all(
            """
            SELECT timestamp, location, status, notes
            FROM TrackingHistory
            WHERE cargo_id = ?
            ORDER BY record_id ASC
            """,
            (cargo[0],),
        )
        records = []
        for row in history:
            records.append(TrackingRecord(0, cargo[0], row[0], row[1], row[2], row[3]))
        cargo_obj = Cargo(
            cargo_id=cargo[0],
            tracking_id=cargo[1],
            sender_name=cargo[2],
            receiver_name=cargo[3],
            carrier_id=cargo[4],
            status=cargo[5],
            receiver_address=cargo[6],
            carrier_name=cargo[7]
        )
        return cargo_obj, records

    def get_cargos_for_branch(self, branch_id):
        """Return cargos assigned to a carrier."""
        rows = self.fetch_all(
            """
            SELECT cargo_id, tracking_id, receiver_name, status, receiver_address
            FROM Cargos
            WHERE carrier_id = ?
            ORDER BY cargo_id DESC
            """,
            (branch_id,),
        )
        cargos = []
        for row in rows:
            cargos.append(Cargo(row[0], row[1], "", row[2], 0, row[3], receiver_address=row[4]))
        return cargos

    def update_cargo_status(self, cargo_id, new_status, location):
        """Update cargo status and insert tracking history log."""
        self.connect()
        cursor = self.connection.cursor()
        cursor.execute(
            "UPDATE Cargos SET status = ? WHERE cargo_id = ?",
            (new_status, cargo_id),
        )
        local_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            """
            INSERT INTO TrackingHistory (cargo_id, timestamp, location, status, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (cargo_id, local_time, location, new_status, None),
        )
        self.connection.commit()

    def get_cargos_by_sender(self, sender_name):
        """Return cargos sent by a specific seller."""
        rows = self.fetch_all(
            """
            SELECT cargo_id, tracking_id, receiver_name, carrier_id, status, receiver_address
            FROM Cargos
            WHERE sender_name = ?
            ORDER BY cargo_id DESC
            """,
            (sender_name,),
        )
        cargos = []
        for row in rows:
            cargos.append(Cargo(row[0], row[1], sender_name, row[2], row[3], row[4], receiver_address=row[5]))
        return cargos
