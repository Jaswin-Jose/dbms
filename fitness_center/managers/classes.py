"""CRUD operations for workout classes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class ClassManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        self.db.ensure_documents(self.db.trainers, "Add at least one trainer first.")

        trainer_id = helpers.prompt_int("Trainer ID: ", minimum=1)
        self.db.get_required_document(
            self.db.trainers, "trainer_id", trainer_id, "Trainer"
        )

        class_doc = {
            "class_id": self.db.next_id("workout_classes"),
            "class_name": helpers.prompt_non_empty("Class name: "),
            "trainer_id": trainer_id,
            "class_date": helpers.prompt_date("Class date (YYYY-MM-DD): "),
            "start_time": helpers.prompt_time("Start time (HH:MM): "),
            "capacity": helpers.prompt_int("Capacity: ", minimum=1),
            "room_no": helpers.prompt_non_empty("Room number: "),
        }
        self.db.workout_classes.insert_one(class_doc)
        print("Workout class scheduled successfully.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        classes = list(
            self.db.workout_classes.find({}, {"_id": 0}).sort(
                [("class_date", ASCENDING), ("start_time", ASCENDING)]
            )
        )
        if not classes:
            print("No records found.")
            return

        trainer_lookup = self.db.build_lookup(
            self.db.trainers, "trainer_id", "full_name"
        )
        rows = []
        for workout_class in classes:
            rows.append(
                {
                    "class_id": workout_class["class_id"],
                    "class_name": workout_class["class_name"],
                    "trainer": trainer_lookup.get(
                        workout_class["trainer_id"], "Unknown"
                    ),
                    "class_date": workout_class["class_date"],
                    "start_time": workout_class["start_time"],
                    "capacity": workout_class["capacity"],
                    "room_no": workout_class["room_no"],
                }
            )

        helpers.print_rows(rows)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        class_id = helpers.prompt_int("Class ID to edit: ", minimum=1)
        workout_class = self.db.get_required_document(
            self.db.workout_classes, "class_id", class_id, "Workout class"
        )

        trainer_id = helpers.prompt_int(
            f"Trainer ID [{workout_class['trainer_id']}]: ",
            minimum=1,
            default=workout_class["trainer_id"],
        )
        self.db.get_required_document(
            self.db.trainers, "trainer_id", trainer_id, "Trainer"
        )

        capacity = helpers.prompt_int(
            f"Capacity [{workout_class['capacity']}]: ",
            minimum=1,
            default=workout_class["capacity"],
        )
        booked_count = self.db.count_booked_members(class_id)
        if capacity < booked_count:
            raise ValueError(
                f"Capacity cannot be below the current booked count of {booked_count}."
            )

        updates = {
            "class_name": helpers.prompt_non_empty(
                f"Class name [{workout_class['class_name']}]: ",
                default=workout_class["class_name"],
            ),
            "trainer_id": trainer_id,
            "class_date": helpers.prompt_date(
                f"Class date [{workout_class['class_date']}] (YYYY-MM-DD): ",
                default=workout_class["class_date"],
            ),
            "start_time": helpers.prompt_time(
                f"Start time [{workout_class['start_time']}] (HH:MM): ",
                default=workout_class["start_time"],
            ),
            "capacity": capacity,
            "room_no": helpers.prompt_non_empty(
                f"Room number [{workout_class['room_no']}]: ",
                default=workout_class["room_no"],
            ),
        }
        self.db.workout_classes.update_one(
            {"class_id": class_id}, {"$set": updates}
        )
        print("Workout class updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        class_id = helpers.prompt_int("Class ID to delete: ", minimum=1)
        workout_class = self.db.get_required_document(
            self.db.workout_classes, "class_id", class_id, "Workout class"
        )

        if not helpers.confirm(
            f"Delete class {workout_class['class_name']} and all related "
            "bookings? (y/n): "
        ):
            print("Deletion cancelled.")
            return

        self.db.class_bookings.delete_many({"class_id": class_id})
        self.db.workout_classes.delete_one({"class_id": class_id})
        print("Workout class deleted successfully.")
