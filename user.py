"""Core user and menu model classes for the Campus Cafe & Runner Ordering System."""


class User:
    """Base class representing a system user account."""

    total_users: int = 0  # [R2] Shared class attribute tracking total users

    def __init__(
        self,
        user_id: str,
        name: str,
        email: str,
        phone_number: str,
        address: str = "",
    ) -> None:
        """Initialize a User instance and increment the shared user counter."""
        self.user_id = user_id  # [R1]
        self.name = name
        self.email = email
        self.phone_number = phone_number
        self.address = address
        self.is_logged_in = False
        User.total_users += 1

    def login(self) -> bool:
        """Mark the user as logged in."""
        self.is_logged_in = True
        return self.is_logged_in

    def logout(self) -> None:
        """Mark the user as logged out."""
        self.is_logged_in = False

    def update_profile(
        self,
        name: str | None = None,
        email: str | None = None,
        phone_number: str | None = None,
        address: str | None = None,
    ) -> None:
        """Update basic profile details when new values are provided."""
        if name:
            self.name = name
        if email:
            self.email = email
        if phone_number:
            self.phone_number = phone_number
        if address is not None:
            self.address = address

    def validate_content(self) -> bool:
        """Check that required user fields are non-empty."""
        return bool(self.user_id and self.name and self.email and self.phone_number)

    def to_dict(self) -> dict:
        """Serialize user attributes into a dictionary."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "phone_number": self.phone_number,
            "address": self.address,
            "is_logged_in": self.is_logged_in,
        }


class Customer(User):
    """Represents a campus customer who browses menus and places orders."""

    default_loyalty_points: int = 0  # [R2] Shared default starting points

    def __init__(
        self,
        user_id: str,
        name: str,
        email: str,
        phone_number: str,
        delivery_address: str,
        loyalty_points: int | None = None,
    ) -> None:
        """Initialize a Customer with delivery address and loyalty points."""
        super().__init__(user_id, name, email, phone_number, delivery_address)
        self.delivery_address = delivery_address
        self.loyalty_points = (
            Customer.default_loyalty_points if loyalty_points is None else loyalty_points
        )
        self.orders = []  # [R1] Links Customer to FoodOrder objects

    def view_menu(self, menu: "Menu") -> list["MenuItem"]:
        """Return all menu items currently available in the given menu."""
        return [item for item in menu.get_menu_items() if item.is_available()]

    def add_loyalty_points(self, points: int) -> None:
        """Add earned loyalty points to the customer's balance."""
        if points > 0:
            self.loyalty_points += points

    def redeem_loyalty_points(self, points: int) -> bool:
        """Redeem loyalty points if the customer has enough balance."""
        if 0 < points <= self.loyalty_points:
            self.loyalty_points -= points
            return True
        return False

    def update_address(self, new_address: str) -> None:
        """Update the customer's default delivery location."""
        if new_address:
            self.delivery_address = new_address
            self.address = new_address

    def to_dict(self) -> dict:
        """Serialize customer attributes including loyalty points."""
        data = super().to_dict()
        data.update(
            {
                "delivery_address": self.delivery_address,
                "loyalty_points": self.loyalty_points,
            }
        )
        return data

class VIPCustomer(Customer):  # [R5] Grandchild: User -> Customer -> VIPCustomer
    """Represents a VIP campus customer who earns double loyalty points."""  # [R10]

    def __init__(
        self,
        user_id: str,
        name: str,
        email: str,
        phone_number: str,
        delivery_address: str,
        loyalty_points: int | None = None,
        tier: str = "Gold",
    ) -> None:
        """Initialize a VIPCustomer using super().__init__()."""
        super().__init__(
            user_id,
            name,
            email,
            phone_number,
            delivery_address,
            loyalty_points,
        )  # [R5]
        self.tier = tier

    def add_loyalty_points(self, points: int) -> None:
        """Award 2x loyalty points for VIP customers."""
        super().add_loyalty_points(points * 2)  # [R5]


class MenuItem:
    """Represents a single food or beverage item offered by a cafe."""

    currency: str = "MYR"  # [R2] Shared currency attribute across menu items

    def __init__(
        self,
        item_id: str,
        item_name: str,
        description: str,
        price: float,
        category: str,
        availability: bool = True,
    ) -> None:
        """Initialize a MenuItem with pricing, category, and availability."""
        self.item_id = item_id
        self.item_name = item_name
        self.description = description
        self.price = float(price)
        self.category = category
        self.availability = bool(availability)

    def update_details(
        self,
        item_name: str | None = None,
        description: str | None = None,
        price: float | None = None,
        category: str | None = None,
        availability: bool | None = None,
    ) -> None:
        """Update fields of the menu item."""
        if item_name:
            self.item_name = item_name
        if description is not None:
            self.description = description
        if price is not None and price >= 0:
            self.price = float(price)
        if category:
            self.category = category
        if availability is not None:
            self.availability = bool(availability)

    def set_availability(self, status: bool) -> None:
        """Set whether this menu item is currently available."""
        self.availability = bool(status)

    def is_available(self) -> bool:
        """Return True if the menu item is available to order."""
        return self.availability

    def get_price(self) -> float:
        """Return the price of the menu item."""
        return self.price

    def set_price(self, price: float) -> None:
        """Update the item price if non-negative."""
        if price >= 0:
            self.price = float(price)


class Menu:
    """Represents a cafe menu containing a collection of MenuItem objects."""

    menu_count: int = 0  # [R2] Shared counter of Menu instances created

    def __init__(self, menu_id: str, cafe_name: str, items: list[MenuItem] | None = None) -> None:
        """Initialize a Menu and optionally populate it with MenuItem objects."""
        self.menu_id = menu_id
        self.cafe_name = cafe_name
        self.items: list[MenuItem] = list(items) if items else []  # [R1] Aggregates MenuItem
        Menu.menu_count += 1

    def add_item(self, item: MenuItem) -> None:
        """Add a MenuItem to the menu."""
        self.items.append(item)

    def remove_item(self, item_id: str) -> bool:
        """Remove a MenuItem by ID; return True if removed."""
        for index, item in enumerate(self.items):
            if item.item_id == item_id:
                del self.items[index]
                return True
        return False

    def get_menu_items(self) -> list[MenuItem]:
        """Return all items in the menu."""
        return list(self.items)

    def get_item_by_category(self, category: str) -> list[MenuItem]:
        """Return items matching a given category (case-insensitive)."""
        target = category.strip().lower()
        return [item for item in self.items if item.category.lower() == target]

    def find_item_by_id(self, item_id: str) -> MenuItem | None:
        """Find and return a MenuItem by its ID, or None if not found."""
        for item in self.items:
            if item.item_id == item_id:
                return item
        return None
