from enum import Enum


class UserRole(str, Enum):
    TRAVELER = "TRAVELER"
    TRIP_ORGANIZER = "TRIP_ORGANIZER"
    ADMIN = "ADMIN"


class TripStatus(str, Enum):
    PLANNING = "PLANNING"
    UPCOMING = "UPCOMING"
    ONGOING = "ONGOING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class TripPermission(str, Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    EDITOR = "EDITOR"
    VIEWER = "VIEWER"


class InvitationStatus(str, Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"


class ExpenseCategory(str, Enum):
    TRANSPORTATION = "TRANSPORTATION"
    ACCOMMODATION = "ACCOMMODATION"
    FOOD = "FOOD"
    ACTIVITIES = "ACTIVITIES"
    SHOPPING = "SHOPPING"
    TICKETS = "TICKETS"
    MISCELLANEOUS = "MISCELLANEOUS"


class NotificationType(str, Enum):
    INVITATION = "INVITATION"
    TRIP_UPDATE = "TRIP_UPDATE"
    BUDGET_ALERT = "BUDGET_ALERT"
    WEATHER_ALERT = "WEATHER_ALERT"
    REMINDER = "REMINDER"
