# DBMS Mini Project: Fitness Center Management System using MongoDB

This project is a terminal-based Python CRUD application built with MongoDB. It replaces the earlier SQLite version and now supports complete create, read, update, and delete operations for every main entity.

## Project Idea
Instead of a library, student, or hospital system, this project implements a Fitness Center Management System.

It manages:
- members
- trainers
- membership plans
- subscriptions
- workout classes
- class bookings
- payments

## MongoDB Collections

1. **members**  
   Stores member details.  
   `members(member_id, full_name, phone, email, gender, join_date)`

2. **trainers**  
   Stores trainer information.  
   `trainers(trainer_id, full_name, specialty, phone, experience_years, salary)`

3. **membership_plans**  
   Stores available membership plans.  
   `membership_plans(plan_id, plan_name, duration_months, fee, access_level)`

4. **subscriptions**  
   Stores member subscriptions to plans and optional trainer assignment.  
   `subscriptions(subscription_id, member_id, plan_id, trainer_id, start_date, end_date, status)`

5. **workout_classes**  
   Stores scheduled workout sessions.  
   `workout_classes(class_id, class_name, trainer_id, class_date, start_time, capacity, room_no)`

6. **class_bookings**  
   Stores member bookings for workout classes.  
   `class_bookings(booking_id, class_id, member_id, booking_date, status)`

7. **payments**  
   Stores payment records for subscriptions.  
   `payments(payment_id, subscription_id, amount, payment_date, payment_mode, remarks)`

## CRUD Features
Every major entity supports CRUD:

- Members: add, view, edit, delete
- Trainers: add, view, edit, delete
- Membership plans: add, view, edit, delete
- Subscriptions: add, view, edit, delete
- Workout classes: add, view, edit, delete
- Class bookings: add, view, edit, delete
- Payments: add, view, edit, delete

## Special Behavior
- When a member joins, the app displays available membership plans and their codes.
- The user selects a membership plan immediately.
- A subscription is automatically created for the new member.
- Trainers can be edited, including salary changes.
- Membership plans can be edited, including fee changes, or deleted completely.
- Related child records are cleaned up when required during deletions.

## Requirements
- Python 3.10+
- MongoDB running locally or remotely
- Python packages from [requirements.txt](requirements.txt)

Install packages with:

```bash
pip install -r requirements.txt
```

## MongoDB Configuration
By default, the app connects to:

```bash
mongodb://localhost:27017/
```

You can change it with:

```bash
export MONGODB_URI="your_mongodb_connection_string"
```

For demo/testing only, a mock MongoDB session can be used:

```bash
export MONGO_USE_MOCK=1
```

## How to Run

```bash
python3 fitness_center_management.py
```

## Demo Tip
- Use menu option **29** first to load sample data into MongoDB.

## Presentation
A ready presentation outline is included in [DBMS_MongoDB_Presentation.md](DBMS_MongoDB_Presentation.md).
