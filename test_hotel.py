import tempfile
import unittest
from pathlib import Path

from hotel import Hotel


class HotelDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_directory.name) / "hotel.db"
        self.hotel = Hotel(self.database_path)

    def tearDown(self):
        self.hotel.close()
        self.temp_directory.cleanup()

    def test_guest_and_bill_persist_after_reopening(self):
        self.hotel.add_guest("Ana Popescu", 12)
        self.hotel.set_bill(12, 275.5)

        reopened_hotel = Hotel(self.database_path)
        try:
            guest = reopened_hotel.get_guest(12)
            self.assertIsNotNone(guest)
            self.assertEqual(guest.name, "Ana Popescu")
            self.assertEqual(guest.bill, 275.5)
        finally:
            reopened_hotel.close()

    def test_check_out_frees_room_and_is_preserved_in_history(self):
        self.hotel.add_guest("Ion Ionescu", 7)
        self.hotel.check_out(7)

        reopened_hotel = Hotel(self.database_path)
        try:
            self.assertIsNone(reopened_hotel.get_guest(7))
            reopened_hotel.add_guest("Maria Luca", 7)
            self.assertEqual(reopened_hotel.get_guest(7).name, "Maria Luca")
        finally:
            reopened_hotel.close()

        row = self.hotel._connection.execute(
            """
            SELECT name, checked_out_at
            FROM guests
            WHERE room_number = 7
            ORDER BY id
            LIMIT 1
            """
        ).fetchone()
        self.assertEqual(row["name"], "Ion Ionescu")
        self.assertIsNotNone(row["checked_out_at"])

    def test_room_cannot_be_assigned_twice_while_occupied(self):
        self.hotel.add_guest("Ana Popescu", 12)

        with self.assertRaises(ValueError):
            self.hotel.add_guest("Alt Oaspete", 12)


if __name__ == "__main__":
    unittest.main()
