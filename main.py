MAX_ROOMS = 100
MAX_NAME_LENGTH = 50


class Guest:
    def __init__(self, name, room_number):
        self.name = name
        self.room_number = room_number
        self.bill = 0.0


def display_menu():
    print("\n ====== Hotel Management System ======")
    print("1. Add Guest")
    print("2. Display Guests")
    print("3. Generate Bill")
    print("4. Exit")


def read_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        return None


def read_float(prompt):
    try:
        return float(input(prompt))
    except ValueError:
        return None


def add_guest(guests):
    if len(guests) < MAX_ROOMS:
        name = input("Enter the guest name: ")[:MAX_NAME_LENGTH - 1]

        room_number = read_int("Enter the room number: ")
        if room_number is None:
            print("Invalid room number.")
            return

        guests.append(Guest(name, room_number))
        print("Guest added successfully.")
    else:
        print("Hotel is full. Cannot add more guests.")


def generate_bill(guests):
    room_number = read_int("Enter room number to generate bill: ")
    if room_number is None:
        print("Invalid room number.")
        return

    for guest in guests:
        if guest.room_number == room_number:
            print(f"Guest: {guest.name}")
            print(f"Room Number: {guest.room_number}")

            total_bill = read_float("Enter total bill: ")
            if total_bill is None:
                print("Invalid amount.")
                return

            guest.bill = total_bill
            print("Bill generated successfully.")
            return

    print(f"Guest with room number {room_number} not found.")


def display_guests(guests):
    print("\n ====== Guest List ====== ")
    print("Name\t Room\t Bill ")

    for guest in guests:
        print(f"{guest.name}\t{guest.room_number}\t{guest.bill:.2f}")


def main():
    guests = []
    choice = None

    while choice != 4:
        display_menu()
        choice = read_int("Enter your choice: ")

        if choice == 1:
            add_guest(guests)
        elif choice == 2:
            display_guests(guests)
        elif choice == 3:
            generate_bill(guests)
        elif choice == 4:
            print("Exiting the program.")
        else:
            print("Invalid choice. Please try again. :)")


if __name__ == "__main__":
    main()
