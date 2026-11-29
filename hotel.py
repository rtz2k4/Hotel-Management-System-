"""Hotel management rules and data, independent of the user interface."""

MAX_ROOMS = 100
MAX_NAME_LENGTH = 50


class Guest:
    def __init__(self, name, room_number):
        self.name = name
        self.room_number = room_number
        self.bill = 0.0


class Hotel:
    """Stores current guests and enforces hotel business rules."""

    def __init__(self):
        self._guests = {}

    def add_guest(self, name, room_number):
        name = name.strip()
        if not name:
            raise ValueError("Guest name cannot be empty.")
        if len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"Name must be at most {MAX_NAME_LENGTH} characters.")
        if not 1 <= room_number <= MAX_ROOMS:
            raise ValueError(f"Room number must be between 1 and {MAX_ROOMS}.")
        if room_number in self._guests:
            raise ValueError(f"Room {room_number} is already occupied by {self._guests[room_number].name}.")

        guest = Guest(name, room_number)
        self._guests[room_number] = guest
        return guest

    def get_guest(self, room_number):
        return self._guests.get(room_number)

    def get_guests(self):
        return [self._guests[room] for room in sorted(self._guests)]

    def set_bill(self, room_number, amount):
        guest = self.get_guest(room_number)
        if guest is None:
            raise ValueError(f"Guest in room {room_number} was not found.")
        if amount < 0:
            raise ValueError("Bill cannot be negative.")
        guest.bill = amount
        return guest

    def check_out(self, room_number):
        guest = self._guests.pop(room_number, None)
        if guest is None:
            raise ValueError(f"Guest in room {room_number} was not found.")
        return guest
