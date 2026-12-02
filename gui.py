import math
import tkinter as tk
from tkinter import messagebox, ttk

from hotel import Hotel, MAX_ROOMS


class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Administrare hotel")
        self.geometry("900x540")
        self.minsize(740, 460)

        self.hotel = Hotel()
        self.name_var = tk.StringVar()
        self.room_var = tk.StringVar()
        self.bill_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.selected_guest_var = tk.StringVar(value="Selectați un oaspete din listă")
        self.status_var = tk.StringVar(value="Gata.")

        self._build_layout()
        self._refresh_table()
        self.name_entry.focus_set()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self):
        header = ttk.Frame(self, padding=(16, 14, 16, 8))
        header.pack(fill=tk.X)
        ttk.Label(header, text="Administrare hotel", font=("TkDefaultFont", 18, "bold")).pack(anchor=tk.W)
        ttk.Label(header, text="Adăugați oaspeți, gestionați facturile și înregistrați check-out-ul.").pack(anchor=tk.W, pady=(3, 0))

        content = ttk.Frame(self, padding=(16, 8, 16, 12))
        content.pack(fill=tk.BOTH, expand=True)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        self._build_form(content)
        self._build_guest_list(content)

        ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=(8, 5)).pack(side=tk.BOTTOM, fill=tk.X)

    def _build_form(self, parent):
        form = ttk.LabelFrame(parent, text="Înregistrare", padding=14)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        form.columnconfigure(0, weight=1)

        ttk.Label(form, text="Numele oaspetelui").grid(row=0, column=0, sticky=tk.W, pady=(0, 4))
        self.name_entry = ttk.Entry(form, textvariable=self.name_var, width=27)
        self.name_entry.grid(row=1, column=0, sticky=tk.EW, pady=(0, 12))
        self.name_entry.bind("<Return>", lambda _event: self.room_entry.focus_set())

        ttk.Label(form, text=f"Numărul camerei (1–{MAX_ROOMS})").grid(row=2, column=0, sticky=tk.W, pady=(0, 4))
        self.room_entry = ttk.Spinbox(form, from_=1, to=MAX_ROOMS, textvariable=self.room_var, width=25)
        self.room_entry.grid(row=3, column=0, sticky=tk.EW, pady=(0, 10))
        self.room_entry.bind("<Return>", lambda _event: self.add_guest())

        ttk.Button(form, text="Adaugă oaspete", command=self.add_guest).grid(row=4, column=0, sticky=tk.EW, pady=(0, 16))
        ttk.Separator(form).grid(row=5, column=0, sticky=tk.EW, pady=(0, 14))

        ttk.Label(form, text="Oaspete selectat").grid(row=6, column=0, sticky=tk.W, pady=(0, 4))
        ttk.Label(form, textvariable=self.selected_guest_var, wraplength=210).grid(row=7, column=0, sticky=tk.W, pady=(0, 12))
        ttk.Label(form, text="Sumă factură").grid(row=8, column=0, sticky=tk.W, pady=(0, 4))
        self.bill_entry = ttk.Entry(form, textvariable=self.bill_var, width=27, state=tk.DISABLED)
        self.bill_entry.grid(row=9, column=0, sticky=tk.EW, pady=(0, 8))
        self.bill_entry.bind("<Return>", lambda _event: self.generate_bill())

        self.bill_button = ttk.Button(form, text="Salvează factura", command=self.generate_bill, state=tk.DISABLED)
        self.bill_button.grid(row=10, column=0, sticky=tk.EW, pady=3)
        self.checkout_button = ttk.Button(form, text="Check-out", command=self.check_out, state=tk.DISABLED)
        self.checkout_button.grid(row=11, column=0, sticky=tk.EW, pady=3)

    def _build_guest_list(self, parent):
        frame = ttk.LabelFrame(parent, text="Oaspeți cazați", padding=12)
        frame.grid(row=0, column=1, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        top = ttk.Frame(frame)
        top.grid(row=0, column=0, sticky=tk.EW, pady=(0, 8))
        top.columnconfigure(1, weight=1)
        ttk.Label(top, text="Căutare").grid(row=0, column=0, padx=(0, 8))
        search = ttk.Entry(top, textvariable=self.search_var)
        search.grid(row=0, column=1, sticky=tk.EW)
        self.search_var.trace_add("write", lambda *_args: self._refresh_table())

        self.count_label = ttk.Label(frame, text="0 oaspeți")
        self.count_label.grid(row=1, column=0, sticky=tk.W, pady=(0, 6))

        table_frame = ttk.Frame(frame)
        table_frame.grid(row=2, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("room", "name", "bill")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.table.heading("room", text="Cameră")
        self.table.heading("name", text="Nume")
        self.table.heading("bill", text="Factură")
        self.table.column("room", width=85, anchor=tk.CENTER, stretch=False)
        self.table.column("name", width=240, minwidth=120)
        self.table.column("bill", width=120, anchor=tk.E, stretch=False)
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.bind("<<TreeviewSelect>>", self._on_select)

        self.empty_label = ttk.Label(table_frame, text="Nu există oaspeți înregistrați.", foreground="#666666")
        self.empty_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _refresh_table(self):
        selected = self.table.selection()[0] if hasattr(self, "table") and self.table.selection() else None
        query = self.search_var.get().strip().casefold()
        guests = self.hotel.get_guests()
        visible_guests = [guest for guest in guests if query in guest.name.casefold() or query in str(guest.room_number)]

        self.table.delete(*self.table.get_children())
        for guest in visible_guests:
            room = str(guest.room_number)
            self.table.insert("", tk.END, iid=room, values=(room, guest.name, f"{guest.bill:.2f}"))

        self.count_label.configure(text=f"{len(visible_guests)} din {len(guests)} oaspeți")
        self.empty_label.configure(text="Nu există oaspeți înregistrați." if not guests else "Niciun rezultat pentru această căutare.")
        self.empty_label.place_forget() if visible_guests else self.empty_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        if selected and self.table.exists(selected):
            self.table.selection_set(selected)
            self._show_selected_guest(int(selected))
        elif selected:
            self._clear_selection()

    def _selected_room(self):
        selection = self.table.selection()
        return int(selection[0]) if selection else None

    def _show_selected_guest(self, room_number):
        guest = self.hotel.get_guest(room_number)
        if guest is None:
            self._clear_selection()
            return
        self.selected_guest_var.set(f"{guest.name} · camera {room_number}")
        self.bill_var.set(f"{guest.bill:.2f}" if guest.bill else "")
        self.bill_entry.configure(state=tk.NORMAL)
        self.bill_button.configure(state=tk.NORMAL)
        self.checkout_button.configure(state=tk.NORMAL)

    def _clear_selection(self):
        self.selected_guest_var.set("Selectați un oaspete din listă")
        self.bill_var.set("")
        self.bill_entry.configure(state=tk.DISABLED)
        self.bill_button.configure(state=tk.DISABLED)
        self.checkout_button.configure(state=tk.DISABLED)

    def _on_select(self, _event):
        room_number = self._selected_room()
        if room_number is None:
            self._clear_selection()
        else:
            self._show_selected_guest(room_number)

    def add_guest(self):
        try:
            room_number = int(self.room_var.get())
        except ValueError:
            messagebox.showerror("Cameră invalidă", "Introduceți un număr întreg pentru cameră.")
            return

        try:
            guest = self.hotel.add_guest(self.name_var.get(), room_number)
        except ValueError as error:
            messagebox.showerror("Nu se poate adăuga oaspetele", str(error))
            return

        self.name_var.set("")
        self.room_var.set("")
        self.search_var.set("")
        self._refresh_table()
        self.table.selection_set(str(room_number))
        self._show_selected_guest(room_number)
        self.status_var.set(f"{guest.name} a fost înregistrat(ă) în camera {room_number}.")
        self.name_entry.focus_set()

    def generate_bill(self):
        room_number = self._selected_room()
        if room_number is None:
            return
        try:
            amount = float(self.bill_var.get().replace(",", "."))
            if not math.isfinite(amount):
                raise ValueError
        except ValueError:
            messagebox.showerror("Sumă invalidă", "Introduceți o sumă numerică validă, de exemplu 250.00.")
            return
        try:
            guest = self.hotel.set_bill(room_number, amount)
        except ValueError as error:
            messagebox.showerror("Sumă invalidă", str(error))
            return

        self._refresh_table()
        self.table.selection_set(str(room_number))
        self.status_var.set(f"Factura pentru {guest.name}, camera {room_number}: {amount:.2f}.")

    def check_out(self):
        room_number = self._selected_room()
        if room_number is None:
            return
        guest = self.hotel.get_guest(room_number)
        if guest is None:
            return
        confirmed = messagebox.askyesno(
            "Confirmare check-out",
            f"Înregistrați check-out pentru {guest.name}, camera {room_number}?\nFactura: {guest.bill:.2f}",
        )
        if not confirmed:
            return

        self.hotel.check_out(room_number)
        self._refresh_table()
        self.status_var.set(f"Check-out înregistrat pentru {guest.name}, camera {room_number}.")

    def _on_close(self):
        self.hotel.close()
        self.destroy()


if __name__ == "__main__":
    HotelApp().mainloop()
