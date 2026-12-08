
# main.py

from gui import CafeGUI
from services import OrderService


def main():
    # Create OrderService object
    order_service = OrderService()

    # Start Cafe GUI
    app = CafeGUI(order_service)

    # Run the application
    app.run()


if __name__ == "__main__":
    main()
