"""Application shell — interactive menu and main loop."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo.errors import DuplicateKeyError, PyMongoError

from .database import Database
from .managers import (
    BookingManager,
    ClassManager,
    MemberManager,
    PaymentManager,
    PlanManager,
    SubscriptionManager,
    TrainerManager,
)
from .seed import seed_sample_data

if TYPE_CHECKING:
    from pymongo import MongoClient

from .config import DEFAULT_DB_NAME


class FitnessCenterApp:
    """Interactive CLI that delegates work to entity managers."""

    def __init__(
        self,
        client: MongoClient | None = None,
        db_name: str = DEFAULT_DB_NAME,
    ) -> None:
        self.db = Database(client=client, db_name=db_name)

        self.member_mgr = MemberManager(self.db)
        self.trainer_mgr = TrainerManager(self.db)
        self.plan_mgr = PlanManager(self.db)
        self.subscription_mgr = SubscriptionManager(self.db)
        self.class_mgr = ClassManager(self.db)
        self.booking_mgr = BookingManager(self.db)
        self.payment_mgr = PaymentManager(self.db)

    def run(self) -> None:
        actions = {
            "1": self.member_mgr.add,
            "2": self.member_mgr.view,
            "3": self.member_mgr.edit,
            "4": self.member_mgr.delete,
            "5": self.trainer_mgr.add,
            "6": self.trainer_mgr.view,
            "7": self.trainer_mgr.edit,
            "8": self.trainer_mgr.delete,
            "9": self.plan_mgr.add,
            "10": self.plan_mgr.view,
            "11": self.plan_mgr.edit,
            "12": self.plan_mgr.delete,
            "13": self.subscription_mgr.add,
            "14": self.subscription_mgr.view,
            "15": self.subscription_mgr.edit,
            "16": self.subscription_mgr.delete,
            "17": self.class_mgr.add,
            "18": self.class_mgr.view,
            "19": self.class_mgr.edit,
            "20": self.class_mgr.delete,
            "21": self.booking_mgr.add,
            "22": self.booking_mgr.view,
            "23": self.booking_mgr.edit,
            "24": self.booking_mgr.delete,
            "25": self.payment_mgr.add,
            "26": self.payment_mgr.view,
            "27": self.payment_mgr.edit,
            "28": self.payment_mgr.delete,
            "29": lambda: seed_sample_data(self.db),
            "0": None,
        }

        while True:
            self._print_menu()
            choice = input("Enter your choice: ").strip()

            if choice == "0":
                print("Exiting application.")
                break

            action = actions.get(choice)
            if action is None:
                print("Invalid choice. Please try again.")
                continue

            try:
                action()
            except DuplicateKeyError:
                print(
                    "Duplicate value found. Phone, email, and plan names must remain unique."
                )
            except ValueError as exc:
                print(f"Input error: {exc}")
            except PyMongoError as exc:
                print(f"Database error: {exc}")
            except Exception as exc:
                print(f"Unexpected error: {exc}")

    @staticmethod
    def _print_menu() -> None:
        print("\n=== Fitness Center Management System (MongoDB CRUD) ===")
        print("1. Add member")
        print("2. View members")
        print("3. Edit member")
        print("4. Delete member")
        print("5. Add trainer")
        print("6. View trainers")
        print("7. Edit trainer")
        print("8. Delete trainer")
        print("9. Add membership plan")
        print("10. View membership plans")
        print("11. Edit membership plan")
        print("12. Delete membership plan")
        print("13. Create subscription")
        print("14. View subscriptions")
        print("15. Edit subscription")
        print("16. Delete subscription")
        print("17. Schedule workout class")
        print("18. View workout classes")
        print("19. Edit workout class")
        print("20. Delete workout class")
        print("21. Book class for member")
        print("22. View class bookings")
        print("23. Edit class booking")
        print("24. Delete class booking")
        print("25. Record payment")
        print("26. View payments")
        print("27. Edit payment")
        print("28. Delete payment")
        print("29. Seed sample data")
        print("0. Exit")
