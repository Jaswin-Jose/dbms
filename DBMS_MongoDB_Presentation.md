# Slide 1 - Title
**DBMS Mini Project**  
**Fitness Center Management System using MongoDB**

- Course: DBMS
- Team Project Presentation
- Technology: Python + MongoDB

---

# Slide 2 - Problem Statement
A fitness center needs a simple system to manage:
- members
- trainers
- membership plans
- subscriptions
- workout classes
- class bookings
- payments

Manual management is slow, error-prone, and difficult to maintain.

---

# Slide 3 - Objective
Build a terminal-based CRUD application that:
- stores all data in MongoDB
- supports create, read, update, and delete operations
- allows plan selection at member registration
- handles related records during deletion
- is easy to run from the terminal

---

# Slide 4 - Technology Stack
- **Language:** Python
- **Database:** MongoDB
- **Library:** `pymongo`
- **Interface:** Terminal menu-driven application

---

# Slide 5 - Collections Used
The system uses 7 MongoDB collections:
1. `members`
2. `trainers`
3. `membership_plans`
4. `subscriptions`
5. `workout_classes`
6. `class_bookings`
7. `payments`

---

# Slide 6 - Collection Design
- `members` -> member personal details
- `trainers` -> trainer details and salary
- `membership_plans` -> plan name, fee, duration
- `subscriptions` -> member-plan relationship
- `workout_classes` -> scheduled classes
- `class_bookings` -> member booking records
- `payments` -> subscription payment records

---

# Slide 7 - CRUD Features
Each major entity supports:
- **Create** new records
- **Read** and display records
- **Update** existing records
- **Delete** records

Examples:
- edit member details
- change trainer salary
- change membership plan fee
- delete plans, subscriptions, or bookings

---

# Slide 8 - Important Functional Flow
### Member Registration Flow
- user enters member details
- system shows available membership plans with plan code
- user selects a plan
- subscription is created automatically

This makes joining faster and more realistic.

---

# Slide 9 - Data Integrity Handling
The system handles linked data during delete operations.

Examples:
- deleting a member removes related subscriptions, bookings, and payments
- deleting a plan removes related subscriptions and payments
- deleting a trainer removes related classes and unassigns trainer from subscriptions

---

# Slide 10 - Sample Operations Demonstrated
- add member
- edit member
- delete member
- add trainer
- update trainer salary
- add/edit/delete membership plan
- add/edit/delete subscription
- add/edit/delete class bookings and payments

---

# Slide 11 - Advantages of MongoDB Here
- flexible document model
- simple to store related fitness records
- easy to scale for future modules
- fast development for mini projects
- good fit for menu-driven application prototypes

---

# Slide 12 - Conclusion
The project successfully demonstrates:
- MongoDB-based data storage
- a menu-driven Python application
- full CRUD support
- practical DBMS concepts using a real-world fitness center example

**Thank You**
