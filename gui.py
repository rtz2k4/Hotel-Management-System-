import tkinter as tk
from tkinter import ttk, messagebox

from hotel import Hotel, MAX_ROOMS


class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel Management System")
        self.geometry("720x420")
        self.minsize(600, 360)

        self.hotel = Hotel()

        self.name_var = tk.StringVar()
        self.room_var = tk.StringVar()
        self.bill_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready.")

        self._build_status_bar()
        self._build_form()
        self._build_table()
        self._refresh_table()

    # ---------- Layout ----------

    def _build_form(self):
        form = ttk.LabelFrame(self, text="Add Guest", padding=10)
        form.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(form, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=4)
        name_entry = ttk.Entry(form, textvariable=self.name_var, width=24)
        name_entry.grid(row=1, column=0, pady=(0, 8))
        name_entry.focus()

        ttk.Label(form, text=f"Room number (1-{MAX_ROOMS}):").grid(row=2, column=0, sticky=tk.W, pady=4)
        room_entry = ttk.Entry(form, textvariable=self.room_var, width=24)
        room_entry.grid(row=3, column=0, pady=(0, 8))
        room_entry.bind("<Return>", lambda _: self.add_guest())

        ttk.Button(form, text="Add Guest", command=self.add_guest).grid(row=4, column=0, sticky=tk.EW, pady=(4, 16))

        ttk.Separator(form).grid(row=5, column=0, sticky=tk.EW, pady=8)

        ttk.Label(form, text="Bill for selected guest:").grid(row=6, column=0, sticky=tk.W, pady=4)
        bill_entry = ttk.Entry(form, textvariable=self.bill_var, width=24)
        bill_entry.grid(row=7, column=0, pady=(0, 8))
        bill_entry.bind("<Return>", lambda _: self.generate_bill())

        ttk.Button(form, text="Generate Bill", command=self.generate_bill).grid(row=8, column=0, sticky=tk.EW, pady=4)
        ttk.Button(form, text="Check-out", command=self.check_out).grid(row=9, column=0, sticky=tk.EW, pady=4)

    def _build_table(self):
        frame = ttk.LabelFrame(self, text="Guest List", padding=10)
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=10)

        columns = ("room", "name", "bill")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        self.table.heading("room", text="Room")
        self.table.heading("name", text="Name")
        self.table.heading("bill", text="Bill")
        self.table.column("room", width=70, anchor=tk.CENTER)
        self.table.column("name", width=220)
        self.table.column("bill", width=100, anchor=tk.E)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.table.bind("<<TreeviewSelect>>", self._on_select)

    def _build_status_bar(self):
        bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=(6, 2))
        bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ---------- Helpers ----------

    def _refresh_table(self):
        self.table.delete(*self.table.get_children())
        for guest in self.hotel.get_guests():
            self.table.insert("", tk.END, iid=str(guest.room_number), values=(
                guest.room_number, guest.name, f"{guest.bill:.2f}"
            ))

    def _selected_room(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("No selection", "Please select a guest from the list first.")
            return None
        return int(selection[0])

    def _on_select(self, _event):
        selection = self.table.selection()
        if selection:
            guest = self.hotel.get_guest(int(selection[0]))
            if guest is None:
                return
            self.bill_var.set(f"{guest.bill:.2f}" if guest.bill else "")

    # ---------- Actions ----------

    def add_guest(self):
        name = self.name_var.get().strip()
        try:
            room_number = int(self.room_var.get())
        except ValueError:
            messagebox.showerror("Invalid room", "Room number must be a whole number.")
            return

        try:
            guest = self.hotel.add_guest(name, room_number)
        except ValueError as error:
            messagebox.showerror("Cannot add guest", str(error))
            return

        self._refresh_table()
        self.name_var.set("")
        self.room_var.set("")
        self.status_var.set(f"Guest {guest.name} added to room {room_number}.")

    def generate_bill(self):
        room_number = self._selected_room()
        if room_number is None:
            return

        try:
            amount = float(self.bill_var.get())
        except ValueError:
            messagebox.showerror("Invalid amount", "Bill must be a number.")
            return
        try:
            guest = self.hotel.set_bill(room_number, amount)
        except ValueError as error:
            messagebox.showerror("Invalid amount", str(error))
            return
        self._refresh_table()
        self.table.selection_set(str(room_number))
        self.status_var.set(f"Bill of {amount:.2f} generated for {guest.name} (room {room_number}).")

    def check_out(self):
        room_number = self._selected_room()
        if room_number is None:
            return

        guest = self.hotel.get_guest(room_number)
        if guest is None:
            return
        if not messagebox.askyesno("Check-out", f"Check out {guest.name} from room {room_number}?\nBill: {guest.bill:.2f}"):
            return

        guest = self.hotel.check_out(room_number)
        self._refresh_table()
        self.bill_var.set("")
        self.status_var.set(f"{guest.name} checked out from room {room_number}.")


if __name__ == "__main__":
    HotelApp().mainloop()
