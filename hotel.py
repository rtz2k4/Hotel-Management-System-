"""Hotel management rules and SQLite persistence."""

import math
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


MAX_ROOMS = 100
MAX_NAME_LENGTH = 50
DEFAULT_DATABASE = Path(__file__).resolve().with_name("hotel.db")


class Guest:
    def __init__(self, name, room_number, bill=0.0, guest_id=None,
                 checked_in_at=None, checked_out_at=None, arrival_date=None,
                 departure_date=None, nightly_rate=0.0):
        self.id = guest_id
        self.name = name
        self.room_number = room_number
        self.bill = bill
        self.checked_in_at = checked_in_at
        self.checked_out_at = checked_out_at
        self.arrival_date = arrival_date
        self.departure_date = departure_date
        self.nightly_rate = nightly_rate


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
                    checked_out_at TEXT,
                    arrival_date TEXT,
                    departure_date TEXT,
                    nightly_rate REAL NOT NULL DEFAULT 0
                )
                """
            )
            columns = {row["name"] for row in self._connection.execute("PRAGMA table_info(guests)")}
            for name, definition in (("arrival_date", "TEXT"), ("departure_date", "TEXT"),
                                     ("nightly_rate", "REAL NOT NULL DEFAULT 0")):
                if name not in columns:
                    self._connection.execute(f"ALTER TABLE guests ADD COLUMN {name} {definition}")
            # Old records did not have a planned stay; give them a one-night range.
            self._connection.execute(
                "UPDATE guests SET arrival_date = date(checked_in_at), "
                "departure_date = date(checked_in_at, '+1 day') "
                "WHERE arrival_date IS NULL OR departure_date IS NULL"
            )
            self._connection.execute("DROP INDEX IF EXISTS idx_guests_active_room")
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
            arrival_date=row["arrival_date"],
            departure_date=row["departure_date"],
            nightly_rate=row["nightly_rate"],
        )

    def add_guest(self, name, room_number, arrival_date=None, departure_date=None, nightly_rate=0.0):
        name = name.strip()
        if not name:
            raise ValueError("Guest name cannot be empty.")
        if len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"Name must be at most {MAX_NAME_LENGTH} characters.")
        if not 1 <= room_number <= MAX_ROOMS:
            raise ValueError(f"Room number must be between 1 and {MAX_ROOMS}.")
        arrival = self._parse_date(arrival_date or date.today().isoformat(), "arrival")
        departure = self._parse_date(departure_date or (arrival + timedelta(days=1)).isoformat(), "departure")
        if departure <= arrival:
            raise ValueError("Departure date must be after arrival date.")
        try:
            nightly_rate = float(nightly_rate)
        except (TypeError, ValueError):
            raise ValueError("Nightly rate must be a valid number.") from None
        if nightly_rate < 0 or not math.isfinite(nightly_rate):
            raise ValueError("Nightly rate cannot be negative.")
        conflict = self._connection.execute(
            """SELECT name FROM guests WHERE room_number = ? AND checked_out_at IS NULL
               AND arrival_date < ? AND departure_date > ? LIMIT 1""",
            (room_number, departure.isoformat(), arrival.isoformat()),
        ).fetchone()
        if conflict:
            raise ValueError(f"Room {room_number} is already reserved by {conflict['name']} for these dates.")

        checked_in_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        nights = (departure - arrival).days
        bill = round(nights * nightly_rate, 2)
        try:
            with self._connection:
                cursor = self._connection.execute(
                    """
                    INSERT INTO guests
                        (name, room_number, bill, checked_in_at, checked_out_at,
                         arrival_date, departure_date, nightly_rate)
                    VALUES (?, ?, ?, ?, NULL, ?, ?, ?)
                    """,
                    (name, room_number, bill, checked_in_at, arrival.isoformat(), departure.isoformat(), nightly_rate),
                )
        except sqlite3.IntegrityError:
            raise ValueError("Could not save this reservation.") from None

        return Guest(
            name=name,
            room_number=room_number,
            guest_id=cursor.lastrowid,
            checked_in_at=checked_in_at,
            bill=bill,
            arrival_date=arrival.isoformat(),
            departure_date=departure.isoformat(),
            nightly_rate=nightly_rate,
        )

    @staticmethod
    def _parse_date(value, label):
        try:
            return date.fromisoformat(str(value))
        except (TypeError, ValueError):
            raise ValueError(f"{label.capitalize()} date must use YYYY-MM-DD format.") from None

    def get_guest(self, room_number):
        row = self._connection.execute(
            """
            SELECT id, name, room_number, bill, checked_in_at, checked_out_at,
                   arrival_date, departure_date, nightly_rate
            FROM guests
            WHERE room_number = ? AND checked_out_at IS NULL
            """,
            (room_number,),
        ).fetchone()
        return self._guest_from_row(row)

    def get_guests(self):
        rows = self._connection.execute(
            """
            SELECT id, name, room_number, bill, checked_in_at, checked_out_at,
                   arrival_date, departure_date, nightly_rate
            FROM guests
            WHERE checked_out_at IS NULL
            ORDER BY room_number
            """
        ).fetchall()
        return [self._guest_from_row(row) for row in rows]

    def get_reservations_overlapping(self, start_date, end_date):
        """Return reservations that overlap [start_date, end_date)."""
        start = self._parse_date(start_date, "start")
        end = self._parse_date(end_date, "end")
        if end <= start:
            raise ValueError("End date must be after start date.")
        rows = self._connection.execute(
            """SELECT id, name, room_number, bill, checked_in_at, checked_out_at,
                      arrival_date, departure_date, nightly_rate
               FROM guests
               WHERE arrival_date < ? AND departure_date > ?
               ORDER BY room_number, arrival_date""",
            (end.isoformat(), start.isoformat()),
        ).fetchall()
        return [self._guest_from_row(row) for row in rows]

    def get_financial_summary(self, start_date, end_date):
        """Summarize booked nights and estimated revenue in [start_date, end_date)."""
        start = self._parse_date(start_date, "start")
        end = self._parse_date(end_date, "end")
        if end <= start:
            raise ValueError("End date must be after start date.")
        reservations = self.get_reservations_overlapping(start, end)
        nights = 0
        revenue = 0.0
        for guest in reservations:
            arrival = max(start, date.fromisoformat(guest.arrival_date))
            departure = min(end, date.fromisoformat(guest.departure_date))
            stay_nights = (departure - arrival).days
            nights += stay_nights
            revenue += stay_nights * guest.nightly_rate
        return {"reservations": len(reservations), "nights": nights, "revenue": round(revenue, 2)}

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
