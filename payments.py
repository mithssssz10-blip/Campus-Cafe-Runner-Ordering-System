from abc import ABC, abstractmethod


class Payment(ABC):  # [R4] Abstract base class
    """Abstract base class representing a payment transaction."""  # [R10]

    def __init__(self, amount):  # [R2]
        self._amount = 0.0
        self.amount = amount  # [R3] Uses @property setter validation
        self._payment_method = ""
        self._payment_status = "Pending"

    @property
    def amount(self):  # [R3]
        return self._amount

    @amount.setter
    def amount(self, value):  # [R3] Rejects negative/invalid payment amounts
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise ValueError("Payment amount must be a non-negative number.")
        self._amount = float(value)

    def get_amount(self):
        return self._amount

    def get_payment_method(self):
        return self._payment_method

    def get_payment_status(self):
        return self._payment_status

    @abstractmethod
    def make_payment(self, *args):  # [R4] First @abstractmethod
        """Execute payment using method-specific details."""
        pass

    @abstractmethod
    def process_payment(self, amount):  # [R4] Second @abstractmethod (polymorphic)
        """Polymorphically process a payment for the given amount."""
        pass


class CashPayment(Payment):  # [R5] Subclass 1
    """Handles cash payments and change calculation."""  # [R10]

    def __init__(self, amount):  # [R2]
        super().__init__(amount)  # [R5]
        self._payment_method = "Cash"
        self._cash_received = 0.0
        self._change_given = 0.0

    def make_payment(self, cash_received):
        if cash_received < self._amount:
            self._payment_status = "Failed"
            return "Payment failed. Not enough cash."

        self._cash_received = cash_received
        self._change_given = cash_received - self._amount
        self._payment_status = "Successful"

        message = "Cash payment accepted!\n"
        message += "Cash received: RM " + str(round(cash_received, 2)) + "\n"
        message += "Change: RM " + str(round(self._change_given, 2))
        return message

    def process_payment(self, amount):  # [R6] Polymorphic override (no isinstance)
        self.amount = amount
        return self.make_payment(amount)

    def get_change_given(self):
        return self._change_given


class CardPayment(Payment):  # [R5] Subclass 2
    """Handles debit/credit card payments."""  # [R10]

    def __init__(self, amount):  # [R2]
        super().__init__(amount)  # [R5]
        self._payment_method = "Card"
        self._card_number = ""
        self._card_expiry = ""
        self._cardholder_name = ""

    def make_payment(self, card_number, card_expiry, cardholder_name):
        if len(card_number) < 8:
            self._payment_status = "Failed"
            return "Payment failed. Invalid card number."

        self._card_number = card_number
        self._card_expiry = card_expiry
        self._cardholder_name = cardholder_name
        self._payment_status = "Successful"

        message = "Card payment accepted!\n"
        message += "Amount: RM " + str(round(self._amount, 2))
        return message

    def process_payment(self, amount):  # [R6] Polymorphic override (no isinstance)
        self.amount = amount
        return self.make_payment("1234567812345678", "12/28", "Customer")


class WalletPayment(Payment):  # [R5] Subclass 3
    """Handles E-Wallet / DuitNow QR payments."""  # [R10]

    def __init__(self, amount):  # [R2]
        super().__init__(amount)  # [R5]
        self._payment_method = "Wallet"
        self._wallet_phone = ""

    def make_payment(self, phone_number):
        if len(phone_number) < 10:
            self._payment_status = "Failed"
            return "Payment failed. Please enter a valid phone number."

        self._wallet_phone = phone_number
        self._payment_status = "Successful"

        message = "E-Wallet payment accepted!\n"
        message += "Amount: RM " + str(round(self._amount, 2))
        return message

    def process_payment(self, amount):  # [R6] Polymorphic override (no isinstance)
        self.amount = amount
        return self.make_payment("0123456789")


class MyPayment:
    """Factory helper for instantiating payment objects."""  # [R10]

    def __init__(self):  # [R2]
        self.supported_types = ("cash", "card", "wallet")

    def create_payment(self, payment_type, amount):
        type_lower = payment_type.lower()

        if type_lower == "cash":
            return CashPayment(amount)
        elif type_lower == "card":
            return CardPayment(amount)
        elif type_lower == "wallet":
            return WalletPayment(amount)
        else:
            print("Error: Invalid payment type")
            return None
