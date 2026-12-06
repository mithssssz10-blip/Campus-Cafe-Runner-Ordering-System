# gui.py

import tkinter as tk
from tkinter import messagebox


class CampusRunnerError(Exception):
    """Base exception for campus cafe"""
    pass


class InvalidOrderError(CampusRunnerError):
    """Raised when order inputs are invalid"""
    pass


class RunnerUnavailableError(CampusRunnerError):
    """Raised when no runner is available"""
    pass


class PaymentError(CampusRunnerError):
    """Raised when payment fails"""
    pass


class CafeGUI:

    def __init__(self, order_service):
        self.order_service = order_service

        self.window = tk.Tk()
        self.window.title("Campus Cafe Ordering System")
        self.window.geometry("400x450")

        # Title
        tk.Label(
            self.window,
            text="CAMPUS CAFE",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        # Food name
        tk.Label(self.window, text="Food Name:").pack()
        self.food_entry = tk.Entry(self.window, width=30)
        self.food_entry.pack(pady=5)

        # Quantity
        tk.Label(self.window, text="Quantity:").pack()
        self.quantity_entry = tk.Entry(self.window, width=30)
        self.quantity_entry.pack(pady=5)

        # Delivery Location
        tk.Label(self.window, text="Delivery Location:").pack()
        self.location_entry = tk.Entry(self.window, width=30)
        self.location_entry.pack(pady=5)

        # Payment method
        tk.Label(self.window, text="Payment Method:").pack()

        self.payment_method = tk.StringVar(value="Cash")

        tk.OptionMenu(
            self.window,
            self.payment_method,
            "Cash",
            "Card",
            "Wallet"
        ).pack(pady=5)

        # Place order button
        tk.Button(
            self.window,
            text="PLACE ORDER",
            command=self.place_order,
            bg="green",
            fg="white",
            width=20
        ).pack(pady=20)

    def show_error(self, message):
        messagebox.showerror("Error", message)

    def show_success(self, message):
        messagebox.showinfo("Order Successful", message)

    def place_order(self):

        food = self.food_entry.get()
        quantity = self.quantity_entry.get()
        location = self.location_entry.get()
        payment = self.payment_method.get()

        try:
            # Validate input
            if not food or not quantity or not location:
                raise InvalidOrderError(
                    "Please fill in all information!"
                )

            try:
                quantity = int(quantity)
            except ValueError:
                raise InvalidOrderError(
                    "Quantity must be a number!"
                )

            if quantity <= 0:
                raise InvalidOrderError(
                    "Quantity must be greater than zero!"
                )

            # Connect to OrderService
            result = self.order_service.place_order(
                food,
                quantity,
                location,
                payment
            )

            self.show_success(str(result))

        except CampusRunnerError as error:
            self.show_error(str(error))

        except Exception as error:
            self.show_error(f"Unexpected error: {error}")

    def run(self):
        self.window.mainloop()
