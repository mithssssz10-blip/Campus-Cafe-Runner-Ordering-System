class OrderItem:
    """Stores a food item and its quantity."""

    def __init__(self, item, quantity):
        self.item = item
        self.quantity = 1
        self.set_quantity(quantity)

    def calculate_subtotal(self):
        return self.item.get_price() * self.quantity

    def get_quantity(self):
        return self.quantity

    def set_quantity(self, quantity):
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")

        self.quantity = quantity


class FoodOrder:
    """Manages the items in a food order."""

    def __init__(self, customer, pickup_location, delivery_location):
        self.customer = customer
        self.pickup_location = pickup_location
        self.delivery_location = delivery_location
        self.items = []
        self.status = "Pending"

    def add_item(self, item, quantity=1):
        order_item = OrderItem(item, quantity)
        self.items.append(order_item)

    def calculate_subtotal(self):
        total = 0

        for item in self.items:
            total += item.calculate_subtotal()

        return total

    def calculate_total(self, delivery_fee=0):
        return self.calculate_subtotal() + delivery_fee

    def confirm_order(self):
        if not self.items:
            raise ValueError("Please add an item before confirming.")

        if not self.pickup_location.strip():
            raise ValueError("Pickup location is required.")

        if not self.delivery_location.strip():
            raise ValueError("Delivery location is required.")

        self.status = "Confirmed"


class Delivery:
    """Manages runner assignment and delivery status."""

    def __init__(self, order, runner=None):
        self.order = order
        self.runner = runner
        self.delivery_status = "Waiting for runner"

    def assign_runner(self, runner):
        if runner is None:
            raise ValueError("Please select a runner.")

        if not runner.is_available:
            raise ValueError("The selected runner is not available.")

        self.runner = runner
        runner.is_available = False
        self.delivery_status = "Runner assigned"

    def pickup_food(self):
        if self.runner is None:
            raise ValueError("A runner must be assigned first.")

        if self.order.status != "Confirmed":
            raise ValueError("The order must be confirmed first.")

        self.delivery_status = "Food picked up"

    def complete_delivery(self):
        if self.delivery_status != "Food picked up":
            raise ValueError("The food must be picked up first.")

        self.delivery_status = "Delivered"
        self.order.status = "Completed"
        self.runner.is_available = True

    def track_delivery(self):
        return self.delivery_status


class OrderService:
    """Coordinates order checkout and delivery.""" #[R10]

    def __init__(self): #[R2]
        self.completed_checkouts = 0
        
    def checkout(self, order, delivery, runner, payment):
        order.confirm_order()
        delivery.assign_runner(runner)

        total = order.calculate_total()

        payment_status = payment.process_payment(total)

        return {
            "order_status": order.status,
            "subtotal": order.calculate_subtotal(),
            "total": total,
            "delivery_status": delivery.track_delivery(),
            "payment_status": payment_status
        }

    def place_order(self, order, delivery, runner, payment):
        return self.checkout(order,delivery, runner, payment)
