# gui.py
# [R9] Tkinter GUI kept separate from domain/model classes

import hashlib
import os
import tkinter as tk
from tkinter import messagebox, ttk

from exceptions import (
    CampusRunnerError,
    InvalidOrderError,
    PaymentError,
    RunnerUnavailableError,
)
from models import Delivery, FoodOrder
from orders import Order, Runner
from payments import CardPayment, CashPayment, Payment, WalletPayment
from user import Customer, Menu, MenuItem, User, VIPCustomer


class CafeGUI:  # [R10]
    """Modern tabbed Tkinter GUI for the Campus Cafe & Runner Ordering System."""

    # Palette
    BG_MAIN = "#F1F5F9"
    BG_CARD = "#FFFFFF"
    PRIMARY = "#065F46"       # Deep Emerald
    PRIMARY_HOVER = "#047857"
    ACCENT = "#0284C7"        # Ocean Blue
    PURPLE = "#6D28D9"        # OOP Tour Accent
    TEXT_DARK = "#0F172A"
    TEXT_MUTED = "#64748B"
    BORDER = "#CBD5E1"

    CATALOG = [
        # --- FOOD (11 items) ---
        ("FOOD-001", "Nasi + Ayam Kari + Sayur", "Rice with chicken curry and vegetables", 8.00, "Food", "images/nasi_ayam_kari.png", "curry", "#B45309", "#FEF3C7"),
        ("FOOD-002", "Nasi + Ayam Bawang + Sayur", "Rice with spiced onion chicken gravy and vegetables", 8.00, "Food", "images/nasi_ayam_bawang.png", "curry", "#C2410C", "#FFEDD5"),
        ("FOOD-003", "Nasi + Ayam Madu + Sayur", "Rice with honey chicken, curries, and vegetables", 8.00, "Food", "images/nasi_ayam_madu.png", "chicken", "#D97706", "#FFFBEB"),
        ("FOOD-004", "Nasi + Daging Kari + Sayur", "Rice with beef curry and vegetables", 9.00, "Food", "images/nasi_daging_kari.png", "curry", "#92400E", "#FDE68A"),
        ("FOOD-005", "Nasi + Daging Kicap + Sayur", "Rice with beef in soy sauce gravy and vegetables", 9.00, "Food", "images/nasi_daging_kicap.png", "rice", "#78350F", "#FEF3C7"),
        ("FOOD-006", "Nasi Lemak", "Coconut rice with sambal, anchovies, peanuts, egg, and cucumber", 5.40, "Food", "images/nasi_lemak.png", "rice", "#15803D", "#DCFCE7"),
        ("FOOD-007", "Nasi Goreng Sardin", "Rice with sardine topping", 5.00, "Food", "images/nasi_goreng_sardin.png", "rice", "#DC2626", "#FEE2E2"),
        ("FOOD-008", "Nasi Lemak Ayam ", "Coconut rice with chicken and sides", 8.50, "Food", "images/nasi_lemak_ayam.png", "chicken", "#B45309", "#FEF3C7"),
        ("FOOD-009", "Maggi Goreng", "Stir-fried instant noodles", 5.00, "Food", "images/maggi_goreng.png", "noodle", "#EA580C", "#FFEDD5"),
        ("FOOD-010", "Kuey Tiaw Goreng", "Stir-fried flat rice noodles", 4.00, "Food", "images/kuey_tiaw_goreng.png", "noodle", "#CA8A04", "#FEF9C3"),
        ("FOOD-011", "Kuey Tiaw Goreng Ayam", "Stir-fried flat rice noodles with chicken", 6.00, "Food", "images/kuey_tiaw_goreng_ayam.png", "noodle", "#0369A1", "#E0F2FE"),

        # --- DRINKS (10 items) ---
        ("DRINK-001", "Teh Ais", "Chilled creamy milk tea over ice", 3.00, "Drinks", "images/teh_ais.png", "glass", "#B45309", "#FFEDD5"),
        ("DRINK-002", "Sirap Laici", "Iced rose syrup drink with sweet lychee", 5.00, "Drinks", "images/sirap_laici.png", "glass", "#DB2777", "#FCE7F3"),
        ("DRINK-003", "Sirap", "Classic iced rose-flavoured syrup", 2.00, "Drinks", "images/sirap.png", "glass", "#BE185D", "#FCE7F3"),
        ("DRINK-004", "Bandung", "Chilled rose milk drink", 3.00, "Drinks", "images/bandung.png", "glass", "#E11D48", "#FFE4E6"),
        ("DRINK-005", "Neslo", "Rich blend of Nescafe and Milo", 4.00, "Drinks", "images/neslo.png", "mug", "#78350F", "#FEF3C7"),
        ("DRINK-006", "Horlicks", "Creamy malted milk drink", 3.00, "Drinks", "images/horlicks.png", "mug", "#D97706", "#FFFBEB"),
        ("DRINK-007", "Sirap Limau", "Iced rose syrup with a squeeze of fresh lime", 3.00, "Drinks", "images/sirap_limau.png", "glass", "#DC2626", "#FEE2E2"),
        ("DRINK-008", "Barli", "Refreshing homemade barley drink", 3.00, "Drinks", "images/barli.png", "glass", "#A16207", "#FEF9C3"),
        ("DRINK-009", "Limau", "Zesty fresh lime drink (hot or iced)", 3.00, "Drinks", "images/limau.png", "glass", "#15803D", "#DCFCE7"),
        ("DRINK-010", "Air Kosong", "Plain drinking water", 0.50, "Drinks", "images/air_kosong.png", "glass", "#0284C7", "#E0F2FE"),
    ]

    def __init__(self, order_service):  # [R2]
        self.order_service = order_service
        self.menu = Menu("MENU-001", "UNIMAS Campus Cafe")
        self.items_meta = []

        for item_id, name, desc, price, cat, img, art, fg, bg in self.CATALOG:
            item = MenuItem(item_id, name, desc, price, cat, True)
            self.menu.add_item(item)
            self.items_meta.append({
                "item": item, "img": img, "art": art, "fg": fg, "bg": bg
            })

        self.runners = [
            Runner("Aiman", True, 4.9),
            Runner("Mei Ling", True, 4.8),
            Runner("Hakim", True, 4.7),
        ]
        self.cart = {}
        self.active_orders = []
        self.completed_orders = []
        self.selected_item = self.items_meta[0]["item"]
        self.active_category = "All"
        self.photos = []
        self.cat_buttons = {}
        self.nav_buttons = {}

        self.window = tk.Tk()
        self.window.title("Campus Cafe & Runner System — KMK2213")
        self.window.geometry("1140x760")
        self.window.minsize(980, 660)
        self.window.configure(bg=self.BG_MAIN)

        self._configure_styles()
        self._build_header_and_nav()
        self._build_pages()

        self.switch_page("menu")
        self.set_category("All")
        self.refresh_all()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", padding=4)

    def _make_btn(self, parent, text, cmd, bg, fg="white", hover_bg=None, font=("Segoe UI", 9, "bold"), padx=12, pady=5):
        btn = tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=hover_bg or bg,
            activeforeground=fg,
            font=font,
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        if hover_bg:
            btn.bind("<Enter>", lambda _e: btn.config(bg=hover_bg))
            btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
        return btn

    def _build_header_and_nav(self):
        header = tk.Frame(self.window, bg=self.PRIMARY, padx=20, pady=12)
        header.pack(fill="x")

        brand = tk.Frame(header, bg=self.PRIMARY)
        brand.pack(side="left")
        tk.Label(
            brand,
            text="CAMPUS CAFE & RUNNER",
            font=("Segoe UI", 16, "bold"),
            bg=self.PRIMARY,
            fg="white",
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="UNIMAS Smart Food Ordering, Delivery Tracking & OOP Showcase",
            font=("Segoe UI", 9),
            bg=self.PRIMARY,
            fg="#A7F3D0",
        ).pack(anchor="w")

        # Navigation Buttons in Header
        nav_bar = tk.Frame(header, bg=self.PRIMARY)
        nav_bar.pack(side="right", pady=2)

        nav_items = [
            ("menu", "1. Menu & Cart"),
            ("tracker", "2. Live Tracker & Receipts"),
            ("tour", "3. OOP Tour (R1–R10)"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                nav_bar,
                text=label,
                command=lambda k=key: self.switch_page(k),
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                bd=0,
                padx=14,
                pady=7,
                cursor="hand2",
            )
            btn.pack(side="left", padx=4)
            self.nav_buttons[key] = btn

    def _update_tracker_nav_badge(self):
        """Update the Tab 2 navigation button label with the live active order count."""
        count = len(self.active_orders)
        label = (
            f"2. Live Tracker ({count} Active)"
            if count > 0
            else "2. Live Tracker & Receipts"
        )
        self.nav_buttons["tracker"].config(text=label)

    def _build_pages(self):
        self.page_container = tk.Frame(self.window, bg=self.BG_MAIN)
        self.page_container.pack(fill="both", expand=True, padx=16, pady=12)
        self.page_container.rowconfigure(0, weight=1)
        self.page_container.columnconfigure(0, weight=1)

        self.pages = {
            "menu": tk.Frame(self.page_container, bg=self.BG_MAIN),
            "tracker": tk.Frame(self.page_container, bg=self.BG_MAIN),
            "tour": tk.Frame(self.page_container, bg=self.BG_MAIN),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        self._build_menu_page(self.pages["menu"])
        self._build_tracker_page(self.pages["tracker"])
        self._build_tour_page(self.pages["tour"])

    def switch_page(self, page_key):
        for key, btn in self.nav_buttons.items():
            if key == page_key:
                btn.config(bg="#FFFFFF", fg=self.PRIMARY)
            else:
                bg_idle = self.PURPLE if key == "tour" else self.PRIMARY_HOVER
                btn.config(bg=bg_idle, fg="white")

        self.pages[page_key].tkraise()
        if page_key == "tour" and not self.tour_box.get("1.0", "end-1c").strip():
            self.run_oop_tour()

    # ------------------------------------------------------------------
    # PAGE 1: MENU BROWSER + INTERACTIVE CART & CHECKOUT
    # ------------------------------------------------------------------
    def _build_menu_page(self, parent):
        parent.columnconfigure(0, weight=3)
        parent.columnconfigure(1, weight=2)
        parent.rowconfigure(0, weight=1)

        # Left Panel: Filter + Search + Scrollable Food Grid
        left = tk.Frame(parent, bg=self.BG_MAIN)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        top_controls = tk.Frame(left, bg=self.BG_CARD, bd=1, relief="solid", padx=12, pady=8)
        top_controls.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        for cat in ("All", "Food", "Drinks"):
            b = tk.Button(
                top_controls,
                text=cat,
                command=lambda c=cat: self.set_category(c),
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                padx=12,
                pady=4,
                cursor="hand2",
            )
            b.pack(side="left", padx=3)
            self.cat_buttons[cat] = b

        # Live Search Bar
        tk.Label(top_controls, text="Search:", font=("Segoe UI", 9), bg=self.BG_CARD, fg=self.TEXT_MUTED).pack(side="left", padx=(16, 4))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.render_cards())
        search_entry = tk.Entry(top_controls, textvariable=self.search_var, font=("Segoe UI", 9), width=20, bd=1, relief="solid")
        search_entry.pack(side="left", ipady=2)

        # Scrollable Canvas
        canvas_wrap = tk.Frame(left, bg=self.BG_MAIN)
        canvas_wrap.grid(row=1, column=0, sticky="nsew")
        canvas_wrap.rowconfigure(0, weight=1)
        canvas_wrap.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(canvas_wrap, bg=self.BG_MAIN, highlightthickness=0)
        sb = ttk.Scrollbar(canvas_wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")

        self.grid_frame = tk.Frame(self.canvas, bg=self.BG_MAIN)
        self.win_id = self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win_id, width=e.width))
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Right Panel: Cart + Delivery + Payment + Checkout
        right = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid", padx=16, pady=14)
        right.grid(row=0, column=1, sticky="nsew")

        cart_hdr = tk.Frame(right, bg=self.BG_CARD)
        cart_hdr.pack(fill="x")
        tk.Label(cart_hdr, text="YOUR ORDER CART", font=("Segoe UI", 11, "bold"), bg=self.BG_CARD, fg=self.TEXT_DARK).pack(side="left")
        self.cart_count_lbl = tk.Label(cart_hdr, text="0 items", font=("Segoe UI", 9, "bold"), bg="#DCFCE7", fg=self.PRIMARY, padx=8, pady=2)
        self.cart_count_lbl.pack(side="right")

        self.cart_lb = tk.Listbox(
            right,
            height=6,
            font=("Consolas", 9),
            bg="#F8FAFC",
            fg=self.TEXT_DARK,
            selectbackground="#DBEAFE",
            selectforeground=self.TEXT_DARK,
            bd=1,
            relief="solid",
        )
        self.cart_lb.pack(fill="x", pady=(8, 6))

        # Interactive Cart Controls (-1, +1, Remove, Clear)
        c_btns = tk.Frame(right, bg=self.BG_CARD)
        c_btns.pack(fill="x", pady=(0, 10))
        self._make_btn(c_btns, "−1", lambda: self.adjust_selected_cart(-1), "#E2E8F0", self.TEXT_DARK, "#CBD5E1", padx=10, pady=3).pack(side="left", padx=(0, 4))
        self._make_btn(c_btns, "+1", lambda: self.adjust_selected_cart(1), "#E2E8F0", self.TEXT_DARK, "#CBD5E1", padx=10, pady=3).pack(side="left", padx=(0, 4))
        self._make_btn(c_btns, "Remove", self.remove_cart_item, "#FEE2E2", "#B91C1C", "#FECACA", padx=10, pady=3).pack(side="left")
        self._make_btn(c_btns, "Clear All", self.clear_cart, "#F1F5F9", self.TEXT_MUTED, "#E2E8F0", padx=10, pady=3).pack(side="right")

        ttk.Separator(right, orient="horizontal").pack(fill="x", pady=6)

        # Delivery & Runner Form
        form = tk.Frame(right, bg=self.BG_CARD)
        form.pack(fill="x", pady=4)
        form.columnconfigure(1, weight=1)

        self.deliv_var = tk.StringVar(value="Campus Delivery (+RM 2.00)")
        self.deliv_var.trace_add("write", lambda *_: self.update_totals())
        self.runner_var = tk.StringVar()
        self.zone_var = tk.StringVar()
        self.pay_var = tk.StringVar(value="Wallet (QR)")

        deliv_cb = ttk.Combobox(form, textvariable=self.deliv_var, values=["Campus Delivery (+RM 2.00)", "Self Pickup (RM 0.00)"], state="readonly")
        self.runner_cb = ttk.Combobox(form, textvariable=self.runner_var, state="readonly")
        zone_entry = tk.Entry(form, textvariable=self.zone_var, font=("Segoe UI", 9), bd=1, relief="solid")
        pay_cb = ttk.Combobox(form, textvariable=self.pay_var, values=["Wallet (QR)", "Cash", "Card"], state="readonly")

        self._form_row(form, 0, "Delivery Mode:", deliv_cb)
        self._form_row(form, 1, "Assign Runner:", self.runner_cb)
        self._form_row(form, 2, "Location:", zone_entry)
        self._form_row(form, 3, "Payment Method:", pay_cb)

        ttk.Separator(right, orient="horizontal").pack(fill="x", pady=8)

        # Totals Breakdown Box
        summary_box = tk.Frame(right, bg="#F8FAFC", bd=1, relief="solid", padx=12, pady=10)
        summary_box.pack(fill="x", pady=(0, 10))

        self.sub_lbl = tk.Label(summary_box, text="Subtotal: RM 0.00", font=("Segoe UI", 9), bg="#F8FAFC", fg=self.TEXT_MUTED)
        self.sub_lbl.pack(anchor="w")
        self.fee_lbl = tk.Label(summary_box, text="Delivery Fee: RM 2.00", font=("Segoe UI", 9), bg="#F8FAFC", fg=self.TEXT_MUTED)
        self.fee_lbl.pack(anchor="w")
        self.total_lbl = tk.Label(summary_box, text="Grand Total: RM 2.00", font=("Segoe UI", 13, "bold"), bg="#F8FAFC", fg=self.PRIMARY)
        self.total_lbl.pack(anchor="w", pady=(4, 0))

        self._make_btn(
            right,
            "CHECKOUT & PAY NOW",
            self.checkout,
            self.PRIMARY,
            "white",
            self.PRIMARY_HOVER,
            font=("Segoe UI", 10, "bold"),
            pady=9,
        ).pack(fill="x")

    def _form_row(self, parent, r, text, widget):
        tk.Label(parent, text=text, font=("Segoe UI", 9, "bold"), bg=self.BG_CARD, fg=self.TEXT_DARK).grid(row=r, column=0, sticky="w", pady=5)
        widget.grid(row=r, column=1, sticky="ew", padx=(10, 0), pady=5, ipady=2 if isinstance(widget, tk.Entry) else 0)

    def _on_mousewheel(self, event):
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _draw_dish_illustration(self, parent, meta):
        """Loads PNG if available, otherwise draws a rich vector food/drink illustration."""
        if os.path.exists(meta["img"]):
            try:
                p = tk.PhotoImage(file=meta["img"])
                self.photos.append(p)
                return tk.Label(parent, image=p, bg=self.BG_CARD)
            except tk.TclError:
                pass

        c = tk.Canvas(parent, width=130, height=74, bg=meta["bg"], highlightthickness=1, highlightbackground=meta["fg"])
        art = meta["art"]
        fg = meta["fg"]

        if art in ("rice", "noodle", "soup", "curry"):
            c.create_arc(28, 22, 102, 70, start=180, extent=180, fill="white", outline=fg, width=2)
            c.create_oval(28, 36, 102, 52, fill="#FEFCE8", outline=fg, width=2)
            c.create_oval(45, 39, 63, 48, fill=fg, outline="")
            c.create_oval(68, 40, 84, 48, fill="#16A34A", outline="")
            for x in (50, 65, 80):
                c.create_line(x, 14, x + 3, 26, fill=fg, width=2, smooth=True)
        elif art == "chicken":
            c.create_oval(22, 44, 108, 66, fill="white", outline=fg, width=2)
            c.create_oval(38, 24, 82, 52, fill=fg, outline="#7C2D12", width=2)
            c.create_rectangle(78, 34, 96, 42, fill="#FDE68A", outline="#7C2D12")
        elif art == "mug":
            c.create_rectangle(42, 24, 84, 62, fill="white", outline=fg, width=2)
            c.create_arc(76, 30, 96, 54, start=-90, extent=180, style="arc", outline=fg, width=3)
            c.create_rectangle(44, 30, 82, 42, fill=fg, outline="")
            for x in (54, 68):
                c.create_line(x, 10, x + 2, 20, fill=fg, width=2)
        else:
            c.create_polygon(46, 20, 84, 20, 78, 64, 52, 64, fill="white", outline=fg, width=2)
            c.create_polygon(48, 32, 82, 32, 77, 62, 53, 62, fill=fg, outline="")
            c.create_line(72, 10, 64, 38, fill="#0F172A", width=2)

        return c

    def set_category(self, cat):
        self.active_category = cat
        for k, b in self.cat_buttons.items():
            b.config(
                bg=self.PRIMARY if k == cat else "#E2E8F0",
                fg="white" if k == cat else self.TEXT_DARK,
            )
        self.render_cards()

    def render_cards(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()

        query = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        filtered = [
            m for m in self.items_meta
            if (self.active_category == "All" or m["item"].category == self.active_category)
            and (not query or query in m["item"].item_name.lower() or query in m["item"].description.lower())
        ]

        cols = 3
        for c in range(cols):
            self.grid_frame.columnconfigure(c, weight=1, uniform="menu_card")

        for i, m in enumerate(filtered):
            item = m["item"]
            card = tk.Frame(self.grid_frame, bg=self.BG_CARD, bd=1, relief="solid", padx=10, pady=10)
            card.grid(row=i // cols, column=i % cols, padx=6, pady=6, sticky="nsew")

            badge_bg = "#DBEAFE" if item.category == "Drinks" else "#FEF3C7"
            badge_fg = "#1D4ED8" if item.category == "Drinks" else "#B45309"
            tk.Label(card, text=item.category.upper(), font=("Segoe UI", 7, "bold"), bg=badge_bg, fg=badge_fg, padx=6, pady=1).pack(anchor="e")

            self._draw_dish_illustration(card, m).pack(pady=(2, 6))

            tk.Label(card, text=item.item_name, font=("Segoe UI", 10, "bold"), bg=self.BG_CARD, fg=self.TEXT_DARK).pack()
            tk.Label(card, text=item.description, font=("Segoe UI", 8), bg=self.BG_CARD, fg=self.TEXT_MUTED, wraplength=175, justify="center").pack(pady=2)
            tk.Label(card, text=f"RM {item.price:.2f}", font=("Segoe UI", 10, "bold"), bg=self.BG_CARD, fg=self.PRIMARY).pack(pady=(2, 6))

            self._make_btn(
                card,
                "+ Add to Cart",
                lambda it=item: self._add_qty(it, 1),
                self.ACCENT,
                "white",
                "#0369A1",
                font=("Segoe UI", 8, "bold"),
                pady=4,
            ).pack(fill="x")

        self.canvas.yview_moveto(0.0)

    # ------------------------------------------------------------------
    # CART & CHECKOUT LOGIC
    # ------------------------------------------------------------------
    def _add_qty(self, item, qty):
        self.cart.setdefault(item.item_id, {"item": item, "qty": 0})["qty"] += qty
        if self.cart[item.item_id]["qty"] <= 0:
            del self.cart[item.item_id]
        self.refresh_cart()

    def adjust_selected_cart(self, delta):
        sel = self.cart_lb.curselection()
        if not sel:
            messagebox.showinfo("Select Item", "Click an item in the cart list first.")
            return
        item_id = list(self.cart.keys())[sel[0]]
        self._add_qty(self.cart[item_id]["item"], delta)
        if item_id in self.cart:
            self.cart_lb.selection_set(sel[0])

    def remove_cart_item(self):
        sel = self.cart_lb.curselection()
        if sel:
            del self.cart[list(self.cart.keys())[sel[0]]]
            self.refresh_cart()

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def _fee(self):
        return 2.00 if "2.00" in self.deliv_var.get() else 0.00

    def refresh_cart(self):
        self.cart_lb.delete(0, tk.END)
        total_items = 0
        for e in self.cart.values():
            total_items += e["qty"]
            line = e["item"].price * e["qty"]
            self.cart_lb.insert(tk.END, f"{e['item'].item_name:<16} x{e['qty']:<2}  RM {line:>6.2f}")
        self.cart_count_lbl.config(text=f"{total_items} item{'s' if total_items != 1 else ''}")
        self.update_totals()

    def update_totals(self):
        sub = sum(e["item"].price * e["qty"] for e in self.cart.values())
        fee = self._fee()
        self.sub_lbl.config(text=f"Subtotal: RM {sub:.2f}")
        self.fee_lbl.config(text=f"Delivery Fee: RM {fee:.2f}")
        self.total_lbl.config(text=f"Grand Total: RM {sub + fee:.2f}")

    def _chosen_runner(self):
        cur = self.runner_var.get()
        return next((r for r in self.runners if cur.startswith(r.runner_name + " ")), None)

    def refresh_runners(self):
        labels = [
            f"{r.runner_name} (★ {r.get_rating():.1f}) — {'Available' if r.is_available else 'Busy'}"
            for r in self.runners
        ]
        self.runner_cb["values"] = labels
        avail = [lbl for lbl in labels if "Available" in lbl]
        if avail and (not self.runner_var.get() or "Busy" in self.runner_var.get()):
            self.runner_var.set(avail[0])
        elif labels and not self.runner_var.get():
            self.runner_var.set(labels[0])

        self.refresh_runner_status_bar()

    def refresh_runner_status_bar(self):
        """Render live color-coded Runner Availability badges on Tab 2."""
        if not hasattr(self, "runner_bar_frame"):
            return
        for child in self.runner_bar_frame.winfo_children():
            child.destroy()

        tk.Label(
            self.runner_bar_frame,
            text="LIVE RUNNER AVAILABILITY:",
            font=("Segoe UI", 9, "bold"),
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
        ).pack(side="left", padx=(0, 10))

        free_count = sum(1 for r in self.runners if r.is_available)
        for r in self.runners:
            if r.is_available:
                pill_bg = "#DCFCE7"
                pill_fg = "#166534"
                status_text = "Available"
            else:
                pill_bg = "#FEF3C7"
                pill_fg = "#B45309"
                status_text = "Busy (On Delivery)"

            badge = tk.Label(
                self.runner_bar_frame,
                text=f"● {r.runner_name} (★ {r.get_rating():.1f}): {status_text}",
                font=("Segoe UI", 8, "bold"),
                bg=pill_bg,
                fg=pill_fg,
                padx=10,
                pady=4,
            )
            badge.pack(side="left", padx=4)

        tk.Label(
            self.runner_bar_frame,
            text=f"{free_count}/{len(self.runners)} Free",
            font=("Segoe UI", 8, "bold"),
            bg="#E2E8F0",
            fg=self.TEXT_DARK,
            padx=8,
            pady=4,
        ).pack(side="right")

    def refresh_all(self):
        self.refresh_cart()
        self.refresh_runners()
        self._update_tracker_nav_badge()
        self.act_lb.delete(0, tk.END)
        for rec in self.active_orders:
            self.act_lb.insert(
                tk.END,
                f"{rec['id']}  |  Runner: {rec['deliv'].runner.runner_name:<10}  |  Loc: {rec['zone']:<14}  |  {rec['deliv'].track_delivery()}",
            )
        self.comp_lb.delete(0, tk.END)
        for rec in self.completed_orders:
            self.comp_lb.insert(
                tk.END,
                f"{rec['id']}  |  Runner: {rec['deliv'].runner.runner_name:<10}  |  Paid: RM {rec['total']:>6.2f}",
            )

    def show_qr(self, order_id, total, done_cb):
        win = tk.Toplevel(self.window)
        win.title("DuitNow / E-Wallet QR Payment")
        win.geometry("310x390")
        win.configure(bg="white")
        win.grab_set()

        tk.Label(win, text="SCAN TO PAY", font=("Segoe UI", 13, "bold"), bg="white", fg="#BE185D").pack(pady=(14, 2))
        tk.Label(win, text=f"{order_id}  •  RM {total:.2f}", font=("Segoe UI", 10, "bold"), bg="white", fg=self.TEXT_DARK).pack(pady=(0, 10))

        c = tk.Canvas(win, width=190, height=190, bg="white", highlightthickness=2, highlightbackground=self.BORDER)
        c.pack()
        digest = hashlib.sha256(f"{order_id}:{total:.2f}".encode()).digest()
        for r in range(18):
            for col in range(18):
                if (digest[(r * 18 + col) % len(digest)] >> (col % 8)) & 1:
                    c.create_rectangle(14 + col * 9, 14 + r * 9, 23 + col * 9, 23 + r * 9, fill="black")

        tk.Label(win, text="Touch 'n Go • MAE • GrabPay", font=("Segoe UI", 8), bg="white", fg=self.TEXT_MUTED).pack(pady=8)
        self._make_btn(win, "CONFIRM PAYMENT", lambda: (win.destroy(), done_cb()), self.PRIMARY, "white", self.PRIMARY_HOVER, pady=6).pack(pady=4)

    def checkout(self):
        try:
            if not self.cart:
                raise InvalidOrderError("Your cart is empty. Add at least one item first.")
            zone = self.zone_var.get().strip()
            if not zone:
                raise InvalidOrderError("Please type a delivery or pickup location.")
            runner = self._chosen_runner()
            if not runner or not runner.is_available:
                raise RunnerUnavailableError("Selected runner is busy. Pick an Available runner or complete an active order.")

            cust = User("U001", "Student", "student@campus.edu", "0123456789", zone)
            order = FoodOrder(cust, "Campus Cafe", zone)
            items_summary = []
            for e in self.cart.values():
                order.add_item(e["item"], e["qty"])
                items_summary.append(f"  • {e['item'].item_name} x{e['qty']} (RM {e['item'].price * e['qty']:.2f})")

            total = order.calculate_total(self._fee())
            deliv = Delivery(order, runner)
            oid = Order.next_order_id()

            def finish():
                pm = self.pay_var.get().lower()
                pay_obj = CardPayment(total) if "card" in pm else WalletPayment(total) if "wallet" in pm else CashPayment(total)
                order.confirm_order()
                deliv.assign_runner(runner)
                msg = pay_obj.process_payment(total)
                if pay_obj.get_payment_status() != "Successful":
                    raise PaymentError(msg)

                receipt = (
                    f"ORDER ID : {oid}\n"
                    f"RUNNER   : {runner.runner_name} (★ {runner.get_rating():.1f})\n"
                    f"LOCATION : {zone}\n"
                    f"ITEMS    :\n" + "\n".join(items_summary) + "\n"
                    f"TOTAL    : RM {total:.2f}\n"
                    f"PAYMENT  : {msg.splitlines()[0]}"
                )
                self.active_orders.append({"id": oid, "deliv": deliv, "zone": zone, "total": total, "receipt": receipt})
                self.clear_cart()
                self.refresh_all()
                messagebox.showinfo("Order Placed!", f"{receipt}\n\nTrack delivery in Tab 2: Live Tracker & Receipts.")

            if "wallet" in self.pay_var.get().lower():
                self.show_qr(oid, total, finish)
            else:
                finish()
        except CampusRunnerError as e:
            messagebox.showerror("Order Error", str(e))

    # ------------------------------------------------------------------
    # PAGE 2: LIVE DELIVERY TRACKER & RECEIPT VIEWER
    # ------------------------------------------------------------------
    def _build_tracker_page(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(0, weight=0)
        parent.rowconfigure(1, weight=1)

        # Top Strip: Live Runner Availability Status Bar
        self.runner_bar_frame = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid", padx=14, pady=9)
        self.runner_bar_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        # Bottom Left: Active Deliveries
        left = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid", padx=16, pady=14)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(left, text="ACTIVE DELIVERIES (LIVE ORDER PROGRESS)", font=("Segoe UI", 11, "bold"), bg=self.BG_CARD, fg=self.TEXT_DARK).pack(anchor="w")
        tk.Label(left, text="Select an active order below to update pickup or mark delivered.", font=("Segoe UI", 8), bg=self.BG_CARD, fg=self.TEXT_MUTED).pack(anchor="w", pady=(0, 8))

        self.act_lb = tk.Listbox(left, height=12, font=("Consolas", 9), bg="#F8FAFC", bd=1, relief="solid")
        self.act_lb.pack(fill="both", expand=True, pady=(0, 10))

        btns = tk.Frame(left, bg=self.BG_CARD)
        btns.pack(fill="x")
        self._make_btn(btns, "1. Mark Food Picked Up", self.pickup_delivery, "#D97706", "white", "#B45309", pady=7).pack(side="left", expand=True, fill="x", padx=(0, 4))
        self._make_btn(btns, "2. Complete Delivery (Free Runner)", self.complete_delivery, self.PRIMARY, "white", self.PRIMARY_HOVER, pady=7).pack(side="left", expand=True, fill="x", padx=(4, 0))

        # Bottom Right: Completed Log + Live Receipt Preview
        right = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid", padx=16, pady=14)
        right.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(right, text="COMPLETED ORDERS & OFFICIAL RECEIPT", font=("Segoe UI", 11, "bold"), bg=self.BG_CARD, fg=self.TEXT_DARK).pack(anchor="w")
        tk.Label(right, text="Click any completed order to inspect its official receipt.", font=("Segoe UI", 8), bg=self.BG_CARD, fg=self.TEXT_MUTED).pack(anchor="w", pady=(0, 8))

        self.comp_lb = tk.Listbox(right, height=6, font=("Consolas", 9), bg="#ECFDF5", bd=1, relief="solid")
        self.comp_lb.pack(fill="x", pady=(0, 8))
        self.comp_lb.bind("<<ListboxSelect>>", lambda _e: self.preview_receipt())

        self.receipt_preview = tk.Text(right, height=10, font=("Consolas", 9), bg="#F8FAFC", fg=self.TEXT_DARK, bd=1, relief="solid", padx=10, pady=8)
        self.receipt_preview.pack(fill="both", expand=True)
        self.receipt_preview.insert(tk.END, "Completed order receipts will appear here...")
        self.receipt_preview.config(state="disabled")

    def _sel_active(self):
        s = self.act_lb.curselection()
        return self.active_orders[s[0]] if s else (self.active_orders[0] if len(self.active_orders) == 1 else None)

    def pickup_delivery(self):
        rec = self._sel_active()
        if not rec:
            messagebox.showinfo("Select Order", "Select an active delivery first.")
            return
        try:
            rec["deliv"].pickup_food()
            self.refresh_all()
        except ValueError as e:
            messagebox.showerror("Status Error", str(e))

    def complete_delivery(self):
        rec = self._sel_active()
        if not rec:
            messagebox.showinfo("Select Order", "Select an active delivery first.")
            return
        if rec["deliv"].delivery_status == "Runner assigned":
            rec["deliv"].pickup_food()
        rec["deliv"].complete_delivery()
        rec["receipt"] += f"\nSTATUS   : {rec['deliv'].track_delivery()} (Runner Free)"
        self.active_orders.remove(rec)
        self.completed_orders.append(rec)
        self.refresh_all()
        self.comp_lb.selection_clear(0, tk.END)
        self.comp_lb.selection_set(tk.END)
        self.preview_receipt()
        messagebox.showinfo("Delivered!", f"{rec['id']} completed! {rec['deliv'].runner.runner_name} is now Available.")

    def preview_receipt(self):
        s = self.comp_lb.curselection()
        if not s:
            return
        rec = self.completed_orders[s[0]]
        self.receipt_preview.config(state="normal")
        self.receipt_preview.delete("1.0", tk.END)
        self.receipt_preview.insert(tk.END, "=== CAMPUS CAFE OFFICIAL RECEIPT ===\n\n" + rec["receipt"])
        self.receipt_preview.config(state="disabled")

    # ------------------------------------------------------------------
    # PAGE 3: INTERACTIVE OOP TOUR (R1–R10 + GROUP DNA)
    # ------------------------------------------------------------------
    def _build_tour_page(self, parent):
        card = tk.Frame(parent, bg=self.BG_CARD, bd=1, relief="solid", padx=16, pady=14)
        card.pack(fill="both", expand=True)

        hdr = tk.Frame(card, bg=self.BG_CARD)
        hdr.pack(fill="x", pady=(0, 8))
        tk.Label(hdr, text="INTERACTIVE OOP TOUR (R1–R10 & GROUP DNA)", font=("Segoe UI", 12, "bold"), bg=self.BG_CARD, fg=self.PURPLE).pack(side="left")
        self._make_btn(hdr, "Run Complete Tour (R1–R10 + DNA)", self.run_oop_tour, self.PURPLE, "white", "#5B21B6", pady=5).pack(side="right")

        pill_bar = tk.Frame(card, bg=self.BG_CARD)
        pill_bar.pack(fill="x", pady=(0, 8))
        for tag in ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "DNA-A", "DNA-B"]:
            self._make_btn(
                pill_bar,
                tag,
                lambda t=tag: self.run_oop_tour(only_tag=t),
                "#EDE9FE",
                self.PURPLE,
                "#DDD6FE",
                font=("Segoe UI", 8, "bold"),
                padx=8,
                pady=3,
            ).pack(side="left", padx=2)

        self.tour_box = tk.Text(card, font=("Consolas", 10), bg="#0F172A", fg="#E2E8F0", wrap="word", padx=14, pady=12)
        self.tour_box.pack(fill="both", expand=True)

    def run_oop_tour(self, only_tag=None):
        u = VIPCustomer("U900", "Mitra", "mitra@unimas.my", "0123456789", "Library", 10)
        it = MenuItem("M900", "Nasi + Ayam Kari + Sayur", "Demo item", 8.00, "Food", True)
        Menu("MN900", "Cafe Demo", [it])
        fo = FoodOrder(u, "Campus Cafe", "Library")
        fo.add_item(it, 2)
        r = Runner("DemoRunner", True, 4.9)
        d = Delivery(fo, r)

        sections = {}

        sections["R1"] = (
            "[R1] Collaborating Classes (8+ classes working together):\n"
            f"     User -> Customer -> VIPCustomer, Menu -> MenuItem, FoodOrder -> OrderItem, Delivery -> Runner, Payment\n"
            f"     Live calculation across linked objects -> Subtotal: RM {fo.calculate_subtotal():.2f}"
        )
        sections["R2"] = (
            "[R2] __init__ in Every Class & Class Attributes:\n"
            f"     User.total_users = {User.total_users} | Menu.menu_count = {Menu.menu_count} | "
            f"MenuItem.currency = '{MenuItem.currency}' | Runner._runner_count = {Runner._runner_count}"
        )

        r3_msgs = []
        try:
            r.rating = 9.9
        except ValueError as e:
            r3_msgs.append(f"Runner.rating = 9.9 rejected -> {e}")
        try:
            cp = CashPayment(10.0)
            cp.amount = -25.0
        except ValueError as e:
            r3_msgs.append(f"Payment.amount = -25.0 rejected -> {e}")
        try:
            r.is_available = "busy"
        except ValueError as e:
            r3_msgs.append(f"Runner.is_available = 'busy' rejected -> {e}")
        sections["R3"] = "[R3] Private Attributes with @property Setters Rejecting Bad Values:\n     " + "\n     ".join(r3_msgs)

        try:
            Payment(10.0)
        except TypeError as e:
            abs_err = str(e)
        sections["R4"] = (
            "[R4] Abstract Base Class (ABC) with 2 @abstractmethod:\n"
            f"     Payment.__abstractmethods__ = {sorted(Payment.__abstractmethods__)}\n"
            f"     Instantiating Payment(10.0) directly -> {abs_err}"
        )

        u.add_loyalty_points(15)
        sections["R5"] = (
            "[R5] 3-Level Inheritance (Parent -> Child -> Grandchild) & super():\n"
            f"     MRO: {[c.__name__ for c in VIPCustomer.__mro__[:4]]}\n"
            f"     VIPCustomer.add_loyalty_points(15) calls super() with 2x multiplier -> {u.loyalty_points} pts"
        )

        poly_lines = [
            f"{type(p).__name__}.process_payment(12.00) -> {p.process_payment(12.00).splitlines()[0]}"
            for p in (CashPayment(12.00), CardPayment(12.00), WalletPayment(12.00))
        ]
        sections["R6"] = "[R6] Polymorphism (Loop calling same method without isinstance):\n     " + "\n     ".join(poly_lines)

        sections["R7"] = (
            "[R7] @classmethod & @staticmethod Both Used:\n"
            f"     Order.next_order_id() [@classmethod] -> {Order.next_order_id()}\n"
            f"     Runner.is_valid_campus_zone('Library') [@staticmethod] -> {Runner.is_valid_campus_zone('Library')} | ('') -> {Runner.is_valid_campus_zone('')}"
        )

        exc_lines = []
        for cls in (InvalidOrderError, RunnerUnavailableError, PaymentError):
            try:
                raise cls(f"Sample {cls.__name__} handled safely")
            except CampusRunnerError as err:
                exc_lines.append(f"Caught {type(err).__name__}: {err}")
        sections["R8"] = "[R8] Custom Exceptions (CampusRunnerError Base + 3 Children):\n     " + "\n     ".join(exc_lines)

        sections["R9"] = (
            "[R9] GUI Kept Separate from Domain Classes:\n"
            "     gui.py & main.py contain only Tkinter UI; domain logic lives in user.py, models.py, orders.py, payments.py, exceptions.py."
        )
        sections["R10"] = (
            "[R10] Multi-File Project with main.py & Class Docstrings:\n"
            "     Organized across 7 .py files (main.py, gui.py, user.py, models.py, orders.py, payments.py, exceptions.py) with docstrings on every class."
        )

        fo.confirm_order()
        d.assign_runner(r)
        busy_state = r.is_available
        d.pickup_food()
        d.complete_delivery()
        sections["DNA-A"] = (
            "[DNA-A] Group DNA Rule A (Single-Order Runner Lock & Release):\n"
            f"     Assigned {r.runner_name} -> is_available={busy_state}; after complete_delivery() -> status='{d.track_delivery()}', is_available={r.is_available}"
        )
        sections["DNA-B"] = (
            "[DNA-B] Group DNA Rule B (Order & Campus Zone Integrity):\n"
            f"     Delivery location verified before checkout; final order status='{fo.status}'"
        )

        keys = [only_tag] if only_tag else ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "DNA-A", "DNA-B"]
        output = "\n\n".join(sections[k] for k in keys)

        print("\n" + "=" * 60 + "\n" + output + "\n" + "=" * 60)
        self.tour_box.config(state="normal")
        self.tour_box.delete("1.0", tk.END)
        self.tour_box.insert(tk.END, output)
        self.tour_box.config(state="disabled")

    def run(self):
        self.window.mainloop()
