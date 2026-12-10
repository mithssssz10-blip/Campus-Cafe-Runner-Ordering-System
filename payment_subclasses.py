from payment_base import Payment

class CashPayment(Payment):
    def __init__(self, amount):
        super().__init__(amount)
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
        message = message + "Cash received: RM " + str(round(cash_received, 2)) + "\n"
        message = message + "Change: RM " + str(round(self._change_given, 2))
        return message
    
    def get_change_given(self):
        return self._change_given

class CardPayment(Payment):
    def __init__(self, amount):
        super().__init__(amount)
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
        message = message + "Amount: RM " + str(round(self._amount, 2))
        return message

class WalletPayment(Payment):
    def __init__(self, amount):
        super().__init__(amount)
        self._payment_method = "Wallet"
        self._wallet_phone = ""
    
    def make_payment(self, phone_number):
        if len(phone_number) < 10:
            self._payment_status = "Failed"
            return "Payment failed. Please enter a valid phone number."
        
        self._wallet_phone = phone_number
        self._payment_status = "Successful"
        
        message = "E-Wallet payment accepted!\n"
        message = message + "Amount: RM " + str(round(self._amount, 2))
        return message
