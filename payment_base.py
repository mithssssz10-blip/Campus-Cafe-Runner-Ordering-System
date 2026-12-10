#payment_base
from abc import ABC, abstractmethod

class Payment(ABC):
    def __init__(self, amount):
        self._amount = amount
        self._payment_method = ""
        self._payment_status = "Pending"
    
    def get_amount(self):
        return self._amount
    
    def get_payment_method(self):
        return self._payment_method
    
    def get_payment_status(self):
        return self._payment_status
    
    @abstractmethod
    def make_payment(self):
        pass
