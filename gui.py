"""Tkinter interface for the Cargo Tracking System."""

import tkinter as tk
from tkinter import messagebox, ttk

from auth import AuthManager, get_session
from database import DatabaseManager
from models import Cargo
from utils import IdGenerator

# Renk Paleti ve Tema Ayarları
THEME_BG = "#f3f5f8"
THEME_CARD_BG = "#f7f9fc"
THEME_ACCENT = "#0f766e"
THEME_ACCENT_DARK = "#115e59"
THEME_TEXT = "#0f172a"
THEME_MUTED = "#64748b"
THEME_BORDER = "#dbe2ea"


class MainAppWindow(tk.Tk):
    """The root Tkinter window and orchestrator."""

    def __init__(self, db, auth):
        super().__init__()
        self.db = db
        self.auth = auth
        self.session = get_session()
        self.title("Cargo Tracking System")
        self.geometry("900x640")
        self.minsize(860, 600)
        self._apply_theme()
        self._content_frame = ttk.Frame(self, padding=28)
        self._content_frame.pack(fill="both", expand=True)
        self._active_view = None
        self.show_customer_tracking()

    def _apply_theme(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        base_font = ("Segoe UI", 11)
        title_font = ("Segoe UI", 20, "bold")
        subtitle_font = ("Segoe UI", 11)
        link_font = ("Segoe UI", 10, "underline")

        self.configure(background=THEME_BG)
        style.configure("TFrame", background=THEME_BG)
        style.configure("TLabel", background=THEME_BG, foreground=THEME_TEXT, font=base_font)
        style.configure("Title.TLabel", font=title_font, foreground=THEME_TEXT, background=THEME_BG)
        style.configure("Subtitle.TLabel", font=subtitle_font, foreground=THEME_MUTED, background=THEME_BG)
        style.configure(
            "Card.TFrame",
            background=THEME_CARD_BG,
            borderwidth=1,
            relief="solid",
        )
        style.configure("Card.TLabel", background=THEME_CARD_BG, foreground=THEME_TEXT, font=base_font)
        style.configure("Muted.TLabel", background=THEME_BG, foreground=THEME_MUTED, font=base_font)
        style.configure("Header.TFrame", background=THEME_ACCENT)
        style.configure("Header.TLabel", background=THEME_ACCENT, foreground="#ffffff", font=base_font)
        style.configure(
            "TButton",
            font=base_font,
            padding=(10, 6),
            background="#e2e8f0",
            foreground=THEME_TEXT,
        )
        style.map(
            "TButton",
            background=[("active", "#cbd5e1")],
            foreground=[("active", THEME_TEXT)],
        )
        style.configure(
            "Accent.TButton",
            font=base_font,
            padding=(12, 6),
            background=THEME_ACCENT,
            foreground="#ffffff",
        )
        style.map(
            "Accent.TButton",
            background=[("active", THEME_ACCENT_DARK)],
            foreground=[("active", "#ffffff")],
        )
        style.configure("TEntry", padding=5, fieldbackground=THEME_CARD_BG)
        style.configure("TCombobox", padding=5, fieldbackground=THEME_CARD_BG, background=THEME_CARD_BG)
        style.configure("Link.TLabel", foreground=THEME_ACCENT, background=THEME_BG, font=link_font)
        style.map("Link.TLabel", foreground=[("active", THEME_ACCENT_DARK)])
        style.configure(
            "Treeview",
            background=THEME_CARD_BG,
            fieldbackground=THEME_CARD_BG,
            foreground=THEME_TEXT,
            rowheight=26,
        )
        style.map(
            "Treeview",
            background=[("selected", "#cfe7e4")],
            foreground=[("selected", THEME_TEXT)],
        )

    def _set_view(self, view):
        if self._active_view is not None:
            self._active_view.destroy()
        self._active_view = view
        self._active_view.pack(fill="both", expand=True)

    def show_login(self):
        view = LoginView(self._content_frame, self.auth, self._handle_login, self.show_customer_tracking)
        self._set_view(view)

    def show_customer_tracking(self):
        view = CustomerTrackingView(self._content_frame, self.db, self.show_login)
        self._set_view(view)

    def show_seller_dashboard(self):
        view = SellerDashboardView(
            self._content_frame,
            self.db,
            IdGenerator(),
            on_logout=self._handle_logout,
        )
        self._set_view(view)

    def show_courier_dashboard(self):
        view = CourierDashboardView(self._content_frame, self.db, on_logout=self._handle_logout)
        self._set_view(view)

    def _handle_logout(self):
        self.session.logout()
        self.show_customer_tracking()

    def _handle_login(self, user):
        self.session.login(user)
        if user.role == "seller":
            self.show_seller_dashboard()
        elif user.role == "courier":
            self.show_courier_dashboard()
        else:
            messagebox.showerror("Access Denied", "Unknown role for this account.")
            self.show_login()


class CustomerTrackingView(ttk.Frame):
    def __init__(self, master, db, on_staff_login=None):
        super().__init__(master)
        self.db = db
        self.on_staff_login = on_staff_login
        self._build_ui()

    def _build_ui(self):
        title = ttk.Label(self, text="Track Your Cargo", style="Title.TLabel")
        title.pack(pady=(14, 4))

        subtitle = ttk.Label(
            self,
            text="Find current status and full history with your tracking ID.",
            style="Subtitle.TLabel",
        )
        subtitle.pack(pady=(0, 16))

        card = ttk.Frame(self, style="Card.TFrame", padding=20)
        card.pack(padx=40, pady=10, fill="x")
        card.columnconfigure(0, weight=1)

        form = ttk.Frame(card, style="Card.TFrame")
        form.grid(row=0, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Tracking ID:", style="Card.TLabel").grid(
            row=0, column=0, padx=5, pady=8, sticky="w"
        )
        self._tracking_id_var = tk.StringVar()
        tracking_entry = ttk.Entry(form, textvariable=self._tracking_id_var, width=28)
        tracking_entry.grid(row=0, column=1, padx=5, pady=8, sticky="ew")

        search_button = ttk.Button(form, text="Search", command=self._on_search, style="Accent.TButton")
        search_button.grid(row=0, column=2, padx=8, pady=8)

        hint = ttk.Label(self, text="Seller or courier? Click here to login.", style="Link.TLabel", cursor="hand2")
        hint.pack(pady=(6, 12))
        hint.bind("<Button-1>", self._on_staff_login_click)

        results_frame = ttk.Frame(self, style="Card.TFrame", padding=16)
        results_frame.pack(padx=40, pady=(0, 20), fill="both", expand=True)

        results_label = ttk.Label(results_frame, text="Tracking Results", style="Card.TLabel")
        results_label.pack(anchor="w")

        results_body = ttk.Frame(results_frame, style="Card.TFrame")
        results_body.pack(pady=(6, 0), fill="both", expand=True)
        results_body.columnconfigure(0, weight=1)
        results_body.rowconfigure(0, weight=1)

        self._results = tk.Text(
            results_body,
            height=10,
            width=90,
            state="disabled",
            background=THEME_CARD_BG,
            foreground="#0f172a",
            borderwidth=1,
            relief="solid",
        )
        self._results.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(results_body, command=self._results.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self._results.configure(yscrollcommand=scroll.set)

    def _on_search(self):
        tracking_id = self._tracking_id_var.get().strip()
        if not tracking_id:
            messagebox.showerror("Invalid Input", "Please enter a Tracking ID.")
            return

        cargo, history = self.db.get_cargo_status(tracking_id)
        if cargo is None:
            messagebox.showinfo("Not Found", "No cargo found for the provided Tracking ID.")
            self._set_results("")
            return

        lines = [
            f"Tracking ID: {cargo.tracking_id}",
            f"Sender: {cargo.sender_name}",
            f"Receiver: {cargo.receiver_name}",
            f"Current Status: {cargo.status}",
            "",
            "Tracking History:",
        ]

        if not history:
            lines.append("No tracking history available.")
        else:
            for record in history:
                lines.append(f"{record.timestamp} - {record.location} - {record.status}")

        self._set_results("\n".join(lines))

    def _set_results(self, text):
        self._results.configure(state="normal")
        self._results.delete("1.0", tk.END)
        self._results.insert("1.0", text)
        self._results.configure(state="disabled")

    def _on_staff_login_click(self, _event):
        if self.on_staff_login:
            self.on_staff_login()


class LoginView(ttk.Frame):
    def __init__(self, master, auth, on_login=None, on_back=None):
        super().__init__(master)
        self.auth = auth
        self.on_login = on_login
        self.on_back = on_back
        self._build_ui()

    def _build_ui(self):
        title = ttk.Label(self, text="Staff Login", style="Title.TLabel")
        title.pack(pady=(14, 4))

        card = ttk.Frame(self, style="Card.TFrame", padding=20)
        card.pack(padx=40, pady=10)

        ttk.Label(card, text="Username:", style="Card.TLabel").grid(row=0, column=0, padx=5, pady=8)
        self._username_var = tk.StringVar()
        ttk.Entry(card, textvariable=self._username_var, width=25).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(card, text="Password:", style="Card.TLabel").grid(row=1, column=0, padx=5, pady=8)
        self._password_var = tk.StringVar()
        ttk.Entry(card, textvariable=self._password_var, width=25, show="*").grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(card, text="Login", command=self._on_submit, style="Accent.TButton").grid(row=2, column=0, columnspan=2, pady=12)

        back = ttk.Label(self, text="Back to Tracking", style="Link.TLabel", cursor="hand2")
        back.pack(pady=6)
        back.bind("<Button-1>", lambda e: self.on_back())

    def _on_submit(self):
        user = self.auth.login(self._username_var.get(), self._password_var.get())
        if user:
            self.on_login(user)
        else:
            messagebox.showerror("Error", "Invalid credentials")


class SellerDashboardView(ttk.Frame):
    def __init__(self, master, db, generator, on_logout=None):
        super().__init__(master)
        self.db = db
        self.generator = generator
        self.session = get_session()
        self.on_logout = on_logout
        self._branch_map = {}
        self._build_ui()

    def _build_ui(self):
        title_row = ttk.Frame(self)
        title_row.pack(fill="x", pady=(10, 0))
        ttk.Label(title_row, text="Seller Dashboard", style="Title.TLabel").pack(side="left")
        logout = ttk.Label(title_row, text="Sign Out", style="Link.TLabel", cursor="hand2")
        logout.pack(side="right")
        logout.bind("<Button-1>", lambda e: self.on_logout())

        card = ttk.Frame(self, style="Card.TFrame", padding=20)
        card.pack(padx=40, pady=10, fill="x")

        ttk.Label(card, text="Receiver Name:", style="Card.TLabel").grid(row=0, column=0, padx=5, pady=8)
        self._receiver_var = tk.StringVar()
        ttk.Entry(card, textvariable=self._receiver_var, width=30).grid(row=0, column=1, padx=5)

        ttk.Label(card, text="Receiver Address:", style="Card.TLabel").grid(row=1, column=0, padx=5, pady=8)
        self._address_var = tk.StringVar()
        ttk.Entry(card, textvariable=self._address_var, width=30).grid(row=1, column=1, padx=5)

        ttk.Label(card, text="Carrier:", style="Card.TLabel").grid(row=2, column=0, padx=5, pady=8)
        self._branch_var = tk.StringVar()
        self._branch_combo = ttk.Combobox(card, textvariable=self._branch_var, state="readonly")
        self._branch_combo.grid(row=2, column=1, padx=5)

        ttk.Button(card, text="Create Cargo", command=self._on_create, style="Accent.TButton").grid(row=3, column=0, columnspan=2, pady=12)
        
        # Sent Cargos List
        list_card = ttk.Frame(self, style="Card.TFrame", padding=10)
        list_card.pack(padx=40, pady=10, fill="both", expand=True)
        ttk.Label(list_card, text="My Sent Cargos", style="Subtitle.TLabel").pack(anchor="w", pady=(0, 5))
        
        self._tree = ttk.Treeview(list_card, columns=("tracking", "receiver", "address", "carrier", "status"), show="headings")
        self._tree.heading("tracking", text="Tracking ID")
        self._tree.heading("receiver", text="Receiver")
        self._tree.heading("address", text="Address")
        self._tree.heading("carrier", text="Carrier")
        self._tree.heading("status", text="Status")
        
        action_frame = ttk.Frame(list_card)
        action_frame.pack(side="bottom", fill="x", pady=(5, 0))
        ttk.Button(action_frame, text="Update Selected", command=self._on_update).pack(side="left", padx=(0, 10))
        ttk.Button(action_frame, text="Delete Selected", command=self._on_delete).pack(side="left")

        self._tree.pack(side="top", fill="both", expand=True)
        self._tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        self._load_branches()
        self._refresh_list()

    def _refresh_list(self):
        for i in self._tree.get_children():
            self._tree.delete(i)
        cargos = self.db.get_cargos_by_sender(self.session.current_user.username)
        for c in cargos:
            carrier_name = self.db.get_branch_name(c.carrier_id)
            if carrier_name is None:
                carrier_name = "Unknown"
            self._tree.insert("", "end", values=(c.tracking_id, c.receiver_name, c.receiver_address, carrier_name, c.status))

    def _load_branches(self):
        branches = self.db.get_branches()
        self._branch_map = {b.name: b.branch_id for b in branches}
        self._branch_combo["values"] = list(self._branch_map.keys())

    def _on_create(self):
        receiver = self._receiver_var.get().strip()
        address = self._address_var.get().strip()
        branch_name = self._branch_var.get()
        if receiver and address and branch_name:
            tracking_id = self.generator.generate_tracking_id()
            self.db.insert_cargo(
                tracking_id, 
                self.session.current_user.username, 
                receiver, 
                self._branch_map[branch_name], 
                "Created",
                receiver_address=address
            )
            messagebox.showinfo("Success", f"Cargo Created! ID: {tracking_id}")
            self._receiver_var.set("")
            self._address_var.set("")
            self._refresh_list()
        else:
            messagebox.showerror("Error", "Please fill in all fields.")

    def _on_tree_select(self, event):
        selected = self._tree.selection()
        if selected:
            values = self._tree.item(selected[0], "values")
            self._receiver_var.set(values[1])
            self._address_var.set(values[2])
            self._branch_var.set(values[3])

    def _on_update(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a cargo to update from the list.")
            return

        values = self._tree.item(selected[0], "values")
        tracking_id = values[0]
        
        receiver = self._receiver_var.get().strip()
        address = self._address_var.get().strip()
        branch_name = self._branch_var.get()
        
        if receiver and address and branch_name:
            self.db.update_cargo_details(
                tracking_id, 
                receiver, 
                address, 
                self._branch_map[branch_name]
            )
            messagebox.showinfo("Success", "Cargo Updated Successfully!")
            self._refresh_list()
        else:
            messagebox.showerror("Error", "Please fill in all fields.")

    def _on_delete(self):
        selected = self._tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a cargo to delete from the list.")
            return

        values = self._tree.item(selected[0], "values")
        tracking_id = values[0]
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this cargo?"):
            self.db.delete_cargo(tracking_id)
            messagebox.showinfo("Deleted", "Cargo Deleted Successfully!")
            self._receiver_var.set("")
            self._address_var.set("")
            self._branch_var.set("")
            self._refresh_list()


class CourierDashboardView(ttk.Frame):
    def __init__(self, master, db, on_logout=None):
        super().__init__(master)
        self.db = db
        self.session = get_session()
        self.on_logout = on_logout
        self._branch_id = self.db.get_user_branch_id(self.session.current_user.user_id)
        self._branch_name = self.db.get_branch_name(self._branch_id)
        self._build_ui()

    def _build_ui(self):
        title_row = ttk.Frame(self)
        title_row.pack(fill="x", pady=(10, 0))
        ttk.Label(title_row, text="Courier Dashboard", style="Title.TLabel").pack(side="left")
        logout = ttk.Label(title_row, text="Sign Out", style="Link.TLabel", cursor="hand2")
        logout.pack(side="right")
        logout.bind("<Button-1>", lambda e: self.on_logout())

        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill="x", padx=40, pady=(10, 0))
        ttk.Label(filter_frame, text="Search Receiver:").pack(side="left")
        self._filter_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self._filter_var).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Search", command=self._refresh_list).pack(side="left")
        ttk.Button(filter_frame, text="Clear", command=self._clear_filter).pack(side="left", padx=5)

        self._tree = ttk.Treeview(self, columns=("id", "tracking", "receiver", "address", "status"), show="headings")
        self._tree.heading("id", text="ID")
        self._tree.column("id", width=50)
        self._tree.heading("tracking", text="Tracking ID")
        self._tree.heading("receiver", text="Receiver")
        self._tree.heading("address", text="Address")
        self._tree.heading("status", text="Status")
        self._tree.pack(padx=40, pady=10, fill="both", expand=True)

        controls = ttk.Frame(self, padding=10)
        controls.pack()
        self._status_var = tk.StringVar()
        ttk.Combobox(controls, textvariable=self._status_var, values=["At Branch", "In Transit", "Delivered"]).pack(side="left", padx=5)
        ttk.Button(controls, text="Update Status", command=self._on_update, style="Accent.TButton").pack(side="left")

        self._refresh_list()

    def _clear_filter(self):
        self._filter_var.set("")
        self._refresh_list()

    def _refresh_list(self):
        for i in self._tree.get_children(): self._tree.delete(i)
        filter_text = self._filter_var.get().lower()
        for c in self.db.get_cargos_for_branch(self._branch_id):
            if filter_text == "" or filter_text in c.receiver_name.lower() or filter_text in c.tracking_id.lower():
                self._tree.insert("", "end", values=(c.cargo_id, c.tracking_id, c.receiver_name, c.receiver_address, c.status))

    def _on_update(self):
        selected = self._tree.selection()
        if selected:
            cargo_id = self._tree.item(selected[0])["values"][0]
            self.db.update_cargo_status(cargo_id, self._status_var.get(), self._branch_name)
            messagebox.showinfo("Success", "Status Updated")
            self._refresh_list()