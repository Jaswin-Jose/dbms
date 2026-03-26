"""CRUD operations for class bookings."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class BookingManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        self.db.ensure_documents(self.db.members, "Add at least one member first.")
        self.db.ensure_documents(
            self.db.workout_classes, "Schedule at least one class first."
        )

        class_id = helpers.prompt_int("Class ID: ", minimum=1)
        member_id = helpers.prompt_int("Member ID: ", minimum=1)

        self.db.get_required_document(
            self.db.members, "member_id", member_id, "Member"
        )
        workout_class = self.db.get_required_document(
            self.db.workout_classes, "class_id", class_id, "Workout class"
        )

        if self.db.count_booked_members(class_id) >= workout_class["capacity"]:
            raise ValueError("Class is already full.")

        booking_doc = {
            "booking_id": self.db.next_id("class_bookings"),
            "class_id": class_id,
            "member_id": member_id,
            "booking_date": helpers.prompt_date(
                "Booking date (YYYY-MM-DD, blank for today): ", allow_blank=True
            ),
            "status": helpers.prompt_status(
                "Booking status [Booked/Cancelled/Completed] (blank for Booked): ",
                default="Booked",
                booking=True,
            ),
        }
        self.db.class_bookings.insert_one(booking_doc)
        print("Class booked successfully.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        bookings = list(
            self.db.class_bookings.find({}, {"_id": 0}).sort(
                "booking_id", ASCENDING
            )
        )
        if not bookings:
            print("No records found.")
            return

        member_lookup = self.db.build_lookup(
            self.db.members, "member_id", "full_name"
        )
        class_lookup = self.db.build_lookup(
            self.db.workout_classes, "class_id", "class_name"
        )
        class_date_lookup = self.db.build_lookup(
            self.db.workout_classes, "class_id", "class_date"
        )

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

        helpers.print_rows(rows)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        booking_id = helpers.prompt_int("Booking ID to edit: ", minimum=1)
        booking = self.db.get_required_document(
            self.db.class_bookings, "booking_id", booking_id, "Booking"
        )

        class_id = helpers.prompt_int(
            f"Class ID [{booking['class_id']}]: ",
            minimum=1,
            default=booking["class_id"],
        )
        member_id = helpers.prompt_int(
            f"Member ID [{booking['member_id']}]: ",
            minimum=1,
            default=booking["member_id"],
        )
        self.db.get_required_document(
            self.db.workout_classes, "class_id", class_id, "Workout class"
        )
        self.db.get_required_document(
            self.db.members, "member_id", member_id, "Member"
        )

        status = helpers.prompt_status(
            f"Booking status [{booking['status']}] (Booked/Cancelled/Completed): ",
            default=booking["status"],
            booking=True,
        )

        if status == "Booked":
            booked_count = self.db.count_booked_members(
                class_id, exclude_booking_id=booking_id
            )
            class_doc = self.db.get_required_document(
                self.db.workout_classes, "class_id", class_id, "Workout class"
            )
            if booked_count >= class_doc["capacity"]:
                raise ValueError("Class is already full for a booked status.")

        updates = {
            "class_id": class_id,
            "member_id": member_id,
            "booking_date": helpers.prompt_date(
                f"Booking date [{booking['booking_date']}] (YYYY-MM-DD): ",
                default=booking["booking_date"],
            ),
            "status": status,
        }
        self.db.class_bookings.update_one(
            {"booking_id": booking_id}, {"$set": updates}
        )
        print("Booking updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        booking_id = helpers.prompt_int("Booking ID to delete: ", minimum=1)
        self.db.get_required_document(
            self.db.class_bookings, "booking_id", booking_id, "Booking"
        )

        if not helpers.confirm(f"Delete booking {booking_id}? (y/n): "):
            print("Deletion cancelled.")
            return

        self.db.class_bookings.delete_one({"booking_id": booking_id})
        print("Booking deleted successfully.")
