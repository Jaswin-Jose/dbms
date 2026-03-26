"""CRUD operations for member subscriptions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class SubscriptionManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        self.db.ensure_documents(self.db.members, "Add at least one member first.")
        self.db.ensure_documents(
            self.db.membership_plans, "Add at least one membership plan first."
        )

        member_id = helpers.prompt_int("Member ID: ", minimum=1)
        self.db.get_required_document(
            self.db.members, "member_id", member_id, "Member"
        )

        plan_id = self.db.select_membership_plan()
        trainer_id = None
        if self.db.has_documents(self.db.trainers):
            trainer_id = self.db.prompt_optional_reference(
                collection=self.db.trainers,
                key_field="trainer_id",
                prompt="Trainer ID (optional, blank to skip): ",
            )

        start_date = helpers.prompt_date(
            "Start date (YYYY-MM-DD, blank for today): ", allow_blank=True
        )
        plan = self.db.get_required_document(
            self.db.membership_plans, "plan_id", plan_id, "Membership plan"
        )

        subscription_doc = {
            "subscription_id": self.db.next_id("subscriptions"),
            "member_id": member_id,
            "plan_id": plan_id,
            "trainer_id": trainer_id,
            "start_date": start_date,
            "end_date": helpers.add_months(start_date, plan["duration_months"]),
            "status": helpers.prompt_status(
                "Status [Active/Expired/Paused] (blank for Active): ", default="Active"
            ),
        }
        self.db.subscriptions.insert_one(subscription_doc)
        print("Subscription created successfully.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        subscriptions = list(
            self.db.subscriptions.find({}, {"_id": 0}).sort(
                "subscription_id", ASCENDING
            )
        )
        if not subscriptions:
            print("No records found.")
            return

        member_lookup = self.db.build_lookup(
            self.db.members, "member_id", "full_name"
        )
        plan_lookup = self.db.build_lookup(
            self.db.membership_plans, "plan_id", "plan_name"
        )
        trainer_lookup = self.db.build_lookup(
            self.db.trainers, "trainer_id", "full_name"
        )

        rows = []
        for subscription in subscriptions:
            rows.append(
                {
                    "subscription_id": subscription["subscription_id"],
                    "member": member_lookup.get(
                        subscription["member_id"], "Unknown"
                    ),
                    "plan_name": plan_lookup.get(
                        subscription["plan_id"], "Unknown"
                    ),
                    "trainer": trainer_lookup.get(
                        subscription.get("trainer_id"), "Not assigned"
                    ),
                    "start_date": subscription["start_date"],
                    "end_date": subscription["end_date"],
                    "status": subscription["status"],
                }
            )

        helpers.print_rows(rows)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        subscription_id = helpers.prompt_int("Subscription ID to edit: ", minimum=1)
        subscription = self.db.get_required_document(
            self.db.subscriptions,
            "subscription_id",
            subscription_id,
            "Subscription",
        )

        current_member_id = subscription["member_id"]
        current_plan_id = subscription["plan_id"]
        current_trainer_id = subscription.get("trainer_id")

        member_id = helpers.prompt_int(
            f"Member ID [{current_member_id}]: ",
            minimum=1,
            default=current_member_id,
        )
        self.db.get_required_document(
            self.db.members, "member_id", member_id, "Member"
        )

        plan_id = self.db.select_membership_plan(default=current_plan_id)
        plan = self.db.get_required_document(
            self.db.membership_plans, "plan_id", plan_id, "Membership plan"
        )

        trainer_id = current_trainer_id
        if self.db.has_documents(self.db.trainers):
            trainer_label = (
                current_trainer_id if current_trainer_id is not None else "None"
            )
            trainer_id = self.db.prompt_optional_reference(
                collection=self.db.trainers,
                key_field="trainer_id",
                prompt=f"Trainer ID [{trainer_label}] (blank to keep, 0 to remove): ",
                default=current_trainer_id,
                allow_remove=True,
            )

        start_date = helpers.prompt_date(
            f"Start date [{subscription['start_date']}] (YYYY-MM-DD): ",
            default=subscription["start_date"],
        )
        status = helpers.prompt_status(
            f"Status [{subscription['status']}] (Active/Expired/Paused): ",
            default=subscription["status"],
        )

        updates = {
            "member_id": member_id,
            "plan_id": plan_id,
            "trainer_id": trainer_id,
            "start_date": start_date,
            "end_date": helpers.add_months(start_date, plan["duration_months"]),
            "status": status,
        }
        self.db.subscriptions.update_one(
            {"subscription_id": subscription_id}, {"$set": updates}
        )
        print("Subscription updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        subscription_id = helpers.prompt_int("Subscription ID to delete: ", minimum=1)
        subscription = self.db.get_required_document(
            self.db.subscriptions,
            "subscription_id",
            subscription_id,
            "Subscription",
        )

        if not helpers.confirm(
            f"Delete subscription {subscription['subscription_id']} and all "
            "related payments? (y/n): "
        ):
            print("Deletion cancelled.")
            return

        self.db.payments.delete_many({"subscription_id": subscription_id})
        self.db.subscriptions.delete_one({"subscription_id": subscription_id})
        print("Subscription deleted successfully.")
