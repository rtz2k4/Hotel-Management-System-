"""Core data model and limits for the hotel management GUI."""

MAX_ROOMS = 100
MAX_NAME_LENGTH = 50


class Guest:
    def __init__(self, name, room_number):
        self.name = name
        self.room_number = room_number
        self.bill = 0.0
