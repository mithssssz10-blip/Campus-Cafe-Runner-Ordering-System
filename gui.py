# gui.py
# [R9] Tkinter GUI kept separate from domain classes

import hashlib
import os
import tkinter as tk
from tkinter import messagebox
from exceptions import CampusRunnerError, InvalidOrderError, PaymentError, RunnerUnavailableError
from models import Delivery, FoodOrder
from orders import Order, Runner
from payments import CardPayment, CashPayment, Payment, WalletPayment
from user import Customer, Menu, MenuItem, User, VIPCustomer


class CafeGUI:  # [R10]
    """Tkinter GUI for browsing menu items, managing cart/runners, and running OOP Tour."""

    CATALOG = [
        ("FOOD-001", "Nasi Goreng", "Wok-fried rice with egg & greens", 6.50, "Food", "images/nasi_goreng.png", "#FEF3C7", "#B45309"),
        ("FOOD-002", "Mie Goreng", "Stir-fried yellow noodles & greens", 6.50, "Food", "images/mie_goreng.png", "#FFEDD5", "#C2410C"),
        ("FOOD-003", "Tomyam", "Hot & sour Thai herbal soup", 8.50, "Food", "images/tomyam.png", "#FEE2E2", "#DC2626"),
        ("FOOD-004", "Maggi Goreng", "Spiced stir-fried instant noodles", 6.00, "Food", "images/maggi_goreng.png", "#FFF3CD", "#D97706"),
        ("FOOD-005", "Maggi Sup", "Warm savoury instant noodle soup", 5.50, "Food", "images/maggi_sup.png", "#FEF9C3", "#CA8A04"),
        ("FOOD-006", "Curry Chicken", "Rich spiced chicken curry", 8.00, "Food", "images/curry_chicken.png", "#FDE68A", "#92400E"),
        ("FOOD-007", "Ayam Goreng", "Crispy golden spiced fried chicken", 5.50, "Food", "images/ayam_goreng.png", "#FFEDD5", "#EA580C"),
        ("DRINK-001", "Coffee", "Freshly brewed hot campus coffee", 3.00, "Drinks", "images/coffee.png", "#EDE9FE", "#5B21B6"),
        ("DRINK-002", "Lemon Tea", "Refreshing tea with zesty lemon", 3.00, "Drinks", "images/lemon_tea.png", "#FEF9C3", "#CA8A04"),
        ("DRINK-003", "Sirap", "Sweet rose-flavoured syrup drink", 2.00, "Drinks", "images/sirap.png", "#FCE7F3", "#BE185D"),
        ("DRINK-004", "Teh O", "Classic black tea (hot or iced)", 2.20, "Drinks", "images/teh_o.png", "#FFEDD5", "#B45309"),
        ("DRINK-005", "Nescafe", "Creamy aromatic Nescafe drink", 3.50, "Drinks", "images/nescafe.png", "#E0F2FE", "#0369A1"),
    ]

    def __init__(self, order_service):  # [R2]
        self.order_service = order_service
        self.menu = Menu("MENU-001", "Campus Cafe")
        self.items_meta = []

        for item_id, name, desc, price, cat, img, bg, fg in self.CATALOG:
            item = MenuItem(item_id, name, desc, price, cat, True)
            self.menu.add_item(item)
            self.items_meta.append({"item": item, "img": img, "bg": bg, "fg": fg})

        self.runners = [
            Runner("Aiman", True, 4.9),
            Runner("Mei Ling", True, 4.8),
            Runner("Hakim", True, 4.7),
        ]
        self.cart = {}
        self.active = []
        self.completed = []
        self.selected_item = self.items_meta[0]["item"]
        self.photos = []
        self.cat_btns = {}

        self.window = tk.Tk()
        self.window.title("Campus Cafe Ordering System")
        self.window.geometry("1040x740")
        self.window.configure(bg="#F8FAFC")
        self._build_ui()
        self.set_category("All")
        self.refresh_all()

    def _build_ui(self):
        top = tk.Frame(self.window, bg="#15803D", padx=14, pady=10)
        top.pack(fill="x")
        tk.Label(top, text="CAMPUS CAFE & RUNNER SYSTEM", font=("Arial", 15, "bold"), bg="#15803D", fg="white").pack(side="left")
        tk.Button(top, text="OOP TOUR", command=self.run_oop_tour, bg="#7C3AED", fg="white", font=("Arial", 9, "bold"), padx=10, pady=4).pack(side="right")

        body = tk.Frame(self.window, bg="#F8FAFC", padx=12, pady=10)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        # Left: Category filter + Scrollable menu + Add-to-cart bar
        left = tk.Frame(body, bg="#F8FAFC")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        tabs = tk.Frame(left, bg="#F8FAFC")
        tabs.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        for cat in ("All", "Food", "Drinks"):
            b = tk.Button(tabs, text=cat, command=lambda c=cat: self.set_category(c), font=("Arial", 9, "bold"), relief="flat", padx=10, pady=2)
            b.pack(side="left", padx=2)
            self.cat_btns[cat] = b

        scroll_wrap = tk.Frame(left, bg="#F8FAFC")
        scroll_wrap.grid(row=1, column=0, sticky="nsew")
        scroll_wrap.rowconfigure(0, weight=1)
        scroll_wrap.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(scroll_wrap, bg="#F8FAFC", highlightthickness=0)
        sb = tk.Scrollbar(scroll_wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")

        self.grid_frame = tk.Frame(self.canvas, bg="#F8FAFC")
        self.win_id = self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.grid_frame.bind("<Configure>", lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win_id, width=e.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        add_box = tk.Frame(left, bg="white", bd=1, relief="solid", padx=10, pady=8)
        add_box.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.sel_lbl = tk.Label(add_box, text="", font=("Arial", 10, "bold"), bg="white", fg="#15803D")
        self.sel_lbl.pack(anchor="w")

        row_q = tk.Frame(add_box, bg="white")
        row_q.pack(fill="x", pady=(4, 0))
        tk.Label(row_q, text="Qty:", bg="white").pack(side="left")
        self.qty_var = tk.StringVar(value="1")
        tk.Entry(row_q, textvariable=self.qty_var, width=6).pack(side="left", padx=6)
        tk.Button(row_q, text="ADD TO CART", command=self.add_to_cart, bg="#0284C7", fg="white", font=("Arial", 8, "bold"), padx=10, pady=3).pack(side="left")

        # Right: Cart, Checkout, Active Deliveries, Completed Receipts
        right = tk.Frame(body, bg="white", bd=1, relief="solid", padx=12, pady=10)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(right, text="CART", font=("Arial", 10, "bold"), bg="white").pack(anchor="w")
        self.cart_lb = tk.Listbox(right, height=4, font=("Consolas", 8))
        self.cart_lb.pack(fill="x", pady=3)

        c_btns = tk.Frame(right, bg="white")
        c_btns.pack(fill="x", pady=(0, 6))
        tk.Button(c_btns, text="Remove", command=self.remove_cart_item, bg="#FEE2E2", fg="#B91C1C", relief="flat", padx=8).pack(side="left")
        tk.Button(c_btns, text="Clear", command=self.clear_cart, bg="#E2E8F0", relief="flat", padx=8).pack(side="right")

        opts = tk.Frame(right, bg="white")
        opts.pack(fill="x")
        opts.columnconfigure(1, weight=1)

        self.deliv_var = tk.StringVar(value="Delivery (+RM2)")
        self.deliv_var.trace_add("write", lambda *_: self.update_totals())
        self.runner_var = tk.StringVar()
        self.loc_entry = tk.Entry(opts, width=22)
        self.loc_entry.insert(0, "Z1")
        self.pay_var = tk.StringVar(value="Wallet")

        self._add_form_row(opts, 0, "Delivery:", tk.OptionMenu(opts, self.deliv_var, "Delivery (+RM2)", "Pickup (RM0)"))
        self.runner_menu = tk.OptionMenu(opts, self.runner_var, "")
        self._add_form_row(opts, 1, "Runner:", self.runner_menu)
        self._add_form_row(opts, 2, "Zone:", self.loc_entry)
        self._add_form_row(opts, 3, "Payment:", tk.OptionMenu(opts, self.pay_var, "Wallet", "Cash", "Card"))

        self.total_lbl = tk.Label(right, text="Subtotal: RM 0.00 | Fee: RM 2.00 | Total: RM 2.00", font=("Arial", 9, "bold"), bg="white", fg="#15803D")
        self.total_lbl.pack(anchor="w", pady=6)
        tk.Button(right, text="CHECKOUT", command=self.checkout, bg="#16A34A", fg="white", font=("Arial", 9, "bold"), pady=5).pack(fill="x")

        tk.Label(right, text="ACTIVE DELIVERIES", font=("Arial", 9, "bold"), bg="white").pack(anchor="w", pady=(8, 2))
        self.act_lb = tk.Listbox(right, height=3, font=("Consolas", 8), bg="#F1F5F9")
        self.act_lb.pack(fill="x")

        a_btns = tk.Frame(right, bg="white")
        a_btns.pack(fill="x", pady=4)
        tk.Button(a_btns, text="Pickup Food", command=self.pickup_delivery, bg="#D97706", fg="white", font=("Arial", 8, "bold"), relief="flat").pack(side="left", expand=True, fill="x", padx=(0, 2))
        tk.Button(a_btns, text="Complete", command=self.complete_delivery, bg="#0F766E", fg="white", font=("Arial", 8, "bold"), relief="flat").pack(side="left", expand=True, fill="x", padx=(2, 0))

        tk.Label(right, text="COMPLETED LOG", font=("Arial", 9, "bold"), bg="white").pack(anchor="w", pady=(4, 2))
        self.comp_lb = tk.Listbox(right, height=3, font=("Consolas", 8), bg="#ECFDF5")
        self.comp_lb.pack(fill="x", pady=(0, 4))
        tk.Button(right, text="VIEW RECEIPT", command=self.view_receipt, bg="#1D4ED8", fg="white", font=("Arial", 8, "bold"), pady=4).pack(fill="x")

    def _add_form_row(self, parent, r, label, widget):
        tk.Label(parent, text=label, font=("Arial", 9), bg="white").grid(row=r, column=0, sticky="w", pady=2)
        widget.config(width=20)
        widget.grid(row=r, column=1, sticky="e", pady=2)

    def _pic_widget(self, parent, meta):
        if os.path.exists(meta["img"]):
            try:
                p = tk.PhotoImage(file=meta["img"])
                self.photos.append(p)
                return tk.Label(parent, image=p, bg="white")
            except tk.TclError:
                pass
        c = tk.Canvas(parent, width=100, height=56, bg=meta["bg"], highlightthickness=1, highlightbackground=meta["fg"])
        c.create_text(50, 28, text=meta["item"].item_name[:12], font=("Arial", 8, "bold"), fill=meta["fg"])
        return c

    def set_category(self, cat):
        for k, b in self.cat_btns.items():
            b.config(bg="#15803D" if k == cat else "#E2E8F0", fg="white" if k == cat else "#0F172A")
        for w in self.grid_frame.winfo_children():
            w.destroy()
        filtered = [m for m in self.items_meta if cat == "All" or m["item"].category == cat]
        for c in range(2):
            self.grid_frame.columnconfigure(c, weight=1, uniform="col")
        for i, m in enumerate(filtered):
            item = m["item"]
            card = tk.Frame(self.grid_frame, bg="white", bd=1, relief="solid", padx=8, pady=6)
            card.grid(row=i // 2, column=i % 2, padx=5, pady=5, sticky="nsew")
            self._pic_widget(card, m).pack()
            tk.Label(card, text=item.item_name, font=("Arial", 9, "bold"), bg="white").pack()
            tk.Label(card, text=f"RM {item.price:.2f}", font=("Arial", 9, "bold"), bg="white", fg="#15803D").pack()
            btns = tk.Frame(card, bg="white")
            btns.pack(pady=3)
            tk.Button(btns, text="Select", command=lambda it=item: self.select_item(it), padx=6).pack(side="left", padx=2)
            tk.Button(btns, text="+ Cart", command=lambda it=item: self._add_qty(it, 1), bg="#16A34A", fg="white", padx=6).pack(side="left", padx=2)
        self.select_item(self.selected_item)

    def select_item(self, item):
        self.selected_item = item
        self.sel_lbl.config(text=f"Selected: {item.item_name} (RM {item.price:.2f})")

    def add_to_cart(self):
        try:
            qty = int(self.qty_var.get().strip())
            if qty <= 0:
                raise InvalidOrderError("Quantity must be > 0.")
            self._add_qty(self.selected_item, qty)
            self.qty_var.set("1")
        except (ValueError, InvalidOrderError) as e:
            messagebox.showerror("Error", str(e))

    def _add_qty(self, item, qty):
        self.cart.setdefault(item.item_id, {"item": item, "qty": 0})["qty"] += qty
        self.refresh_cart()

    def remove_cart_item(self):
        sel = self.cart_lb.curselection()
        if sel:
            del self.cart[list(self.cart.keys())[sel[0]]]
            self.refresh_cart()

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart()

    def _fee(self):
        return 2.00 if "+RM2" in self.deliv_var.get() else 0.00

    def refresh_cart(self):
        self.cart_lb.delete(0, tk.END)
        for e in self.cart.values():
            self.cart_lb.insert(tk.END, f"{e['item'].item_name:<15} x{e['qty']} RM {e['item'].price * e['qty']:.2f}")
        self.update_totals()

    def update_totals(self):
        sub = sum(e["item"].price * e["qty"] for e in self.cart.values())
        fee = self._fee()
        self.total_lbl.config(text=f"Subtotal: RM {sub:.2f} | Fee: RM {fee:.2f} | Total: RM {sub + fee:.2f}")

    def _chosen_runner(self):
        cur = self.runner_var.get()
        return next((r for r in self.runners if cur.startswith(r.runner_name + " ")), None)

    def refresh_runners(self):
        menu = self.runner_menu["menu"]
        menu.delete(0, "end")
        labels = [f"{r.runner_name} ({'Free' if r.is_available else 'Busy'})" for r in self.runners]
        for lbl in labels:
            menu.add_command(label=lbl, command=lambda v=lbl: self.runner_var.set(v))
        if not any(self.runner_var.get().startswith(r.runner_name + " ") for r in self.runners) and labels:
            self.runner_var.set(labels[0])

    def refresh_all(self):
        self.refresh_cart()
        self.refresh_runners()
        self.act_lb.delete(0, tk.END)
        for rec in self.active:
            self.act_lb.insert(tk.END, f"{rec['id']} | {rec['deliv'].runner.runner_name} | {rec['deliv'].track_delivery()}")
        self.comp_lb.delete(0, tk.END)
        for rec in self.completed:
            self.comp_lb.insert(tk.END, f"{rec['id']} | RM {rec['total']:.2f}")

    def show_qr(self, order_id, total, done_cb):
        win = tk.Toplevel(self.window)
        win.title("Scan QR")
        win.geometry("270x340")
        win.configure(bg="white")
        win.grab_set()
        tk.Label(win, text=f"{order_id} — RM {total:.2f}", font=("Arial", 11, "bold"), bg="white").pack(pady=8)
        c = tk.Canvas(win, width=180, height=180, bg="white", highlightthickness=1)
        c.pack()
        digest = hashlib.sha256(f"{order_id}:{total:.2f}".encode()).digest()
        for r in range(18):
            for col in range(18):
                if (digest[(r * 18 + col) % len(digest)] >> (col % 8)) & 1:
                    c.create_rectangle(10 + col * 9, 10 + r * 9, 19 + col * 9, 19 + r * 9, fill="black")
        tk.Button(win, text="I HAVE PAID", command=lambda: (win.destroy(), done_cb()), bg="#16A34A", fg="white", font=("Arial", 9, "bold"), pady=4).pack(pady=10)

    def checkout(self):
        try:
            if not self.cart:
                raise InvalidOrderError("Cart is empty.")
            loc = self.loc_entry.get().strip()
            if not Runner.is_valid_campus_zone(loc):
                raise InvalidOrderError("Zone must be Z1, Z2, Z3, NORTH, SOUTH, or LIBRARY.")
            runner = self._chosen_runner()
            if not runner or not runner.is_available:
                raise RunnerUnavailableError("Selected runner is busy.")

            cust = User("U001", "Student", "student@campus.edu", "0123456789", loc)
            order = FoodOrder(cust, "Campus Cafe", loc)
            for e in self.cart.values():
                order.add_item(e["item"], e["qty"])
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
                receipt = f"Order: {oid}\nRunner: {runner.runner_name}\nZone: {loc}\nTotal: RM {total:.2f}\n{msg}"
                self.active.append({"id": oid, "deliv": deliv, "total": total, "receipt": receipt})
                self.clear_cart()
                self.refresh_all()
                messagebox.showinfo("Success", receipt)

            if "wallet" in self.pay_var.get().lower():
                self.show_qr(oid, total, finish)
            else:
                finish()
        except CampusRunnerError as e:
            messagebox.showerror("Error", str(e))

    def _sel_active(self):
        s = self.act_lb.curselection()
        return self.active[s[0]] if s else (self.active[0] if len(self.active) == 1 else None)

    def pickup_delivery(self):
        rec = self._sel_active()
        if rec:
            rec["deliv"].pickup_food()
            self.refresh_all()

    def complete_delivery(self):
        rec = self._sel_active()
        if not rec:
            return
        if rec["deliv"].delivery_status == "Runner assigned":
            rec["deliv"].pickup_food()
        rec["deliv"].complete_delivery()
        self.active.remove(rec)
        self.completed.append(rec)
        self.refresh_all()
        messagebox.showinfo("Delivered", f"{rec['id']} delivered; {rec['deliv'].runner.runner_name} is free.")

    def view_receipt(self):
        s = self.comp_lb.curselection()
        rec = self.completed[s[0]] if s else (self.completed[0] if self.completed else None)
        if rec:
            messagebox.showinfo(f"Receipt - {rec['id']}", rec["receipt"])

    def run_oop_tour(self):
        out = []
        u = VIPCustomer("U9", "Mitra", "m@u.my", "0123456789", "Z1", 10)
        it = MenuItem("M9", "Nasi Goreng", "Demo", 6.5, "Food", True)
        Menu("MN9", "Cafe", [it])
        fo = FoodOrder(u, "Cafe", "Z1")
        fo.add_item(it, 1)
        r = Runner("DemoRunner", True, 4.8)
        d = Delivery(fo, r)

        out.append(f"[R1] Classes working together: VIPCustomer, Menu, FoodOrder, Delivery, Runner (Total RM {fo.calculate_total():.2f})")
        out.append(f"[R2] __init__ & class attrs: User.total_users={User.total_users}, Menu.menu_count={Menu.menu_count}")
        try:
            r.rating = 9.0
        except ValueError as e:
            out.append(f"[R3] @property setter check: {e}")
        out.append(f"[R4] Abstract class Payment methods: {sorted(Payment.__abstractmethods__)}")
        u.add_loyalty_points(5)
        out.append(f"[R5] Inheritance (User->Customer->VIPCustomer): points={u.loyalty_points}")
        out.append("[R6] Polymorphism loop: " + " | ".join(f"{type(p).__name__}: {p.process_payment(5.0).splitlines()[0]}" for p in (CashPayment(5.0), CardPayment(5.0), WalletPayment(5.0))))
        out.append(f"[R7] @classmethod/{'@staticmethod'}: {Order.next_order_id()}, valid Z1={Runner.is_valid_campus_zone('Z1')}")
        try:
            raise InvalidOrderError("Bad order caught")
        except CampusRunnerError as e:
            out.append(f"[R8] Custom exception: {type(e).__name__} -> {e}")
        out.append("[R9] GUI separated in gui.py & main.py")
        out.append("[R10] Multi-file project with docstrings on classes")

        fo.confirm_order()
        d.assign_runner(r)
        d.pickup_food()
        d.complete_delivery()
        out.append(f"[DNA-A] Runner lock & release: busy during delivery, now available={r.is_available}")
        out.append(f"[DNA-B] Order & zone validation: status={fo.status}, valid Z2={Runner.is_valid_campus_zone('Z2')}")

        text = "\n".join(out)
        print("\n--- OOP TOUR ---\n" + text)
        win = tk.Toplevel(self.window)
        win.title("OOP Tour")
        win.geometry("680x440")
        box = tk.Text(win, font=("Consolas", 9), wrap="word", padx=10, pady=10)
        box.pack(fill="both", expand=True)
        box.insert(tk.END, text)
        box.config(state="disabled")

    def run(self):
        self.window.mainloop()