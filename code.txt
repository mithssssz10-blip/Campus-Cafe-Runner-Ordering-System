
# exceptions.py

class CampusRunnerError(Exception):
    """Base error for Campus Cafe system."""
    def __init__(self, message="Campus Cafe system error"):
        self.message = message
        super().__init__(self.message)


class InvalidOrderError(CampusRunnerError):
    """Error for invalid orders."""
    def __init__(self, message="Invalid order!"):
        super().__init__(message)


class RunnerUnavailableError(CampusRunnerError):
    """Error when no runner is available."""
    def __init__(self, message="No runner available!"):
        super().__init__(message)


class PaymentError(CampusRunnerError):
    """Error when payment fails."""
    def __init__(self, message="Payment failed!"):
        super().__init__(message)
