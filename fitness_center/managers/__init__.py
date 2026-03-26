"""Manager sub-package — one module per entity."""

from .members import MemberManager
from .trainers import TrainerManager
from .plans import PlanManager
from .subscriptions import SubscriptionManager
from .classes import ClassManager
from .bookings import BookingManager
from .payments import PaymentManager

__all__ = [
    "MemberManager",
    "TrainerManager",
    "PlanManager",
    "SubscriptionManager",
    "ClassManager",
    "BookingManager",
    "PaymentManager",
]
