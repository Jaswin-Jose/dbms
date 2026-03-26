import os
from datetime import date, datetime

from pymongo import ASCENDING, MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError, ServerSelectionTimeoutError


DEFAULT_DB_NAME = "fitness_center_management"


class FitnessCenterManagementSystem:
    def __init__(self, client: MongoClient | None = None, db_name: str = DEFAULT_DB_NAME):
        self.client = client or self.create_client()
        self.db = self.client[db_name]
        self.counters = self.db["counters"]
        self.members = self.db["members"]
        self.trainers = self.db["trainers"]
        self.membership_plans = self.db["membership_plans"]
        self.subscriptions = self.db["subscriptions"]
        self.workout_classes = self.db["workout_classes"]
        self.class_bookings = self.db["class_bookings"]
        self.payments = self.db["payments"]
        self.initialize_collections()

    @staticmethod
    def create_client() -> MongoClient:
        if os.getenv("MONGO_USE_MOCK") == "1":
            from mongomock import MongoClient as MockMongoClient

            print("Using mock MongoDB instance for this session.")
            return MockMongoClient()

        mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)

        try:
            client.admin.command("ping")
        except ServerSelectionTimeoutError as exc:
            raise RuntimeError(
                "MongoDB server is not reachable. Start MongoDB or set MONGO_USE_MOCK=1 for a demo session."
            ) from exc

        return client

    def initialize_collections(self) -> None:
        self.members.create_index([("member_id", ASCENDING)], unique=True)
        self.members.create_index([("phone", ASCENDING)], unique=True)
        self.members.create_index([("email", ASCENDING)], unique=True)

        self.trainers.create_index([("trainer_id", ASCENDING)], unique=True)
        self.trainers.create_index([("phone", ASCENDING)], unique=True)

        self.membership_plans.create_index([("plan_id", ASCENDING)], unique=True)
        self.membership_plans.create_index([("plan_name", ASCENDING)], unique=True)

        self.subscriptions.create_index([("subscription_id", ASCENDING)], unique=True)
        self.workout_classes.create_index([("class_id", ASCENDING)], unique=True)
        self.class_bookings.create_index([("booking_id", ASCENDING)], unique=True)
        self.class_bookings.create_index([("class_id", ASCENDING), ("member_id", ASCENDING)], unique=True)
        self.payments.create_index([("payment_id", ASCENDING)], unique=True)

    def run(self) -> None:
        actions = {
            "1": self.add_member,
            "2": self.view_members,
            "3": self.edit_member,
            "4": self.delete_member,
            "5": self.add_trainer,
            "6": self.view_trainers,
            "7": self.edit_trainer,
            "8": self.delete_trainer,
            "9": self.add_plan,
            "10": self.view_plans,
            "11": self.edit_plan,
            "12": self.delete_plan,
            "13": self.create_subscription,
            "14": self.view_subscriptions,
            "15": self.edit_subscription,
            "16": self.delete_subscription,
            "17": self.schedule_class,
            "18": self.view_classes,
            "19": self.edit_class,
            "20": self.delete_class,
            "21": self.book_class,
            "22": self.view_class_bookings,
            "23": self.edit_booking,
            "24": self.delete_booking,
            "25": self.record_payment,
            "26": self.view_payments,
            "27": self.edit_payment,
            "28": self.delete_payment,
            "29": self.seed_sample_data,
            "0": None,
        }

        while True:
            self.print_main_menu()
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
                print("Duplicate value found. Phone, email, and plan names must remain unique.")
            except ValueError as exc:
                print(f"Input error: {exc}")
            except PyMongoError as exc:
                print(f"Database error: {exc}")
            except Exception as exc:
                print(f"Unexpected error: {exc}")

    @staticmethod
    def print_main_menu() -> None:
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

    def add_member(self) -> None:
        self.ensure_documents(self.membership_plans, "Add at least one membership plan first.")

        full_name = self.prompt_non_empty("Member name: ")
        phone = self.prompt_non_empty("Phone: ")
        email = self.prompt_non_empty("Email: ")
        gender = self.prompt_non_empty("Gender: ")
        join_date = self.prompt_date("Join date (YYYY-MM-DD, blank for today): ", allow_blank=True)
        plan_id = self.select_membership_plan()

        trainer_id = None
        if self.has_documents(self.trainers):
            trainer_id = self.prompt_optional_reference(
                collection=self.trainers,
                key_field="trainer_id",
                prompt="Trainer ID for this member (optional, blank to skip): ",
            )

        plan = self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")
        member_id = self.next_id("members")
        subscription_id = self.next_id("subscriptions")

        member_doc = {
            "member_id": member_id,
            "full_name": full_name,
            "phone": phone,
            "email": email,
            "gender": gender,
            "join_date": join_date,
        }
        subscription_doc = {
            "subscription_id": subscription_id,
            "member_id": member_id,
            "plan_id": plan_id,
            "trainer_id": trainer_id,
            "start_date": join_date,
            "end_date": self.add_months(join_date, plan["duration_months"]),
            "status": "Active",
        }

        self.members.insert_one(member_doc)
        try:
            self.subscriptions.insert_one(subscription_doc)
        except Exception:
            self.members.delete_one({"member_id": member_id})
            raise

        print(f"Member added successfully with the {plan['plan_name']} plan.")

    def view_members(self) -> None:
        members = list(self.members.find({}, {"_id": 0}).sort("member_id", ASCENDING))
        if not members:
            print("No records found.")
            return

        plans = self.build_lookup(self.membership_plans, "plan_id", "plan_name")
        latest_subscriptions = self.get_latest_subscription_map()

        rows = []
        for member in members:
            subscription = latest_subscriptions.get(member["member_id"])
            plan_name = "-"
            if subscription:
                plan_name = plans.get(subscription["plan_id"], "Unknown")
            rows.append(
                {
                    "member_id": member["member_id"],
                    "full_name": member["full_name"],
                    "phone": member["phone"],
                    "email": member["email"],
                    "gender": member["gender"],
                    "join_date": member["join_date"],
                    "current_plan": plan_name,
                }
            )

        self.print_rows(rows)

    def edit_member(self) -> None:
        member_id = self.prompt_int("Member ID to edit: ", minimum=1)
        member = self.get_required_document(self.members, "member_id", member_id, "Member")

        updates = {
            "full_name": self.prompt_non_empty(f"Member name [{member['full_name']}]: ", default=member["full_name"]),
            "phone": self.prompt_non_empty(f"Phone [{member['phone']}]: ", default=member["phone"]),
            "email": self.prompt_non_empty(f"Email [{member['email']}]: ", default=member["email"]),
            "gender": self.prompt_non_empty(f"Gender [{member['gender']}]: ", default=member["gender"]),
            "join_date": self.prompt_date(
                f"Join date [{member['join_date']}] (YYYY-MM-DD): ",
                default=member["join_date"],
            ),
        }
        self.members.update_one({"member_id": member_id}, {"$set": updates})

        latest_subscription = self.subscriptions.find_one(
            {"member_id": member_id},
            {"_id": 0},
            sort=[("subscription_id", -1)],
        )
        if latest_subscription and self.confirm("Change the member's current membership plan/trainer as well? (y/n): "):
            plan_id = self.select_membership_plan(default=latest_subscription["plan_id"])
            trainer_id = latest_subscription.get("trainer_id")

            if self.has_documents(self.trainers):
                current_trainer = trainer_id if trainer_id is not None else "None"
                trainer_id = self.prompt_optional_reference(
                    collection=self.trainers,
                    key_field="trainer_id",
                    prompt=f"Trainer ID [{current_trainer}] (blank to keep, 0 to remove): ",
                    default=trainer_id,
                    allow_remove=True,
                )

            plan = self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")
            start_date = latest_subscription.get("start_date", updates["join_date"])
            self.subscriptions.update_one(
                {"subscription_id": latest_subscription["subscription_id"]},
                {
                    "$set": {
                        "plan_id": plan_id,
                        "trainer_id": trainer_id,
                        "end_date": self.add_months(start_date, plan["duration_months"]),
                    }
                },
            )

        print("Member updated successfully.")

    def delete_member(self) -> None:
        member_id = self.prompt_int("Member ID to delete: ", minimum=1)
        member = self.get_required_document(self.members, "member_id", member_id, "Member")

        if not self.confirm(f"Delete member {member['full_name']} and all related subscriptions, bookings, and payments? (y/n): "):
            print("Deletion cancelled.")
            return

        subscription_ids = [
            doc["subscription_id"]
            for doc in self.subscriptions.find({"member_id": member_id}, {"_id": 0, "subscription_id": 1})
        ]

        if subscription_ids:
            self.payments.delete_many({"subscription_id": {"$in": subscription_ids}})
            self.subscriptions.delete_many({"member_id": member_id})

        self.class_bookings.delete_many({"member_id": member_id})
        self.members.delete_one({"member_id": member_id})
        print("Member deleted successfully.")

    def add_trainer(self) -> None:
        trainer_doc = {
            "trainer_id": self.next_id("trainers"),
            "full_name": self.prompt_non_empty("Trainer name: "),
            "specialty": self.prompt_non_empty("Specialty: "),
            "phone": self.prompt_non_empty("Phone: "),
            "experience_years": self.prompt_int("Years of experience: ", minimum=0),
            "salary": self.prompt_float("Monthly salary: ", minimum=0),
        }
        self.trainers.insert_one(trainer_doc)
        print("Trainer added successfully.")

    def view_trainers(self) -> None:
        trainers = list(self.trainers.find({}, {"_id": 0}).sort("trainer_id", ASCENDING))
        self.print_rows(trainers)

    def edit_trainer(self) -> None:
        trainer_id = self.prompt_int("Trainer ID to edit: ", minimum=1)
        trainer = self.get_required_document(self.trainers, "trainer_id", trainer_id, "Trainer")

        updates = {
            "full_name": self.prompt_non_empty(f"Trainer name [{trainer['full_name']}]: ", default=trainer["full_name"]),
            "specialty": self.prompt_non_empty(f"Specialty [{trainer['specialty']}]: ", default=trainer["specialty"]),
            "phone": self.prompt_non_empty(f"Phone [{trainer['phone']}]: ", default=trainer["phone"]),
            "experience_years": self.prompt_int(
                f"Years of experience [{trainer['experience_years']}]: ",
                minimum=0,
                default=trainer["experience_years"],
            ),
            "salary": self.prompt_float(
                f"Monthly salary [{trainer['salary']}]: ",
                minimum=0,
                default=trainer["salary"],
            ),
        }
        self.trainers.update_one({"trainer_id": trainer_id}, {"$set": updates})
        print("Trainer updated successfully.")

    def delete_trainer(self) -> None:
        trainer_id = self.prompt_int("Trainer ID to delete: ", minimum=1)
        trainer = self.get_required_document(self.trainers, "trainer_id", trainer_id, "Trainer")

        if not self.confirm(
            f"Delete trainer {trainer['full_name']}? Their classes will be removed and subscriptions will be unassigned. (y/n): "
        ):
            print("Deletion cancelled.")
            return

        class_ids = [doc["class_id"] for doc in self.workout_classes.find({"trainer_id": trainer_id}, {"_id": 0, "class_id": 1})]
        if class_ids:
            self.class_bookings.delete_many({"class_id": {"$in": class_ids}})
            self.workout_classes.delete_many({"trainer_id": trainer_id})

        self.subscriptions.update_many({"trainer_id": trainer_id}, {"$set": {"trainer_id": None}})
        self.trainers.delete_one({"trainer_id": trainer_id})
        print("Trainer deleted successfully.")

    def add_plan(self) -> None:
        plan_doc = {
            "plan_id": self.next_id("membership_plans"),
            "plan_name": self.prompt_non_empty("Plan name: "),
            "duration_months": self.prompt_int("Duration in months: ", minimum=1),
            "fee": self.prompt_float("Fee: ", minimum=0),
            "access_level": self.prompt_non_empty("Access level: "),
        }
        self.membership_plans.insert_one(plan_doc)
        print("Membership plan added successfully.")

    def view_plans(self) -> None:
        plans = list(self.membership_plans.find({}, {"_id": 0}).sort("plan_id", ASCENDING))
        self.print_rows(plans)

    def edit_plan(self) -> None:
        plan_id = self.prompt_int("Plan ID to edit: ", minimum=1)
        plan = self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")

        updates = {
            "plan_name": self.prompt_non_empty(f"Plan name [{plan['plan_name']}]: ", default=plan["plan_name"]),
            "duration_months": self.prompt_int(
                f"Duration in months [{plan['duration_months']}]: ",
                minimum=1,
                default=plan["duration_months"],
            ),
            "fee": self.prompt_float(f"Fee [{plan['fee']}]: ", minimum=0, default=plan["fee"]),
            "access_level": self.prompt_non_empty(
                f"Access level [{plan['access_level']}]: ",
                default=plan["access_level"],
            ),
        }
        self.membership_plans.update_one({"plan_id": plan_id}, {"$set": updates})
        print("Membership plan updated successfully.")

    def delete_plan(self) -> None:
        plan_id = self.prompt_int("Plan ID to delete: ", minimum=1)
        plan = self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")

        if not self.confirm(
            f"Delete plan {plan['plan_name']}? Related subscriptions and their payments will also be deleted. (y/n): "
        ):
            print("Deletion cancelled.")
            return

        subscription_ids = [
            doc["subscription_id"]
            for doc in self.subscriptions.find({"plan_id": plan_id}, {"_id": 0, "subscription_id": 1})
        ]
        if subscription_ids:
            self.payments.delete_many({"subscription_id": {"$in": subscription_ids}})
            self.subscriptions.delete_many({"plan_id": plan_id})

        self.membership_plans.delete_one({"plan_id": plan_id})
        print("Membership plan deleted successfully.")

    def create_subscription(self) -> None:
        self.ensure_documents(self.members, "Add at least one member first.")
        self.ensure_documents(self.membership_plans, "Add at least one membership plan first.")

        member_id = self.prompt_int("Member ID: ", minimum=1)
        self.get_required_document(self.members, "member_id", member_id, "Member")

        plan_id = self.select_membership_plan()
        trainer_id = None
        if self.has_documents(self.trainers):
            trainer_id = self.prompt_optional_reference(
                collection=self.trainers,
                key_field="trainer_id",
                prompt="Trainer ID (optional, blank to skip): ",
            )

        start_date = self.prompt_date("Start date (YYYY-MM-DD, blank for today): ", allow_blank=True)
        plan = self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")

        subscription_doc = {
            "subscription_id": self.next_id("subscriptions"),
            "member_id": member_id,
            "plan_id": plan_id,
            "trainer_id": trainer_id,
            "start_date": start_date,
            "end_date": self.add_months(start_date, plan["duration_months"]),
            "status": self.prompt_status("Status [Active/Expired/Paused] (blank for Active): ", default="Active"),
        }
        self.subscriptions.insert_one(subscription_doc)
        print("Subscription created successfully.")

    def view_subscriptions(self) -> None:
        subscriptions = list(self.subscriptions.find({}, {"_id": 0}).sort("subscription_id", ASCENDING))
        if not subscriptions:
            print("No records found.")
            return

        member_lookup = self.build_lookup(self.members, "member_id", "full_name")
        plan_lookup = self.build_lookup(self.membership_plans, "plan_id", "plan_name")
        trainer_lookup = self.build_lookup(self.trainers, "trainer_id", "full_name")

        rows = []
        for subscription in subscriptions:
            rows.append(
                {
                    "subscription_id": subscription["subscription_id"],
                    "member": member_lookup.get(subscription["member_id"], "Unknown"),
                    "plan_name": plan_lookup.get(subscription["plan_id"], "Unknown"),
                    "trainer": trainer_lookup.get(subscription.get("trainer_id"), "Not assigned"),
                    "start_date": subscription["start_date"],
                    "end_date": subscription["end_date"],
                    "status": subscription["status"],
                }
            )

        self.print_rows(rows)

    def edit_subscription(self) -> None:
        subscription_id = self.prompt_int("Subscription ID to edit: ", minimum=1)
        subscription = self.get_required_document(
            self.subscriptions,
            "subscription_id",
            subscription_id,
            "Subscription",
        )

        current_member_id = subscription["member_id"]
        current_plan_id = subscription["plan_id"]
        current_trainer_id = subscription.get("trainer_id")
        member_id = self.prompt_int(
            f"Member ID [{current_member_id}]: ",
            minimum=1,
            default=current_member_id,
        )
        self.get_required_document(self.members, "member_id", member_id, "Member")

        plan_id = self.select_membership_plan(default=current_plan_id)
        plan = self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")

        trainer_id = current_trainer_id
        if self.has_documents(self.trainers):
            trainer_label = current_trainer_id if current_trainer_id is not None else "None"
            trainer_id = self.prompt_optional_reference(
                collection=self.trainers,
                key_field="trainer_id",
                prompt=f"Trainer ID [{trainer_label}] (blank to keep, 0 to remove): ",
                default=current_trainer_id,
                allow_remove=True,
            )

        start_date = self.prompt_date(
            f"Start date [{subscription['start_date']}] (YYYY-MM-DD): ",
            default=subscription["start_date"],
        )
        status = self.prompt_status(
            f"Status [{subscription['status']}] (Active/Expired/Paused): ",
            default=subscription["status"],
        )

        updates = {
            "member_id": member_id,
            "plan_id": plan_id,
            "trainer_id": trainer_id,
            "start_date": start_date,
            "end_date": self.add_months(start_date, plan["duration_months"]),
            "status": status,
        }
        self.subscriptions.update_one({"subscription_id": subscription_id}, {"$set": updates})
        print("Subscription updated successfully.")

    def delete_subscription(self) -> None:
        subscription_id = self.prompt_int("Subscription ID to delete: ", minimum=1)
        subscription = self.get_required_document(
            self.subscriptions,
            "subscription_id",
            subscription_id,
            "Subscription",
        )

        if not self.confirm(
            f"Delete subscription {subscription['subscription_id']} and all related payments? (y/n): "
        ):
            print("Deletion cancelled.")
            return

        self.payments.delete_many({"subscription_id": subscription_id})
        self.subscriptions.delete_one({"subscription_id": subscription_id})
        print("Subscription deleted successfully.")

    def schedule_class(self) -> None:
        self.ensure_documents(self.trainers, "Add at least one trainer first.")

        trainer_id = self.prompt_int("Trainer ID: ", minimum=1)
        self.get_required_document(self.trainers, "trainer_id", trainer_id, "Trainer")

        class_doc = {
            "class_id": self.next_id("workout_classes"),
            "class_name": self.prompt_non_empty("Class name: "),
            "trainer_id": trainer_id,
            "class_date": self.prompt_date("Class date (YYYY-MM-DD): "),
            "start_time": self.prompt_time("Start time (HH:MM): "),
            "capacity": self.prompt_int("Capacity: ", minimum=1),
            "room_no": self.prompt_non_empty("Room number: "),
        }
        self.workout_classes.insert_one(class_doc)
        print("Workout class scheduled successfully.")

    def view_classes(self) -> None:
        classes = list(self.workout_classes.find({}, {"_id": 0}).sort([("class_date", ASCENDING), ("start_time", ASCENDING)]))
        if not classes:
            print("No records found.")
            return

        trainer_lookup = self.build_lookup(self.trainers, "trainer_id", "full_name")
        rows = []
        for workout_class in classes:
            rows.append(
                {
                    "class_id": workout_class["class_id"],
                    "class_name": workout_class["class_name"],
                    "trainer": trainer_lookup.get(workout_class["trainer_id"], "Unknown"),
                    "class_date": workout_class["class_date"],
                    "start_time": workout_class["start_time"],
                    "capacity": workout_class["capacity"],
                    "room_no": workout_class["room_no"],
                }
            )

        self.print_rows(rows)

    def edit_class(self) -> None:
        class_id = self.prompt_int("Class ID to edit: ", minimum=1)
        workout_class = self.get_required_document(self.workout_classes, "class_id", class_id, "Workout class")

        trainer_id = self.prompt_int(
            f"Trainer ID [{workout_class['trainer_id']}]: ",
            minimum=1,
            default=workout_class["trainer_id"],
        )
        self.get_required_document(self.trainers, "trainer_id", trainer_id, "Trainer")

        capacity = self.prompt_int(
            f"Capacity [{workout_class['capacity']}]: ",
            minimum=1,
            default=workout_class["capacity"],
        )
        booked_count = self.count_booked_members(class_id)
        if capacity < booked_count:
            raise ValueError(f"Capacity cannot be below the current booked count of {booked_count}.")

        updates = {
            "class_name": self.prompt_non_empty(
                f"Class name [{workout_class['class_name']}]: ",
                default=workout_class["class_name"],
            ),
            "trainer_id": trainer_id,
            "class_date": self.prompt_date(
                f"Class date [{workout_class['class_date']}] (YYYY-MM-DD): ",
                default=workout_class["class_date"],
            ),
            "start_time": self.prompt_time(
                f"Start time [{workout_class['start_time']}] (HH:MM): ",
                default=workout_class["start_time"],
            ),
            "capacity": capacity,
            "room_no": self.prompt_non_empty(
                f"Room number [{workout_class['room_no']}]: ",
                default=workout_class["room_no"],
            ),
        }
        self.workout_classes.update_one({"class_id": class_id}, {"$set": updates})
        print("Workout class updated successfully.")

    def delete_class(self) -> None:
        class_id = self.prompt_int("Class ID to delete: ", minimum=1)
        workout_class = self.get_required_document(self.workout_classes, "class_id", class_id, "Workout class")

        if not self.confirm(
            f"Delete class {workout_class['class_name']} and all related bookings? (y/n): "
        ):
            print("Deletion cancelled.")
            return

        self.class_bookings.delete_many({"class_id": class_id})
        self.workout_classes.delete_one({"class_id": class_id})
        print("Workout class deleted successfully.")

    def book_class(self) -> None:
        self.ensure_documents(self.members, "Add at least one member first.")
        self.ensure_documents(self.workout_classes, "Schedule at least one class first.")

        class_id = self.prompt_int("Class ID: ", minimum=1)
        member_id = self.prompt_int("Member ID: ", minimum=1)

        self.get_required_document(self.members, "member_id", member_id, "Member")
        workout_class = self.get_required_document(self.workout_classes, "class_id", class_id, "Workout class")

        if self.count_booked_members(class_id) >= workout_class["capacity"]:
            raise ValueError("Class is already full.")

        booking_doc = {
            "booking_id": self.next_id("class_bookings"),
            "class_id": class_id,
            "member_id": member_id,
            "booking_date": self.prompt_date("Booking date (YYYY-MM-DD, blank for today): ", allow_blank=True),
            "status": self.prompt_status("Booking status [Booked/Cancelled/Completed] (blank for Booked): ", default="Booked", booking=True),
        }
        self.class_bookings.insert_one(booking_doc)
        print("Class booked successfully.")

    def view_class_bookings(self) -> None:
        bookings = list(self.class_bookings.find({}, {"_id": 0}).sort("booking_id", ASCENDING))
        if not bookings:
            print("No records found.")
            return

        member_lookup = self.build_lookup(self.members, "member_id", "full_name")
        class_lookup = self.build_lookup(self.workout_classes, "class_id", "class_name")
        class_date_lookup = self.build_lookup(self.workout_classes, "class_id", "class_date")

        rows = []
        for booking in bookings:
            rows.append(
                {
                    "booking_id": booking["booking_id"],
                    "class_name": class_lookup.get(booking["class_id"], "Unknown"),
                    "class_date": class_date_lookup.get(booking["class_id"], "-"),
                    "member": member_lookup.get(booking["member_id"], "Unknown"),
                    "booking_date": booking["booking_date"],
                    "status": booking["status"],
                }
            )

        self.print_rows(rows)

    def edit_booking(self) -> None:
        booking_id = self.prompt_int("Booking ID to edit: ", minimum=1)
        booking = self.get_required_document(self.class_bookings, "booking_id", booking_id, "Booking")

        class_id = self.prompt_int(f"Class ID [{booking['class_id']}]: ", minimum=1, default=booking["class_id"])
        member_id = self.prompt_int(f"Member ID [{booking['member_id']}]: ", minimum=1, default=booking["member_id"])
        self.get_required_document(self.workout_classes, "class_id", class_id, "Workout class")
        self.get_required_document(self.members, "member_id", member_id, "Member")

        status = self.prompt_status(
            f"Booking status [{booking['status']}] (Booked/Cancelled/Completed): ",
            default=booking["status"],
            booking=True,
        )

        if status == "Booked":
            booked_count = self.count_booked_members(class_id, exclude_booking_id=booking_id)
            class_doc = self.get_required_document(self.workout_classes, "class_id", class_id, "Workout class")
            if booked_count >= class_doc["capacity"]:
                raise ValueError("Class is already full for a booked status.")

        updates = {
            "class_id": class_id,
            "member_id": member_id,
            "booking_date": self.prompt_date(
                f"Booking date [{booking['booking_date']}] (YYYY-MM-DD): ",
                default=booking["booking_date"],
            ),
            "status": status,
        }
        self.class_bookings.update_one({"booking_id": booking_id}, {"$set": updates})
        print("Booking updated successfully.")

    def delete_booking(self) -> None:
        booking_id = self.prompt_int("Booking ID to delete: ", minimum=1)
        self.get_required_document(self.class_bookings, "booking_id", booking_id, "Booking")

        if not self.confirm(f"Delete booking {booking_id}? (y/n): "):
            print("Deletion cancelled.")
            return

        self.class_bookings.delete_one({"booking_id": booking_id})
        print("Booking deleted successfully.")

    def record_payment(self) -> None:
        self.ensure_documents(self.subscriptions, "Create at least one subscription first.")

        subscription_id = self.prompt_int("Subscription ID: ", minimum=1)
        self.get_required_document(self.subscriptions, "subscription_id", subscription_id, "Subscription")

        payment_doc = {
            "payment_id": self.next_id("payments"),
            "subscription_id": subscription_id,
            "amount": self.prompt_float("Amount paid: ", minimum=0),
            "payment_date": self.prompt_date("Payment date (YYYY-MM-DD, blank for today): ", allow_blank=True),
            "payment_mode": self.prompt_non_empty("Payment mode: "),
            "remarks": self.prompt_optional_text("Remarks (optional): "),
        }
        self.payments.insert_one(payment_doc)
        print("Payment recorded successfully.")

    def view_payments(self) -> None:
        payments = list(self.payments.find({}, {"_id": 0}).sort([("payment_date", -1), ("payment_id", -1)]))
        if not payments:
            print("No records found.")
            return

        subscriptions = {
            doc["subscription_id"]: doc
            for doc in self.subscriptions.find({}, {"_id": 0, "subscription_id": 1, "member_id": 1, "plan_id": 1})
        }
        member_lookup = self.build_lookup(self.members, "member_id", "full_name")
        plan_lookup = self.build_lookup(self.membership_plans, "plan_id", "plan_name")

        rows = []
        for payment in payments:
            subscription = subscriptions.get(payment["subscription_id"], {})
            rows.append(
                {
                    "payment_id": payment["payment_id"],
                    "member": member_lookup.get(subscription.get("member_id"), "Unknown"),
                    "plan_name": plan_lookup.get(subscription.get("plan_id"), "Unknown"),
                    "amount": payment["amount"],
                    "payment_date": payment["payment_date"],
                    "payment_mode": payment["payment_mode"],
                    "remarks": payment.get("remarks") or "-",
                }
            )

        self.print_rows(rows)

    def edit_payment(self) -> None:
        payment_id = self.prompt_int("Payment ID to edit: ", minimum=1)
        payment = self.get_required_document(self.payments, "payment_id", payment_id, "Payment")

        subscription_id = self.prompt_int(
            f"Subscription ID [{payment['subscription_id']}]: ",
            minimum=1,
            default=payment["subscription_id"],
        )
        self.get_required_document(self.subscriptions, "subscription_id", subscription_id, "Subscription")

        updates = {
            "subscription_id": subscription_id,
            "amount": self.prompt_float(f"Amount paid [{payment['amount']}]: ", minimum=0, default=payment["amount"]),
            "payment_date": self.prompt_date(
                f"Payment date [{payment['payment_date']}] (YYYY-MM-DD): ",
                default=payment["payment_date"],
            ),
            "payment_mode": self.prompt_non_empty(
                f"Payment mode [{payment['payment_mode']}]: ",
                default=payment["payment_mode"],
            ),
            "remarks": self.prompt_optional_text(
                f"Remarks [{payment.get('remarks') or '-'}] (blank to keep, 0 to clear): ",
                default=payment.get("remarks"),
                allow_clear=True,
            ),
        }
        self.payments.update_one({"payment_id": payment_id}, {"$set": updates})
        print("Payment updated successfully.")

    def delete_payment(self) -> None:
        payment_id = self.prompt_int("Payment ID to delete: ", minimum=1)
        self.get_required_document(self.payments, "payment_id", payment_id, "Payment")

        if not self.confirm(f"Delete payment {payment_id}? (y/n): "):
            print("Deletion cancelled.")
            return

        self.payments.delete_one({"payment_id": payment_id})
        print("Payment deleted successfully.")

    def seed_sample_data(self) -> None:
        if any(
            collection.count_documents({}) > 0
            for collection in (self.members, self.trainers, self.membership_plans)
        ):
            print("Sample data was not added because the database already contains records.")
            return

        trainers = [
            {
                "trainer_id": 1,
                "full_name": "Arjun Menon",
                "specialty": "Strength Training",
                "phone": "9000000001",
                "experience_years": 5,
                "salary": 32000,
            },
            {
                "trainer_id": 2,
                "full_name": "Meera Nair",
                "specialty": "Yoga",
                "phone": "9000000002",
                "experience_years": 4,
                "salary": 30000,
            },
            {
                "trainer_id": 3,
                "full_name": "Sana Joseph",
                "specialty": "Cardio Fitness",
                "phone": "9000000003",
                "experience_years": 6,
                "salary": 35000,
            },
        ]
        plans = [
            {
                "plan_id": 1,
                "plan_name": "Starter",
                "duration_months": 1,
                "fee": 1500,
                "access_level": "Gym Floor",
            },
            {
                "plan_id": 2,
                "plan_name": "Standard",
                "duration_months": 3,
                "fee": 4000,
                "access_level": "Gym + Group Classes",
            },
            {
                "plan_id": 3,
                "plan_name": "Premium",
                "duration_months": 6,
                "fee": 7500,
                "access_level": "All Access + Trainer Support",
            },
        ]
        members = [
            {
                "member_id": 1,
                "full_name": "Akhil Thomas",
                "phone": "9100000001",
                "email": "akhil@example.com",
                "gender": "Male",
                "join_date": "2026-03-01",
            },
            {
                "member_id": 2,
                "full_name": "Diya Paul",
                "phone": "9100000002",
                "email": "diya@example.com",
                "gender": "Female",
                "join_date": "2026-03-05",
            },
            {
                "member_id": 3,
                "full_name": "Nivin Roy",
                "phone": "9100000003",
                "email": "nivin@example.com",
                "gender": "Male",
                "join_date": "2026-03-10",
            },
        ]
        subscriptions = [
            {
                "subscription_id": 1,
                "member_id": 1,
                "plan_id": 2,
                "trainer_id": 1,
                "start_date": "2026-03-01",
                "end_date": "2026-06-01",
                "status": "Active",
            },
            {
                "subscription_id": 2,
                "member_id": 2,
                "plan_id": 3,
                "trainer_id": 2,
                "start_date": "2026-03-05",
                "end_date": "2026-09-05",
                "status": "Active",
            },
            {
                "subscription_id": 3,
                "member_id": 3,
                "plan_id": 1,
                "trainer_id": None,
                "start_date": "2026-03-10",
                "end_date": "2026-04-10",
                "status": "Active",
            },
        ]
        workout_classes = [
            {
                "class_id": 1,
                "class_name": "Morning Yoga",
                "trainer_id": 2,
                "class_date": "2026-03-26",
                "start_time": "07:00",
                "capacity": 20,
                "room_no": "Studio A",
            },
            {
                "class_id": 2,
                "class_name": "HIIT Blast",
                "trainer_id": 3,
                "class_date": "2026-03-26",
                "start_time": "18:00",
                "capacity": 15,
                "room_no": "Studio B",
            },
        ]
        bookings = [
            {
                "booking_id": 1,
                "class_id": 1,
                "member_id": 2,
                "booking_date": "2026-03-25",
                "status": "Booked",
            },
            {
                "booking_id": 2,
                "class_id": 2,
                "member_id": 1,
                "booking_date": "2026-03-25",
                "status": "Booked",
            },
        ]
        payments = [
            {
                "payment_id": 1,
                "subscription_id": 1,
                "amount": 4000,
                "payment_date": "2026-03-01",
                "payment_mode": "UPI",
                "remarks": "Quarterly membership",
            },
            {
                "payment_id": 2,
                "subscription_id": 2,
                "amount": 7500,
                "payment_date": "2026-03-05",
                "payment_mode": "Card",
                "remarks": "Premium plan payment",
            },
        ]

        self.trainers.insert_many(trainers)
        self.membership_plans.insert_many(plans)
        self.members.insert_many(members)
        self.subscriptions.insert_many(subscriptions)
        self.workout_classes.insert_many(workout_classes)
        self.class_bookings.insert_many(bookings)
        self.payments.insert_many(payments)

        self.set_counter_floor("trainers", 3)
        self.set_counter_floor("membership_plans", 3)
        self.set_counter_floor("members", 3)
        self.set_counter_floor("subscriptions", 3)
        self.set_counter_floor("workout_classes", 2)
        self.set_counter_floor("class_bookings", 2)
        self.set_counter_floor("payments", 2)
        print("Sample data added successfully.")

    def build_lookup(self, collection, key_field: str, value_field: str) -> dict:
        lookup = {}
        for document in collection.find({}, {"_id": 0, key_field: 1, value_field: 1}):
            lookup[document[key_field]] = document.get(value_field)
        return lookup

    def get_latest_subscription_map(self) -> dict:
        latest = {}
        for subscription in self.subscriptions.find({}, {"_id": 0}).sort("subscription_id", ASCENDING):
            latest[subscription["member_id"]] = subscription
        return latest

    def ensure_documents(self, collection, message: str) -> None:
        if collection.count_documents({}) == 0:
            raise ValueError(message)

    def has_documents(self, collection) -> bool:
        return collection.count_documents({}) > 0

    def next_id(self, counter_name: str) -> int:
        counter = self.counters.find_one_and_update(
            {"_id": counter_name},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return counter["seq"]

    def set_counter_floor(self, counter_name: str, value: int) -> None:
        self.counters.update_one({"_id": counter_name}, {"$max": {"seq": value}}, upsert=True)

    @staticmethod
    def prompt_non_empty(message: str, default: str | None = None) -> str:
        while True:
            value = input(message).strip()
            if value:
                return value
            if default is not None:
                return default
            print("Value cannot be empty.")

    @staticmethod
    def prompt_optional_text(message: str, default: str | None = None, allow_clear: bool = False) -> str | None:
        value = input(message).strip()
        if not value:
            return default
        if allow_clear and value == "0":
            return None
        return value

    @staticmethod
    def prompt_int(
        message: str,
        minimum: int | None = None,
        default: int | None = None,
        allow_none: bool = False,
    ) -> int | None:
        while True:
            value = input(message).strip()
            if not value:
                if default is not None:
                    return default
                if allow_none:
                    return None
            try:
                number = int(value)
                if minimum is not None and number < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue
                return number
            except ValueError:
                print("Enter a valid integer.")

    @staticmethod
    def prompt_float(
        message: str,
        minimum: float | None = None,
        default: float | None = None,
    ) -> float:
        while True:
            value = input(message).strip()
            if not value and default is not None:
                return default
            try:
                number = float(value)
                if minimum is not None and number < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue
                return number
            except ValueError:
                print("Enter a valid number.")

    @staticmethod
    def prompt_date(message: str, allow_blank: bool = False, default: str | None = None) -> str:
        while True:
            value = input(message).strip()
            if not value:
                if default is not None:
                    return default
                if allow_blank:
                    return str(date.today())
            try:
                return str(datetime.strptime(value, "%Y-%m-%d").date())
            except ValueError:
                print("Enter date in YYYY-MM-DD format.")

    @staticmethod
    def prompt_time(message: str, default: str | None = None) -> str:
        while True:
            value = input(message).strip()
            if not value and default is not None:
                return default
            try:
                return datetime.strptime(value, "%H:%M").strftime("%H:%M")
            except ValueError:
                print("Enter time in HH:MM format.")

    @staticmethod
    def prompt_status(message: str, default: str | None = None, booking: bool = False) -> str:
        allowed = {"Booked", "Cancelled", "Completed"} if booking else {"Active", "Expired", "Paused"}
        while True:
            value = input(message).strip()
            if not value and default is not None:
                return default
            normalized = value.title()
            if normalized in allowed:
                return normalized
            print(f"Allowed values are: {', '.join(sorted(allowed))}.")

    @staticmethod
    def confirm(message: str) -> bool:
        return input(message).strip().lower() in {"y", "yes"}

    def prompt_optional_reference(
        self,
        collection,
        key_field: str,
        prompt: str,
        default: int | None = None,
        allow_remove: bool = False,
    ) -> int | None:
        while True:
            value = input(prompt).strip()
            if not value:
                return default
            if allow_remove and value == "0":
                return None
            try:
                reference_id = int(value)
            except ValueError:
                print("Enter a valid integer ID.")
                continue

            if collection.find_one({key_field: reference_id}, {"_id": 1}):
                return reference_id

            print("The selected ID does not exist.")

    def get_required_document(self, collection, key_field: str, key_value: int, entity_name: str) -> dict:
        document = collection.find_one({key_field: key_value}, {"_id": 0})
        if not document:
            raise ValueError(f"{entity_name} ID does not exist.")
        return document

    def select_membership_plan(self, default: int | None = None) -> int:
        print("\nAvailable membership plans:")
        plans = list(self.membership_plans.find({}, {"_id": 0}).sort("plan_id", ASCENDING))
        self.print_rows(plans)

        prompt = "Select membership plan code (plan_id): " if default is None else f"Select membership plan code (plan_id) [{default}]: "
        plan_id = self.prompt_int(prompt, minimum=1, default=default)
        self.get_required_document(self.membership_plans, "plan_id", plan_id, "Membership plan")
        return plan_id

    def count_booked_members(self, class_id: int, exclude_booking_id: int | None = None) -> int:
        query = {"class_id": class_id, "status": "Booked"}
        if exclude_booking_id is not None:
            query["booking_id"] = {"$ne": exclude_booking_id}
        return self.class_bookings.count_documents(query)

    @staticmethod
    def add_months(start_date: str, months: int) -> str:
        original = datetime.strptime(start_date, "%Y-%m-%d").date()
        month = original.month - 1 + months
        year = original.year + month // 12
        month = month % 12 + 1
        days_in_month = [
            31,
            29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
            31,
            30,
            31,
            30,
            31,
            31,
            30,
            31,
            30,
            31,
        ]
        day = min(original.day, days_in_month[month - 1])
        return str(date(year, month, day))

    @staticmethod
    def print_rows(rows: list[dict]) -> None:
        if not rows:
            print("No records found.")
            return

        headers = list(rows[0].keys())
        widths = []
        for header in headers:
            max_width = len(header)
            for row in rows:
                max_width = max(max_width, len(str(row.get(header, "-"))))
            widths.append(max_width)

        header_line = " | ".join(header.ljust(widths[index]) for index, header in enumerate(headers))
        separator = "-+-".join("-" * widths[index] for index in range(len(headers)))
        print(header_line)
        print(separator)

        for row in rows:
            print(
                " | ".join(
                    str(row.get(header, "-")).ljust(widths[index])
                    for index, header in enumerate(headers)
                )
            )


if __name__ == "__main__":
    try:
        app = FitnessCenterManagementSystem()
        app.run()
    except RuntimeError as exc:
        print(exc)
