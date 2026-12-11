from typing import ClassVar


class Order:
    """Generates and stores formatted sequential order IDs."""  # [R10]

    _order_counter: ClassVar[int] = 0  # [R2]

    def __init__(self, order_id: str | None = None) -> None:  # [R2]
        self._order_id: str = order_id if order_id else self.next_order_id()

    @classmethod
    def next_order_id(cls) -> str:  # [R7] @classmethod
        cls._order_counter += 1
        return f"ORD-{cls._order_counter:04d}"

    @property
    def order_id(self) -> str:
        return self._order_id


class Runner:
    """Represents a campus delivery runner with availability and rating validation."""  # [R10]

    _runner_count: ClassVar[int] = 0  # [R2]
    _valid_zones: ClassVar[set[str]] = {"Z1", "Z2", "Z3", "NORTH", "SOUTH", "LIBRARY"}

    def __init__(self, runner_name: str, is_available: bool = True, rating: float = 5.0) -> None:  # [R2]
        if not isinstance(runner_name, str) or not runner_name.strip():
            raise ValueError("Runner name cannot be empty.")
        self._runner_name: str = runner_name.strip()
        self._is_available: bool = bool(is_available)
        self._rating: float = 0.0
        self.rating = rating  # [R3] Uses @property setter

        Runner._runner_count += 1
        self._total_runners: int = Runner._runner_count

    @staticmethod
    def is_valid_campus_zone(zone_id: str) -> bool:  # [R7] @staticmethod
        return isinstance(zone_id, str) and zone_id.strip().upper() in Runner._valid_zones

    @property
    def runner_name(self) -> str:
        return self._runner_name

    @property
    def is_available(self) -> bool:  # [R3] Private attribute 1
        return self._is_available

    @is_available.setter
    def is_available(self, value: bool) -> None:  # [R3]
        if not isinstance(value, bool):
            raise ValueError("Availability must be a boolean (True or False).")
        self._is_available = value

    @property
    def rating(self) -> float:  # [R3] Private attribute 2
        return self._rating

    @rating.setter
    def rating(self, rating: float) -> None:  # [R3] Rejects ratings outside 0.0..5.0
        if isinstance(rating, bool) or not isinstance(rating, (int, float)):
            raise ValueError("Rating must be a number between 0.0 and 5.0.")
        val = float(rating)
        if not (0.0 <= val <= 5.0):
            raise ValueError("Rating must be between 0.0 and 5.0.")
        self._rating = round(val, 2)

    @property
    def total_runners(self) -> int:
        return Runner._runner_count

    def get_rating(self) -> float:
        return self._rating

    def set_rating(self, rating: float) -> None:
        self.rating = rating
