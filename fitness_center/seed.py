"""Populate the database with demo records for quick testing."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .database import Database


def seed_sample_data(db: Database) -> None:
    """Insert sample trainers, plans, members, subscriptions, classes,
    bookings, and payments.  Skips if data already exists."""

    if any(
        collection.count_documents({}) > 0
        for collection in (db.members, db.trainers, db.membership_plans)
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

    db.trainers.insert_many(trainers)
    db.membership_plans.insert_many(plans)
    db.members.insert_many(members)
    db.subscriptions.insert_many(subscriptions)
    db.workout_classes.insert_many(workout_classes)
    db.class_bookings.insert_many(bookings)
    db.payments.insert_many(payments)

    db.set_counter_floor("trainers", 3)
    db.set_counter_floor("membership_plans", 3)
    db.set_counter_floor("members", 3)
    db.set_counter_floor("subscriptions", 3)
    db.set_counter_floor("workout_classes", 2)
    db.set_counter_floor("class_bookings", 2)
    db.set_counter_floor("payments", 2)
    print("Sample data added successfully.")
