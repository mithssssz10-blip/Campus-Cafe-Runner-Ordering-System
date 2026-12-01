# Campus Cafe Runner Ordering System (OOPulse)

An Object-Oriented Python application developed for **KMK2213 Object-Oriented Programming**. The system streamlines campus food ordering by connecting students (`Customer`) with campus vendors (`Vendor`) and student delivery runners (`Runner`), complete with menu management, payment processing, and delivery task tracking.

---

## System Architecture & UML Overview

The codebase implements the project's UML class design across four core domains:

* **User Hierarchy:** `User` (base class) extended by `Customer` and `Runner` subclasses.
* **Catalog & Ordering:** `Vendor` manages a `Menu` composed of `MenuItem` objects; customers place an `Order` which generates a `DeliveryTask` for an available runner.
* **Payment Polymorphism:** Abstract `Payment` base class with concrete `CashPayment` and `CardPayment` implementations.
* **Custom Exception Handling:** `CafeAppError` base exception with specialized subclasses such as `InvalidPriceError` and `RunnerUnavailableError`.

---

## Repository Structure

Each module corresponds to a dedicated class cluster from the UML diagram:

```text
Campus-Cafe-Runner-Ordering-System/
├── main.py           # CLI entry point, menus, and user interaction flow
├── system.py         # Core controller/manager logic coordinating orders & runners
├── users.py          # User, Customer, and Runner classes
├── menu.py           # Vendor, Menu, and MenuItem classes
├── orders.py         # Order, DeliveryTask, Payment, CashPayment, and CardPayment
├── exceptions.py     # CafeAppError, InvalidPriceError, and RunnerUnavailableError
└── requirements.txt  # Project dependencies
```

---

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/mithssssz10-blip/Campus-Cafe-Runner-Ordering-System.git](https://github.com/mithssssz10-blip/Campus-Cafe-Runner-Ordering-System.git)
   cd Campus-Cafe-Runner-Ordering-System
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Running the Application

Start the program from the root directory:
```bash
python main.py
```

---

## Team Division (Group OOPulse)

| Member | Module | Assigned Classes & Responsibilities |
| :--- | :--- | :--- |
| **Member 1** | `users.py` | `User`, `Customer`, `Runner` |
| **Member 2** | `menu.py` | `Vendor`, `Menu`, `MenuItem` |
| **Member 3** | `orders.py` | `Order`, `DeliveryTask`, `Payment`, `CashPayment`, `CardPayment` |
| **Member 4** | `system.py` | System controller, runner assignment, and state management |
| **Member 5** | `main.py` | CLI interface, input validation, and end-to-end integration |
