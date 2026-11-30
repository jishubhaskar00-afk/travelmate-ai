from datetime import date, datetime
from pydantic import BaseModel, Field
from app.models.enums import TripPermission, TripStatus


class TripCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    destination_name: str = Field(min_length=2, max_length=160)
    origin_city: str | None = None
    start_date: date
    end_date: date
    travelers_count: int = Field(default=1, ge=1, le=50)
    estimated_budget_inr: float = Field(default=25000.0, ge=1000)
    currency: str = "INR"
    cover_image_url: str | None = None
    notes: str | None = None
    is_group_trip: bool = False


class TripUpdateRequest(BaseModel):
    title: str | None = None
    destination_name: str | None = None
    origin_city: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    travelers_count: int | None = Field(default=None, ge=1, le=50)
    estimated_budget_inr: float | None = Field(default=None, ge=1000)
    status: TripStatus | None = None
    notes: str | None = None
    booking_references: list[str] | None = None
    is_group_trip: bool | None = None


class TripMemberResponse(BaseModel):
    id: int
    user_id: int
    permission: TripPermission

    model_config = {"from_attributes": True}


class TripResponse(BaseModel):
    id: int
    owner_id: int
    title: str
    destination_name: str
    origin_city: str | None
    start_date: date
    end_date: date
    travelers_count: int
    estimated_budget_inr: float
    currency: str
    status: TripStatus
    cover_image_url: str | None
    notes: str | None
    booking_references: list[str]
    is_group_trip: bool
    created_at: datetime

    model_config = {"from_attributes": True}
