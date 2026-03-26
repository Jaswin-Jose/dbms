"""CRUD operations for payments."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class PaymentManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        self.db.ensure_documents(
            self.db.subscriptions, "Create at least one subscription first."
        )

        subscription_id = helpers.prompt_int("Subscription ID: ", minimum=1)
        self.db.get_required_document(
            self.db.subscriptions,
            "subscription_id",
            subscription_id,
            "Subscription",
        )

        payment_doc = {
            "payment_id": self.db.next_id("payments"),
            "subscription_id": subscription_id,
            "amount": helpers.prompt_float("Amount paid: ", minimum=0),
            "payment_date": helpers.prompt_date(
                "Payment date (YYYY-MM-DD, blank for today): ", allow_blank=True
            ),
            "payment_mode": helpers.prompt_non_empty("Payment mode: "),
            "remarks": helpers.prompt_optional_text("Remarks (optional): "),
        }
        self.db.payments.insert_one(payment_doc)
        print("Payment recorded successfully.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        payments = list(
            self.db.payments.find({}, {"_id": 0}).sort(
                [("payment_date", -1), ("payment_id", -1)]
            )
        )
        if not payments:
            print("No records found.")
            return

        subscriptions = {
            doc["subscription_id"]: doc
            for doc in self.db.subscriptions.find(
                {},
                {"_id": 0, "subscription_id": 1, "member_id": 1, "plan_id": 1},
            )
        }
        member_lookup = self.db.build_lookup(
            self.db.members, "member_id", "full_name"
        )
        plan_lookup = self.db.build_lookup(
            self.db.membership_plans, "plan_id", "plan_name"
        )

        rows = []
        for payment in payments:
            subscription = subscriptions.get(payment["subscription_id"], {})
            rows.append(
                {
                    "payment_id": payment["payment_id"],
                    "member": member_lookup.get(
                        subscription.get("member_id"), "Unknown"
                    ),
                    "plan_name": plan_lookup.get(
                        subscription.get("plan_id"), "Unknown"
                    ),
                    "amount": payment["amount"],
                    "payment_date": payment["payment_date"],
                    "payment_mode": payment["payment_mode"],
                    "remarks": payment.get("remarks") or "-",
                }
            )

        helpers.print_rows(rows)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        payment_id = helpers.prompt_int("Payment ID to edit: ", minimum=1)
        payment = self.db.get_required_document(
            self.db.payments, "payment_id", payment_id, "Payment"
        )

        subscription_id = helpers.prompt_int(
            f"Subscription ID [{payment['subscription_id']}]: ",
            minimum=1,
            default=payment["subscription_id"],
        )
        self.db.get_required_document(
            self.db.subscriptions,
            "subscription_id",
            subscription_id,
            "Subscription",
        )

        updates = {
            "subscription_id": subscription_id,
            "amount": helpers.prompt_float(
                f"Amount paid [{payment['amount']}]: ",
                minimum=0,
                default=payment["amount"],
            ),
            "payment_date": helpers.prompt_date(
                f"Payment date [{payment['payment_date']}] (YYYY-MM-DD): ",
                default=payment["payment_date"],
            ),
            "payment_mode": helpers.prompt_non_empty(
                f"Payment mode [{payment['payment_mode']}]: ",
                default=payment["payment_mode"],
            ),
            "remarks": helpers.prompt_optional_text(
                f"Remarks [{payment.get('remarks') or '-'}] (blank to keep, 0 to clear): ",
                default=payment.get("remarks"),
                allow_clear=True,
            ),
        }
        self.db.payments.update_one({"payment_id": payment_id}, {"$set": updates})
        print("Payment updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        payment_id = helpers.prompt_int("Payment ID to delete: ", minimum=1)
        self.db.get_required_document(
            self.db.payments, "payment_id", payment_id, "Payment"
        )

        if not helpers.confirm(f"Delete payment {payment_id}? (y/n): "):
            print("Deletion cancelled.")
            return

        self.db.payments.delete_one({"payment_id": payment_id})
        print("Payment deleted successfully.")
