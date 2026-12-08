from typing import ClassVar


class Order:
    _order_counter: ClassVar[int] = 0

    def __init__(self, order_id: str | None = None) -> None:
        self._order_id: str = order_id if order_id else self.next_order_id()

    @classmethod
    def next_order_id(cls) -> str:
        cls._order_counter += 1
        return f"ORD-{cls._order_counter:04d}"

    @property
    def order_id(self) -> str:
        return self._order_id


class Runner:
    _runner_count: ClassVar[int] = 0
    _valid_zones: ClassVar[set[str]] = {"Z1", "Z2", "Z3", "NORTH", "SOUTH", "LIBRARY"}

    def __init__(self, runner_name: str, is_available: bool = True, rating: float = 5.0) -> None:
        if not isinstance(runner_name, str) or not runner_name.strip():
            raise ValueError("Runner name cannot be empty.")
        self._runner_name: str = runner_name.strip()
        self._is_available: bool = bool(is_available)
        self._rating: float = 0.0
        self.set_rating(rating)

        Runner._runner_count += 1
        self._total_runners: int = Runner._runner_count

    @staticmethod
    def is_valid_campus_zone(zone_id: str) -> bool:
        return isinstance(zone_id, str) and zone_id.strip().upper() in Runner._valid_zones

    @property
    def runner_name(self) -> str:
        return self._runner_name

    @property
    def is_available(self) -> bool:
        return self._is_available

    @is_available.setter
    def is_available(self, value: bool) -> None:
        self._is_available = bool(value)

    @property
    def total_runners(self) -> int:
        return Runner._runner_count

    def get_rating(self) -> float:
        return self._rating

    def set_rating(self, rating: float) -> None:
        if isinstance(rating, bool) or not isinstance(rating, (int, float)):
            raise ValueError("Rating must be a number between 0.0 and 5.0.")
        val = float(rating)
        if not (0.0 <= val <= 5.0):
            raise ValueError("Rating must be between 0.0 and 5.0.")
        self._rating = round(val, 2)


if __name__ == "__main__":
    o1 = Order()
    o2 = Order()
    r1 = Runner("Aiman", is_available=True, rating=4.5)
    r1.set_rating(4.8)

    print("Order 1 ID:", o1.order_id)
    print("Order 2 ID:", o2.order_id)
    print("Runner:", r1.runner_name, "| Available:", r1.is_available, "| Rating:", r1.get_rating())
    print("Total runners:", r1.total_runners)
    print("Valid zone Z1:", Runner.is_valid_campus_zone("Z1"))
    print("Valid zone INVALID:", Runner.is_valid_campus_zone("INVALID"))0
