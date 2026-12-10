from payment_subclasses import CashPayment, CardPayment, WalletPayment

class MyPayment:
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
