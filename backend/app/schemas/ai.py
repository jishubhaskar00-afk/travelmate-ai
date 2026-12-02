from datetime import date
from pydantic import BaseModel, Field


class AIPlannerRequest(BaseModel):
    origin_city: str = Field(min_length=2, max_length=120)
    destination: str = Field(min_length=2, max_length=160)
    stops: list[str] = Field(default_factory=list)
    start_date: date
    end_date: date
    travelers_count: int = Field(default=2, ge=1, le=50)
    total_budget_inr: float = Field(default=25000.0, ge=5000, le=5000000)
    travel_style: str = "Balanced"
    preferred_transport: str = "Train / Cab"
    accommodation_preference: str = "Comfort Hotel"
    preferred_activities: list[str] = Field(default_factory=list)
    food_preferences: str = "Local & Vegetarian options"
    save_to_trip: bool = True


class AIActivityItem(BaseModel):
    title: str
    description: str
    start_time: str
    end_time: str
    location_name: str
    estimated_cost_inr: float = Field(ge=0)
    travel_duration_mins: int = Field(ge=0)
    category: str


class AIDayPlan(BaseModel):
    day_number: int
    title: str
    activities: list[AIActivityItem]


class AIBudgetBreakdown(BaseModel):
    transportation_inr: float
    accommodation_inr: float
    food_inr: float
    activities_inr: float
    miscellaneous_inr: float
    total_estimated_inr: float
    disclaimer: str = (
        "All costs are AI-estimated in INR based on typical local rates; live ticket and hotel prices may vary."
    )


class AIItineraryResponse(BaseModel):
    destination: str
    summary: str
    source: str
    recommended_transport: str
    recommended_stay_area: str
    days: list[AIDayPlan]
    budget_breakdown: AIBudgetBreakdown
    alternative_suggestions: list[str]
    saved_trip_id: int | None = None


class ChatMessageRequest(BaseModel):
    session_id: int | None = None
    message: str = Field(min_length=1, max_length=2000)


class ChatMessageResponse(BaseModel):
    session_id: int
    reply: str
    suggested_followups: list[str]
    source: str
