"""CRUD operations for membership plans."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class PlanManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        plan_doc = {
            "plan_id": self.db.next_id("membership_plans"),
            "plan_name": helpers.prompt_non_empty("Plan name: "),
            "duration_months": helpers.prompt_int("Duration in months: ", minimum=1),
            "fee": helpers.prompt_float("Fee: ", minimum=0),
            "access_level": helpers.prompt_non_empty("Access level: "),
        }
        self.db.membership_plans.insert_one(plan_doc)
        print("Membership plan added successfully.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        plans = list(
            self.db.membership_plans.find({}, {"_id": 0}).sort("plan_id", ASCENDING)
        )
        helpers.print_rows(plans)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        plan_id = helpers.prompt_int("Plan ID to edit: ", minimum=1)
        plan = self.db.get_required_document(
            self.db.membership_plans, "plan_id", plan_id, "Membership plan"
        )

        updates = {
            "plan_name": helpers.prompt_non_empty(
                f"Plan name [{plan['plan_name']}]: ", default=plan["plan_name"]
            ),
            "duration_months": helpers.prompt_int(
                f"Duration in months [{plan['duration_months']}]: ",
                minimum=1,
                default=plan["duration_months"],
            ),
            "fee": helpers.prompt_float(
                f"Fee [{plan['fee']}]: ", minimum=0, default=plan["fee"]
            ),
            "access_level": helpers.prompt_non_empty(
                f"Access level [{plan['access_level']}]: ",
                default=plan["access_level"],
            ),
        }
        self.db.membership_plans.update_one({"plan_id": plan_id}, {"$set": updates})
        print("Membership plan updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        plan_id = helpers.prompt_int("Plan ID to delete: ", minimum=1)
        plan = self.db.get_required_document(
            self.db.membership_plans, "plan_id", plan_id, "Membership plan"
        )

        if not helpers.confirm(
            f"Delete plan {plan['plan_name']}? Related subscriptions and their "
            "payments will also be deleted. (y/n): "
        ):
            print("Deletion cancelled.")
            return

        subscription_ids = [
            doc["subscription_id"]
            for doc in self.db.subscriptions.find(
                {"plan_id": plan_id}, {"_id": 0, "subscription_id": 1}
            )
        ]
        if subscription_ids:
            self.db.payments.delete_many(
                {"subscription_id": {"$in": subscription_ids}}
            )
            self.db.subscriptions.delete_many({"plan_id": plan_id})

        self.db.membership_plans.delete_one({"plan_id": plan_id})
        print("Membership plan deleted successfully.")
