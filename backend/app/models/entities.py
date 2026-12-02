from datetime import date, datetime, timezone
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum as SqlEnum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import (
    ExpenseCategory,
    InvitationStatus,
    NotificationType,
    TripPermission,
    TripStatus,
    UserRole,
)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    hashed_password: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[UserRole] = mapped_column(
        SqlEnum(UserRole), default=UserRole.TRAVELER, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    oauth_provider: Mapped[str | None] = mapped_column(String(50), nullable=True)

    profile: Mapped["UserProfile | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    owned_trips: Mapped[list["Trip"]] = relationship(back_populates="owner")
    trip_memberships: Mapped[list["TripMember"]] = relationship(back_populates="user")
    saved_destinations: Mapped[list["SavedDestination"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    preferred_currency: Mapped[str] = mapped_column(String(10), default="INR", nullable=False)
    preferred_travel_style: Mapped[str | None] = mapped_column(String(60), nullable=True)
    travel_interests: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    preferred_destinations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)

    user: Mapped["User"] = relationship(back_populates="profile")


class DestinationCategory(Base, TimestampMixin):
    __tablename__ = "destination_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    icon: Mapped[str] = mapped_column(String(50), default="Compass", nullable=False)

    destinations: Mapped[list["Destination"]] = relationship(back_populates="category")


class Destination(Base, TimestampMixin):
    __tablename__ = "destinations"
    __table_args__ = (
        Index("ix_destinations_country_city", "country", "city"),
        Index("ix_destinations_budget_popularity", "estimated_budget_inr", "popularity_score"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    city: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    state_or_region: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    country: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("destination_categories.id"), nullable=False
    )
    circuit_tag: Mapped[str | None] = mapped_column(String(80), index=True, nullable=True)
    short_description: Mapped[str] = mapped_column(String(400), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str] = mapped_column(String(600), nullable=False)
    gallery_urls: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    estimated_budget_inr: Mapped[int] = mapped_column(Integer, nullable=False)
    budget_tier: Mapped[str] = mapped_column(String(40), default="Balanced", nullable=False)
    best_time_to_visit: Mapped[str] = mapped_column(String(120), nullable=False)
    weather_summary: Mapped[str] = mapped_column(String(200), nullable=False)
    weather_preference: Mapped[str] = mapped_column(String(60), default="Pleasant", nullable=False)
    local_transport: Mapped[str] = mapped_column(Text, nullable=False)
    popular_activities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=4.7, nullable=False)
    popularity_score: Mapped[int] = mapped_column(Integer, default=80, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    category: Mapped["DestinationCategory"] = relationship(back_populates="destinations")
    attractions: Mapped[list["Attraction"]] = relationship(
        back_populates="destination", cascade="all, delete-orphan"
    )
    hotels: Mapped[list["Hotel"]] = relationship(
        back_populates="destination", cascade="all, delete-orphan"
    )
    reviews: Mapped[list["Review"]] = relationship(
        back_populates="destination", cascade="all, delete-orphan"
    )


class Attraction(Base, TimestampMixin):
    __tablename__ = "attractions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    entry_fee_inr: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    timings: Mapped[str] = mapped_column(String(120), default="06:00 AM - 08:00 PM", nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    destination: Mapped["Destination"] = relationship(back_populates="attractions")


class Hotel(Base, TimestampMixin):
    __tablename__ = "hotels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price_band: Mapped[str] = mapped_column(String(40), nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=4.3, nullable=False)
    amenities: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    contact_info: Mapped[str] = mapped_column(String(200), nullable=False)
    external_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    destination: Mapped["Destination"] = relationship(back_populates="hotels")


class Trip(Base, TimestampMixin):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    destination_name: Mapped[str] = mapped_column(String(160), nullable=False)
    origin_city: Mapped[str | None] = mapped_column(String(120), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    travelers_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    estimated_budget_inr: Mapped[float] = mapped_column(Float, default=25000.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(10), default="INR", nullable=False)
    status: Mapped[TripStatus] = mapped_column(
        SqlEnum(TripStatus), default=TripStatus.PLANNING, index=True, nullable=False
    )
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    booking_references: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    is_group_trip: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    owner: Mapped["User"] = relationship(back_populates="owned_trips")
    members: Mapped[list["TripMember"]] = relationship(
        back_populates="trip", cascade="all, delete-orphan"
    )
    invitations: Mapped[list["TripInvitation"]] = relationship(
        back_populates="trip", cascade="all, delete-orphan"
    )
    itinerary: Mapped["Itinerary | None"] = relationship(
        back_populates="trip", uselist=False, cascade="all, delete-orphan"
    )
    budget: Mapped["Budget | None"] = relationship(
        back_populates="trip", uselist=False, cascade="all, delete-orphan"
    )
    expenses: Mapped[list["Expense"]] = relationship(
        back_populates="trip", cascade="all, delete-orphan"
    )


class TripMember(Base, TimestampMixin):
    __tablename__ = "trip_members"
    __table_args__ = (UniqueConstraint("trip_id", "user_id", name="uq_trip_member"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    permission: Mapped[TripPermission] = mapped_column(
        SqlEnum(TripPermission), default=TripPermission.VIEWER, nullable=False
    )

    trip: Mapped["Trip"] = relationship(back_populates="members")
    user: Mapped["User"] = relationship(back_populates="trip_memberships")


class TripInvitation(Base, TimestampMixin):
    __tablename__ = "trip_invitations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    invited_email: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    token: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    permission: Mapped[TripPermission] = mapped_column(
        SqlEnum(TripPermission), default=TripPermission.EDITOR, nullable=False
    )
    status: Mapped[InvitationStatus] = mapped_column(
        SqlEnum(InvitationStatus), default=InvitationStatus.PENDING, nullable=False
    )

    trip: Mapped["Trip"] = relationship(back_populates="invitations")


class Itinerary(Base, TimestampMixin):
    __tablename__ = "itineraries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    travel_style: Mapped[str] = mapped_column(String(60), default="Balanced", nullable=False)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    trip: Mapped["Trip"] = relationship(back_populates="itinerary")
    days: Mapped[list["ItineraryDay"]] = relationship(
        back_populates="itinerary", cascade="all, delete-orphan", order_by="ItineraryDay.day_number"
    )


class ItineraryDay(Base, TimestampMixin):
    __tablename__ = "itinerary_days"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    itinerary_id: Mapped[int] = mapped_column(
        ForeignKey("itineraries.id", ondelete="CASCADE"), index=True, nullable=False
    )
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    day_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    itinerary: Mapped["Itinerary"] = relationship(back_populates="days")
    activities: Mapped[list["ItineraryActivity"]] = relationship(
        back_populates="day", cascade="all, delete-orphan", order_by="ItineraryActivity.sort_order"
    )


class ItineraryActivity(Base, TimestampMixin):
    __tablename__ = "itinerary_activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    day_id: Mapped[int] = mapped_column(
        ForeignKey("itinerary_days.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_time: Mapped[str] = mapped_column(String(20), nullable=False)
    end_time: Mapped[str] = mapped_column(String(20), nullable=False)
    location_name: Mapped[str] = mapped_column(String(200), nullable=False)
    estimated_cost_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    travel_duration_mins: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="Sightseeing", nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    day: Mapped["ItineraryDay"] = relationship(back_populates="activities")
    votes: Mapped[list["ActivityVote"]] = relationship(
        back_populates="activity", cascade="all, delete-orphan"
    )


class ActivityVote(Base, TimestampMixin):
    __tablename__ = "activity_votes"
    __table_args__ = (UniqueConstraint("activity_id", "user_id", name="uq_activity_vote"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    activity_id: Mapped[int] = mapped_column(
        ForeignKey("itinerary_activities.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    vote_value: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    activity: Mapped["ItineraryActivity"] = relationship(back_populates="votes")


class Budget(Base, TimestampMixin):
    __tablename__ = "budgets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    total_budget_inr: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_expenses_inr: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    trip: Mapped["Trip"] = relationship(back_populates="budget")


class Expense(Base, TimestampMixin):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), index=True, nullable=False
    )
    paid_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[ExpenseCategory] = mapped_column(
        SqlEnum(ExpenseCategory), default=ExpenseCategory.MISCELLANEOUS, nullable=False
    )
    amount_inr: Mapped[float] = mapped_column(Float, nullable=False)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    split_between_user_ids: Mapped[list[int]] = mapped_column(JSON, default=list, nullable=False)

    trip: Mapped["Trip"] = relationship(back_populates="expenses")


class TripChecklistItem(Base, TimestampMixin):
    __tablename__ = "trip_checklist_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(40), default="Packing", nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(300), nullable=True)


class TripShareLink(Base, TimestampMixin):
    __tablename__ = "trip_share_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"), index=True, nullable=False
    )
    token: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    created_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )


class SavedDestination(Base, TimestampMixin):
    __tablename__ = "saved_destinations"
    __table_args__ = (UniqueConstraint("user_id", "destination_id", name="uq_saved_dest"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="saved_destinations")


class ChatSession(Base, TimestampMixin):
    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(180), default="New Travel Chat", nullable=False)

    messages: Mapped[list["ChatMessage"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )


class ChatMessage(Base, TimestampMixin):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    session: Mapped["ChatSession"] = relationship(back_populates="messages")


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    notification_type: Mapped[NotificationType] = mapped_column(
        SqlEnum(NotificationType), default=NotificationType.TRIP_UPDATE, nullable=False
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped["User"] = relationship(back_populates="notifications")


class Review(Base, TimestampMixin):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False)

    destination: Mapped["Destination"] = relationship(back_populates="reviews")
