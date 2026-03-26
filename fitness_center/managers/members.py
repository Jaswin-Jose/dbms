"""CRUD operations for gym members."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class MemberManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        self.db.ensure_documents(
            self.db.membership_plans, "Add at least one membership plan first."
        )

        full_name = helpers.prompt_non_empty("Member name: ")
        phone = helpers.prompt_non_empty("Phone: ")
        email = helpers.prompt_non_empty("Email: ")
        gender = helpers.prompt_non_empty("Gender: ")
        join_date = helpers.prompt_date(
            "Join date (YYYY-MM-DD, blank for today): ", allow_blank=True
        )
        plan_id = self.db.select_membership_plan()

        trainer_id = None
        if self.db.has_documents(self.db.trainers):
            trainer_id = self.db.prompt_optional_reference(
                collection=self.db.trainers,
                key_field="trainer_id",
                prompt="Trainer ID for this member (optional, blank to skip): ",
            )

        plan = self.db.get_required_document(
            self.db.membership_plans, "plan_id", plan_id, "Membership plan"
        )
        member_id = self.db.next_id("members")
        subscription_id = self.db.next_id("subscriptions")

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
            "end_date": helpers.add_months(join_date, plan["duration_months"]),
            "status": "Active",
        }

        self.db.members.insert_one(member_doc)
        try:
            self.db.subscriptions.insert_one(subscription_doc)
        except Exception:
            self.db.members.delete_one({"member_id": member_id})
            raise

        print(f"Member added successfully with the {plan['plan_name']} plan.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        members = list(
            self.db.members.find({}, {"_id": 0}).sort("member_id", ASCENDING)
        )
        if not members:
            print("No records found.")
            return

        plans = self.db.build_lookup(self.db.membership_plans, "plan_id", "plan_name")
        latest_subscriptions = self.db.get_latest_subscription_map()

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

        helpers.print_rows(rows)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        member_id = helpers.prompt_int("Member ID to edit: ", minimum=1)
        member = self.db.get_required_document(
            self.db.members, "member_id", member_id, "Member"
        )

        updates = {
            "full_name": helpers.prompt_non_empty(
                f"Member name [{member['full_name']}]: ", default=member["full_name"]
            ),
            "phone": helpers.prompt_non_empty(
                f"Phone [{member['phone']}]: ", default=member["phone"]
            ),
            "email": helpers.prompt_non_empty(
                f"Email [{member['email']}]: ", default=member["email"]
            ),
            "gender": helpers.prompt_non_empty(
                f"Gender [{member['gender']}]: ", default=member["gender"]
            ),
            "join_date": helpers.prompt_date(
                f"Join date [{member['join_date']}] (YYYY-MM-DD): ",
                default=member["join_date"],
            ),
        }
        self.db.members.update_one({"member_id": member_id}, {"$set": updates})

        latest_subscription = self.db.subscriptions.find_one(
            {"member_id": member_id},
            {"_id": 0},
            sort=[("subscription_id", -1)],
        )
        if latest_subscription and helpers.confirm(
            "Change the member's current membership plan/trainer as well? (y/n): "
        ):
            plan_id = self.db.select_membership_plan(
                default=latest_subscription["plan_id"]
            )
            trainer_id = latest_subscription.get("trainer_id")

            if self.db.has_documents(self.db.trainers):
                current_trainer = trainer_id if trainer_id is not None else "None"
                trainer_id = self.db.prompt_optional_reference(
                    collection=self.db.trainers,
                    key_field="trainer_id",
                    prompt=f"Trainer ID [{current_trainer}] (blank to keep, 0 to remove): ",
                    default=trainer_id,
                    allow_remove=True,
                )

            plan = self.db.get_required_document(
                self.db.membership_plans, "plan_id", plan_id, "Membership plan"
            )
            start_date = latest_subscription.get("start_date", updates["join_date"])
            self.db.subscriptions.update_one(
                {"subscription_id": latest_subscription["subscription_id"]},
                {
                    "$set": {
                        "plan_id": plan_id,
                        "trainer_id": trainer_id,
                        "end_date": helpers.add_months(
                            start_date, plan["duration_months"]
                        ),
                    }
                },
            )

        print("Member updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        member_id = helpers.prompt_int("Member ID to delete: ", minimum=1)
        member = self.db.get_required_document(
            self.db.members, "member_id", member_id, "Member"
        )

        if not helpers.confirm(
            f"Delete member {member['full_name']} and all related subscriptions, bookings, and payments? (y/n): "
        ):
            print("Deletion cancelled.")
            return

        subscription_ids = [
            doc["subscription_id"]
            for doc in self.db.subscriptions.find(
                {"member_id": member_id}, {"_id": 0, "subscription_id": 1}
            )
        ]

        if subscription_ids:
            self.db.payments.delete_many(
                {"subscription_id": {"$in": subscription_ids}}
            )
            self.db.subscriptions.delete_many({"member_id": member_id})

        self.db.class_bookings.delete_many({"member_id": member_id})
        self.db.members.delete_one({"member_id": member_id})
        print("Member deleted successfully.")
