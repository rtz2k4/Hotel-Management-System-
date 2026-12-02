"""Hotel management rules and SQLite persistence."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


MAX_ROOMS = 100
MAX_NAME_LENGTH = 50
DEFAULT_DATABASE = Path(__file__).resolve().with_name("hotel.db")


class Guest:
    def __init__(self, name, room_number, bill=0.0, guest_id=None,
                 checked_in_at=None, checked_out_at=None):
        self.id = guest_id
        self.name = name
        self.room_number = room_number
        self.bill = bill
        self.checked_in_at = checked_in_at
        self.checked_out_at = checked_out_at


class Hotel:
    """Stores active and historical guests in SQLite."""

    def __init__(self, database_path=DEFAULT_DATABASE):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(str(self.database_path))
        self._connection.row_factory = sqlite3.Row
        self._initialize_database()

    def _initialize_database(self):
        with self._connection:
            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS guests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    room_number INTEGER NOT NULL,
                    bill REAL NOT NULL DEFAULT 0,
                    checked_in_at TEXT NOT NULL,
                    checked_out_at TEXT
                )
                """
            )
            self._connection.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS idx_guests_active_room
                ON guests(room_number)
                WHERE checked_out_at IS NULL
                """
            )

    @staticmethod
    def _guest_from_row(row):
        if row is None:
            return None
        return Guest(
            name=row["name"],
            room_number=row["room_number"],
            bill=row["bill"],
            guest_id=row["id"],
            checked_in_at=row["checked_in_at"],
            checked_out_at=row["checked_out_at"],
        )

    def add_guest(self, name, room_number):
        name = name.strip()
        if not name:
            raise ValueError("Guest name cannot be empty.")
        if len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"Name must be at most {MAX_NAME_LENGTH} characters.")
        if not 1 <= room_number <= MAX_ROOMS:
            raise ValueError(f"Room number must be between 1 and {MAX_ROOMS}.")

        active_guest = self.get_guest(room_number)
        if active_guest is not None:
            raise ValueError(
                f"Room {room_number} is already occupied by {active_guest.name}."
            )

        checked_in_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            with self._connection:
                cursor = self._connection.execute(
                    """
                    INSERT INTO guests
                        (name, room_number, bill, checked_in_at, checked_out_at)
                    VALUES (?, ?, 0, ?, NULL)
                    """,
                    (name, room_number, checked_in_at),
                )
        except sqlite3.IntegrityError:
            active_guest = self.get_guest(room_number)
            if active_guest is not None:
                raise ValueError(
                    f"Room {room_number} is already occupied by {active_guest.name}."
                )
            raise

        return Guest(
            name=name,
            room_number=room_number,
            guest_id=cursor.lastrowid,
            checked_in_at=checked_in_at,
        )

    def get_guest(self, room_number):
        row = self._connection.execute(
            """
            SELECT id, name, room_number, bill, checked_in_at, checked_out_at
            FROM guests
            WHERE room_number = ? AND checked_out_at IS NULL
            """,
            (room_number,),
        ).fetchone()
        return self._guest_from_row(row)

    def get_guests(self):
        rows = self._connection.execute(
            """
            SELECT id, name, room_number, bill, checked_in_at, checked_out_at
            FROM guests
            WHERE checked_out_at IS NULL
            ORDER BY room_number
            """
        ).fetchall()
        return [self._guest_from_row(row) for row in rows]

    def set_bill(self, room_number, amount):
        guest = self.get_guest(room_number)
        if guest is None:
            raise ValueError(f"Guest in room {room_number} was not found.")
        if amount < 0:
            raise ValueError("Bill cannot be negative.")

        with self._connection:
            self._connection.execute(
                "UPDATE guests SET bill = ? WHERE id = ?",
                (amount, guest.id),
            )
        guest.bill = amount
        return guest

    def check_out(self, room_number):
        guest = self.get_guest(room_number)
        if guest is None:
            raise ValueError(f"Guest in room {room_number} was not found.")

        checked_out_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connection:
            self._connection.execute(
                "UPDATE guests SET checked_out_at = ? WHERE id = ?",
                (checked_out_at, guest.id),
            )
        guest.checked_out_at = checked_out_at
        return guest

    def close(self):
        self._connection.close()
