"""Database wrapper: collection references, indexes, and shared query helpers."""

from pymongo import ASCENDING, MongoClient, ReturnDocument

from .config import DEFAULT_DB_NAME, create_client
from . import helpers


class Database:
    """Thin layer over PyMongo that owns every collection reference."""

    def __init__(
        self,
        client: MongoClient | None = None,
        db_name: str = DEFAULT_DB_NAME,
    ):
        self.client = client or create_client()
        self.db = self.client[db_name]

        # collection handles
        self.counters = self.db["counters"]
        self.members = self.db["members"]
        self.trainers = self.db["trainers"]
        self.membership_plans = self.db["membership_plans"]
        self.subscriptions = self.db["subscriptions"]
        self.workout_classes = self.db["workout_classes"]
        self.class_bookings = self.db["class_bookings"]
        self.payments = self.db["payments"]

        self._initialize_indexes()

    # ── indexes ──────────────────────────────────────────────────────────────

    def _initialize_indexes(self) -> None:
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
        self.class_bookings.create_index(
            [("class_id", ASCENDING), ("member_id", ASCENDING)], unique=True
        )
        self.payments.create_index([("payment_id", ASCENDING)], unique=True)

    # ── auto-increment counters ──────────────────────────────────────────────

    def next_id(self, counter_name: str) -> int:
        counter = self.counters.find_one_and_update(
            {"_id": counter_name},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return counter["seq"]

    def set_counter_floor(self, counter_name: str, value: int) -> None:
        self.counters.update_one(
            {"_id": counter_name}, {"$max": {"seq": value}}, upsert=True
        )

    # ── generic query helpers ────────────────────────────────────────────────

    def build_lookup(self, collection, key_field: str, value_field: str) -> dict:
        lookup = {}
        for document in collection.find({}, {"_id": 0, key_field: 1, value_field: 1}):
            lookup[document[key_field]] = document.get(value_field)
        return lookup

    def get_required_document(
        self, collection, key_field: str, key_value: int, entity_name: str
    ) -> dict:
        document = collection.find_one({key_field: key_value}, {"_id": 0})
        if not document:
            raise ValueError(f"{entity_name} ID does not exist.")
        return document

    def has_documents(self, collection) -> bool:
        return collection.count_documents({}) > 0

    def ensure_documents(self, collection, message: str) -> None:
        if collection.count_documents({}) == 0:
            raise ValueError(message)

    # ── domain-specific helpers used by multiple managers ─────────────────────

    def get_latest_subscription_map(self) -> dict:
        latest: dict = {}
        for subscription in self.subscriptions.find({}, {"_id": 0}).sort(
            "subscription_id", ASCENDING
        ):
            latest[subscription["member_id"]] = subscription
        return latest

    def select_membership_plan(self, default: int | None = None) -> int:
        print("\nAvailable membership plans:")
        plans = list(
            self.membership_plans.find({}, {"_id": 0}).sort("plan_id", ASCENDING)
        )
        helpers.print_rows(plans)

        prompt = (
            "Select membership plan code (plan_id): "
            if default is None
            else f"Select membership plan code (plan_id) [{default}]: "
        )
        plan_id = helpers.prompt_int(prompt, minimum=1, default=default)
        self.get_required_document(
            self.membership_plans, "plan_id", plan_id, "Membership plan"
        )
        return plan_id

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

    def count_booked_members(
        self, class_id: int, exclude_booking_id: int | None = None
    ) -> int:
        query: dict = {"class_id": class_id, "status": "Booked"}
        if exclude_booking_id is not None:
            query["booking_id"] = {"$ne": exclude_booking_id}
        return self.class_bookings.count_documents(query)
