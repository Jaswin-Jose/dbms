"""CRUD operations for trainers."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pymongo import ASCENDING

from .. import helpers

if TYPE_CHECKING:
    from ..database import Database


class TrainerManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ── Create ───────────────────────────────────────────────────────────────

    def add(self) -> None:
        trainer_doc = {
            "trainer_id": self.db.next_id("trainers"),
            "full_name": helpers.prompt_non_empty("Trainer name: "),
            "specialty": helpers.prompt_non_empty("Specialty: "),
            "phone": helpers.prompt_non_empty("Phone: "),
            "experience_years": helpers.prompt_int("Years of experience: ", minimum=0),
            "salary": helpers.prompt_float("Monthly salary: ", minimum=0),
        }
        self.db.trainers.insert_one(trainer_doc)
        print("Trainer added successfully.")

    # ── Read ─────────────────────────────────────────────────────────────────

    def view(self) -> None:
        trainers = list(
            self.db.trainers.find({}, {"_id": 0}).sort("trainer_id", ASCENDING)
        )
        helpers.print_rows(trainers)

    # ── Update ───────────────────────────────────────────────────────────────

    def edit(self) -> None:
        trainer_id = helpers.prompt_int("Trainer ID to edit: ", minimum=1)
        trainer = self.db.get_required_document(
            self.db.trainers, "trainer_id", trainer_id, "Trainer"
        )

        updates = {
            "full_name": helpers.prompt_non_empty(
                f"Trainer name [{trainer['full_name']}]: ",
                default=trainer["full_name"],
            ),
            "specialty": helpers.prompt_non_empty(
                f"Specialty [{trainer['specialty']}]: ",
                default=trainer["specialty"],
            ),
            "phone": helpers.prompt_non_empty(
                f"Phone [{trainer['phone']}]: ", default=trainer["phone"]
            ),
            "experience_years": helpers.prompt_int(
                f"Years of experience [{trainer['experience_years']}]: ",
                minimum=0,
                default=trainer["experience_years"],
            ),
            "salary": helpers.prompt_float(
                f"Monthly salary [{trainer['salary']}]: ",
                minimum=0,
                default=trainer["salary"],
            ),
        }
        self.db.trainers.update_one({"trainer_id": trainer_id}, {"$set": updates})
        print("Trainer updated successfully.")

    # ── Delete ───────────────────────────────────────────────────────────────

    def delete(self) -> None:
        trainer_id = helpers.prompt_int("Trainer ID to delete: ", minimum=1)
        trainer = self.db.get_required_document(
            self.db.trainers, "trainer_id", trainer_id, "Trainer"
        )

        if not helpers.confirm(
            f"Delete trainer {trainer['full_name']}? Their classes will be removed "
            "and subscriptions will be unassigned. (y/n): "
        ):
            print("Deletion cancelled.")
            return

        class_ids = [
            doc["class_id"]
            for doc in self.db.workout_classes.find(
                {"trainer_id": trainer_id}, {"_id": 0, "class_id": 1}
            )
        ]
        if class_ids:
            self.db.class_bookings.delete_many({"class_id": {"$in": class_ids}})
            self.db.workout_classes.delete_many({"trainer_id": trainer_id})

        self.db.subscriptions.update_many(
            {"trainer_id": trainer_id}, {"$set": {"trainer_id": None}}
        )
        self.db.trainers.delete_one({"trainer_id": trainer_id})
        print("Trainer deleted successfully.")
