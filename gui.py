import math
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from hotel import Hotel, MAX_ROOMS


class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Administrare hotel")
        self.geometry("1180x680")
        self.minsize(900, 560)
        self.attributes("-alpha", 1.0)
        self._blank_icon = tk.PhotoImage(width=1, height=1)
        self._blank_icon.transparency_set(0, 0, True)
        self.iconphoto(True, self._blank_icon)

        self.hotel = Hotel()
        self._configure_styles()
        today = date.today()
        self.name_var = tk.StringVar()
        self.room_var = tk.StringVar()
        self.arrival_var = tk.StringVar(value=today.isoformat())
        self.departure_var = tk.StringVar(value=(today + timedelta(days=1)).isoformat())
        self.rate_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.selected_guest_var = tk.StringVar(value="Selectați un oaspete din listă")
        self.status_var = tk.StringVar(value="Gata.")

        self._build_layout()
        self._refresh_table()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _configure_styles(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background="#000000", foreground="#e7eaf0")
        style.configure("TFrame", background="#000000")
        style.configure("Header.TFrame", background="#000000")
        style.configure("HeaderTitle.TLabel", background="#000000", foreground="#f5f7fa", font=("Segoe UI", 21, "bold"))
        style.configure("HeaderSub.TLabel", background="#000000", foreground="#a5adba", font=("Segoe UI", 10))
        style.configure("Eyebrow.TLabel", background="#000000", foreground="#79a9e8", font=("Segoe UI", 8, "bold"))
        style.configure("Panel.TLabelframe", background="#0b0b0b", bordercolor="#292929", relief="solid", borderwidth=1)
        style.configure("Panel.TLabelframe.Label", background="#0b0b0b", foreground="#f0f2f6", font=("Segoe UI", 11, "bold"))
        style.configure("Panel.TFrame", background="#0b0b0b")
        style.configure("Panel.TLabel", background="#0b0b0b", foreground="#e1e5eb")
        style.configure("Muted.TLabel", background="#0b0b0b", foreground="#929baa", font=("Segoe UI", 9))
        style.configure("TLabel", background="#000000", foreground="#e1e5eb")
        style.configure("TEntry", padding=(8, 7), fieldbackground="#151515", foreground="#f0f2f6", insertcolor="#f0f2f6", bordercolor="#333333")
        style.configure("TSpinbox", padding=(8, 6), fieldbackground="#151515", foreground="#f0f2f6", bordercolor="#333333", arrowcolor="#c4cad4")
        style.configure("TButton", padding=(11, 8), background="#202020", foreground="#e3e7ed", bordercolor="#363636", font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#303030"), ("disabled", "#171717")], foreground=[("disabled", "#737b89")])
        style.configure("Primary.TButton", background="#285a91", foreground="#ffffff", bordercolor="#3970ad")
        style.map("Primary.TButton", background=[("active", "#3470ae"), ("disabled", "#303943")], foreground=[("disabled", "#8993a1")])
        style.configure("Checkout.TButton", background="#38231f", foreground="#f2a092", bordercolor="#57332e")
        style.map("Checkout.TButton", background=[("active", "#4a2b26"), ("disabled", "#242326")])
        style.configure("Treeview", background="#0b0b0b", fieldbackground="#0b0b0b", foreground="#e1e5eb", rowheight=34, bordercolor="#292929", font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#181818", foreground="#aeb8c6", font=("Segoe UI", 9, "bold"), padding=(8, 10), relief="flat")
        style.map("Treeview", background=[("selected", "#294669")], foreground=[("selected", "#ffffff")])
        style.configure("Status.TLabel", background="#0b0b0b", foreground="#9ea7b5", padding=(14, 8), font=("Segoe UI", 9))

    def _build_layout(self):
        self.configure(background="#000000")
        header = ttk.Frame(self, style="Header.TFrame", padding=(26, 19, 26, 19))
        header.pack(fill=tk.X)
        ttk.Label(header, text="HOTEL  /  MANAGEMENT", style="Eyebrow.TLabel").pack(anchor=tk.W, pady=(0, 4))
        ttk.Label(header, text="Administrare hotel", style="HeaderTitle.TLabel").pack(anchor=tk.W)
        ttk.Label(header, text="Rezervări, ocupare și performanță financiară într-un singur loc.", style="HeaderSub.TLabel").pack(anchor=tk.W, pady=(4, 0))

        content = ttk.Frame(self, padding=(22, 18, 22, 18))
        content.pack(fill=tk.BOTH, expand=True)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)
        self._build_form(content)
        self._build_guest_list(content)
        ttk.Label(self, textvariable=self.status_var, style="Status.TLabel", anchor=tk.W).pack(side=tk.BOTTOM, fill=tk.X)

    def _build_form(self, parent):
        form = ttk.LabelFrame(parent, text="  Acțiuni  ", style="Panel.TLabelframe", padding=18)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 18))
        form.columnconfigure(0, weight=1)
        ttk.Label(form, text="Gestionează rezervările și rapoartele.", style="Muted.TLabel", wraplength=220).grid(row=0, column=0, sticky=tk.W, pady=(0, 14))
        ttk.Button(form, text="Rezervare nouă", style="Primary.TButton", command=self._open_reservation_dialog).grid(row=1, column=0, sticky=tk.EW, pady=(0, 16))
        ttk.Separator(form).grid(row=2, column=0, sticky=tk.EW, pady=(0, 13))
        ttk.Label(form, text="REZERVARE SELECTATĂ", style="Muted.TLabel").grid(row=3, column=0, sticky=tk.W, pady=(0, 7))
        ttk.Label(form, textvariable=self.selected_guest_var, style="Panel.TLabel", wraplength=235, justify=tk.LEFT).grid(row=4, column=0, sticky=tk.W, pady=(0, 10))
        self.checkout_button = ttk.Button(form, text="Înregistrează check-out", style="Checkout.TButton", command=self.check_out, state=tk.DISABLED)
        self.checkout_button.grid(row=5, column=0, sticky=tk.EW)
        ttk.Separator(form).grid(row=6, column=0, sticky=tk.EW, pady=13)
        ttk.Label(form, text="RAPOARTE", style="Muted.TLabel").grid(row=7, column=0, sticky=tk.W, pady=(0, 7))
        ttk.Button(form, text="Rezumat financiar", command=self.show_financial_summary).grid(row=8, column=0, sticky=tk.EW, pady=(0, 6))
        ttk.Button(form, text="Calendar de ocupare", command=self.show_occupancy_calendar).grid(row=9, column=0, sticky=tk.EW)

    def _open_reservation_dialog(self):
        if getattr(self, "reservation_window", None) is not None and self.reservation_window.winfo_exists():
            self.reservation_window.lift()
            self.reservation_name_entry.focus_set()
            return

        window = tk.Toplevel(self)
        self.reservation_window = window
        window.title("Rezervare nouă")
        window.geometry("460x590")
        window.resizable(False, False)
        window.transient(self)
        window.grab_set()
        window.protocol("WM_DELETE_WINDOW", self._close_reservation_dialog)

        body = ttk.Frame(window, padding=24)
        body.pack(fill=tk.BOTH, expand=True)
        ttk.Label(body, text="Rezervare nouă", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(body, text="Introdu datele oaspetelui și ale sejurului.").grid(row=1, column=0, sticky=tk.W, pady=(4, 18))
        fields = [
            ("Numele oaspetelui", self.name_var, "entry"),
            (f"Numărul camerei (1–{MAX_ROOMS})", self.room_var, "room"),
            ("Data sosirii (YYYY-MM-DD)", self.arrival_var, "entry"),
            ("Data plecării (YYYY-MM-DD)", self.departure_var, "entry"),
            ("Tarif pe noapte", self.rate_var, "entry"),
        ]
        for index, (label, variable, kind) in enumerate(fields):
            row = 2 + index * 2
            ttk.Label(body, text=label).grid(row=row, column=0, sticky=tk.W, pady=(0, 5))
            if kind == "room":
                widget = ttk.Spinbox(body, from_=1, to=MAX_ROOMS, textvariable=variable)
            else:
                widget = ttk.Entry(body, textvariable=variable)
            widget.grid(row=row + 1, column=0, sticky=tk.EW, pady=(0, 12))
            if index == 0:
                self.reservation_name_entry = widget

        ttk.Separator(body).grid(row=12, column=0, sticky=tk.EW, pady=(2, 14))
        buttons = ttk.Frame(body)
        buttons.grid(row=13, column=0, sticky=tk.EW)
        buttons.columnconfigure(0, weight=1)
        ttk.Button(buttons, text="Anulează", command=self._close_reservation_dialog).grid(row=0, column=0, sticky=tk.EW, padx=(0, 8))
        ttk.Button(buttons, text="Salvează rezervarea", style="Primary.TButton", command=self.add_guest).grid(row=0, column=1, sticky=tk.EW)
        body.columnconfigure(0, weight=1)
        window.bind("<Return>", lambda _event: self.add_guest())
        window.bind("<Escape>", lambda _event: self._close_reservation_dialog())
        self.reservation_name_entry.focus_set()

    def _close_reservation_dialog(self):
        window = getattr(self, "reservation_window", None)
        if window is not None and window.winfo_exists():
            window.grab_release()
            window.destroy()
        self.reservation_window = None

    def show_financial_summary(self):
        today = date.today()
        window = tk.Toplevel(self)
        window.title("Rezumat financiar")
        window.geometry("430x260")
        window.transient(self)
        window.grab_set()

        start_var = tk.StringVar(value=today.replace(day=1).isoformat())
        end_var = tk.StringVar(value=(today + timedelta(days=1)).isoformat())
        body = ttk.Frame(window, padding=16)
        body.pack(fill=tk.BOTH, expand=True)
        ttk.Label(body, text="Perioadă (data de final nu este inclusă)").grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        ttk.Label(body, text="De la (YYYY-MM-DD)").grid(row=1, column=0, sticky=tk.W, pady=4)
        ttk.Entry(body, textvariable=start_var, width=18).grid(row=1, column=1, sticky=tk.EW, pady=4)
        ttk.Label(body, text="Până la (YYYY-MM-DD)").grid(row=2, column=0, sticky=tk.W, pady=4)
        ttk.Entry(body, textvariable=end_var, width=18).grid(row=2, column=1, sticky=tk.EW, pady=4)
        result_var = tk.StringVar(value="Alegeți perioada și apăsați Actualizează.")
        ttk.Label(body, textvariable=result_var, justify=tk.LEFT).grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(16, 8))

        def update_summary():
            try:
                summary = self.hotel.get_financial_summary(start_var.get(), end_var.get())
            except ValueError as error:
                messagebox.showerror("Perioadă invalidă", str(error), parent=window)
                return
            result_var.set(
                f"Rezervări în interval: {summary['reservations']}\n"
                f"Nopți rezervate: {summary['nights']}\n"
                f"Venit estimat: {summary['revenue']:.2f}"
            )

        ttk.Button(body, text="Actualizează", command=update_summary).grid(row=3, column=0, columnspan=2, sticky=tk.EW, pady=(8, 0))
        body.columnconfigure(1, weight=1)
        update_summary()

    def show_occupancy_calendar(self):
        today = date.today()
        window = tk.Toplevel(self)
        window.title("Calendar de ocupare")
        window.geometry("1180x680")
        window.minsize(760, 420)
        window.transient(self)

        start_var = tk.StringVar(value=today.isoformat())
        end_var = tk.StringVar(value=(today + timedelta(days=7)).isoformat())
        header = ttk.Frame(window, padding=12)
        header.pack(fill=tk.X)
        ttk.Label(header, text="De la (YYYY-MM-DD)").pack(side=tk.LEFT)
        ttk.Entry(header, textvariable=start_var, width=13).pack(side=tk.LEFT, padx=(6, 14))
        ttk.Label(header, text="Până la (YYYY-MM-DD, exclusiv)").pack(side=tk.LEFT)
        ttk.Entry(header, textvariable=end_var, width=13).pack(side=tk.LEFT, padx=6)
        ttk.Button(header, text="Afișează", command=lambda: refresh_calendar()).pack(side=tk.LEFT, padx=(8, 0))
        status_var = tk.StringVar()
        ttk.Label(window, textvariable=status_var, padding=(12, 0, 12, 8)).pack(anchor=tk.W)

        table_frame = ttk.Frame(window, padding=(12, 0, 12, 12))
        table_frame.pack(fill=tk.BOTH, expand=True)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        calendar = ttk.Treeview(table_frame, show="headings")
        yscroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=calendar.yview)
        xscroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=calendar.xview)
        calendar.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        calendar.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")

        def refresh_calendar():
            try:
                start = self.hotel._parse_date(start_var.get(), "start")
                end = self.hotel._parse_date(end_var.get(), "end")
                if end <= start:
                    raise ValueError("Data de final trebuie să fie după data de început.")
                if (end - start).days > 31:
                    raise ValueError("Alegeți un interval de cel mult 31 de zile.")
                reservations = self.hotel.get_reservations_overlapping(start, end)
            except ValueError as error:
                messagebox.showerror("Perioadă invalidă", str(error), parent=window)
                return

            days = [(start + timedelta(days=offset)) for offset in range((end - start).days)]
            columns = ("room",) + tuple(day.isoformat() for day in days)
            calendar.configure(columns=columns)
            calendar.heading("room", text="Cameră")
            calendar.column("room", width=70, minwidth=70, stretch=False, anchor=tk.CENTER)
            for day in days:
                key = day.isoformat()
                calendar.heading(key, text=day.strftime("%d.%m"))
                calendar.column(key, width=100, minwidth=80, stretch=False, anchor=tk.CENTER)
            calendar.delete(*calendar.get_children())
            by_room = {}
            for guest in reservations:
                by_room.setdefault(guest.room_number, []).append(guest)
            occupied = set(by_room)
            for room in range(1, MAX_ROOMS + 1):
                cells = [str(room)]
                for day in days:
                    guest = next((g for g in by_room.get(room, [])
                                  if date.fromisoformat(g.arrival_date) <= day < date.fromisoformat(g.departure_date)), None)
                    cells.append(guest.name if guest else "Liberă")
                calendar.insert("", tk.END, values=cells, tags=("occupied" if room in occupied else "available",))
            calendar.tag_configure("occupied", background="#462b2a", foreground="#ffc2b8")
            calendar.tag_configure("available", background="#202d29", foreground="#b5ddc1")
            status_var.set(f"Camere ocupate în interval: {len(occupied)} · libere: {MAX_ROOMS - len(occupied)}. Vișiniu = ocupată; verde închis = liberă.")

        refresh_calendar()

    def _build_guest_list(self, parent):
        frame = ttk.LabelFrame(parent, text="  Rezervări active  ", style="Panel.TLabelframe", padding=16)
        frame.grid(row=0, column=1, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)
        top = ttk.Frame(frame)
        top.grid(row=0, column=0, sticky=tk.EW, pady=(0, 8))
        top.columnconfigure(1, weight=1)
        ttk.Label(top, text="Caută după nume sau cameră").grid(row=0, column=0, padx=(0, 10))
        ttk.Entry(top, textvariable=self.search_var, width=30).grid(row=0, column=1, sticky=tk.EW)
        self.search_var.trace_add("write", lambda *_args: self._refresh_table())
        self.count_label = ttk.Label(frame, text="0 rezervări", style="Muted.TLabel")
        self.count_label.grid(row=1, column=0, sticky=tk.W, pady=(0, 6))
        table_frame = ttk.Frame(frame)
        table_frame.grid(row=2, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        columns = ("room", "name", "arrival", "departure", "nights", "rate", "bill")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = {"room": "CAMERĂ", "name": "OASPETE", "arrival": "SOSIRE", "departure": "PLECARE", "nights": "NOPȚI", "rate": "TARIF / NOAPTE", "bill": "TOTAL"}
        widths = {"room": 60, "name": 150, "arrival": 100, "departure": 100, "nights": 55, "rate": 90, "bill": 90}
        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor=tk.CENTER if column != "name" else tk.W, stretch=column == "name")
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.bind("<<TreeviewSelect>>", self._on_select)
        self.table.tag_configure("odd", background="#121212")
        self.table.tag_configure("even", background="#0b0b0b")
        self.empty_label = ttk.Label(table_frame, text="Nu există rezervări.", foreground="#929baa", background="#0b0b0b")
        self.empty_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _refresh_table(self):
        selected = self.table.selection()[0] if hasattr(self, "table") and self.table.selection() else None
        query = self.search_var.get().strip().casefold()
        guests = self.hotel.get_guests()
        visible = [g for g in guests if query in g.name.casefold() or query in str(g.room_number)]
        self.table.delete(*self.table.get_children())
        for index, guest in enumerate(visible):
            nights = (date.fromisoformat(guest.departure_date) - date.fromisoformat(guest.arrival_date)).days
            self.table.insert("", tk.END, iid=str(guest.room_number), values=(guest.room_number, guest.name, guest.arrival_date, guest.departure_date, nights, f"{guest.nightly_rate:.2f}", f"{guest.bill:.2f}"), tags=("even" if index % 2 == 0 else "odd",))
        self.count_label.configure(text=f"Afișate {len(visible)} din {len(guests)} rezervări")
        self.empty_label.configure(text="Nu există rezervări." if not guests else "Niciun rezultat pentru această căutare.")
        self.empty_label.place_forget() if visible else self.empty_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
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
        self.selected_guest_var.set(f"{guest.name} · camera {room_number}\n{guest.arrival_date} – {guest.departure_date}\nTotal: {guest.bill:.2f}")
        self.checkout_button.configure(state=tk.NORMAL)

    def _clear_selection(self):
        self.selected_guest_var.set("Selectați un oaspete din listă")
        self.checkout_button.configure(state=tk.DISABLED)

    def _on_select(self, _event):
        room = self._selected_room()
        self._show_selected_guest(room) if room is not None else self._clear_selection()

    def add_guest(self):
        try:
            room = int(self.room_var.get())
            rate = float(self.rate_var.get().replace(",", "."))
            if not math.isfinite(rate):
                raise ValueError
            guest = self.hotel.add_guest(self.name_var.get(), room, self.arrival_var.get(), self.departure_var.get(), rate)
        except ValueError as error:
            messagebox.showerror("Date invalide", str(error) or "Introduceți un tarif numeric valid.", parent=getattr(self, "reservation_window", self))
            return
        nights = (date.fromisoformat(guest.departure_date) - date.fromisoformat(guest.arrival_date)).days
        self.name_var.set("")
        self.room_var.set("")
        self.rate_var.set("")
        self.search_var.set("")
        self._refresh_table()
        self.table.selection_set(str(room))
        self._show_selected_guest(room)
        self.status_var.set(f"Rezervare pentru {guest.name}: {nights} nopți × {rate:.2f} = {guest.bill:.2f}.")
        self._close_reservation_dialog()

    def check_out(self):
        room = self._selected_room()
        if room is None:
            return
        guest = self.hotel.get_guest(room)
        if guest is None:
            return
        if messagebox.askyesno("Confirmare check-out", f"Înregistrați check-out pentru {guest.name}, camera {room}?\nFactura: {guest.bill:.2f}"):
            self.hotel.check_out(room)
            self._refresh_table()
            self.status_var.set(f"Check-out înregistrat pentru {guest.name}, camera {room}.")

    def _on_close(self):
        self.hotel.close()
        self.destroy()


if __name__ == "__main__":
    HotelApp().mainloop()
