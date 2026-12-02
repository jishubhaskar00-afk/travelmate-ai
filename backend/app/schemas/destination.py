from pydantic import BaseModel


class CategoryResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None
    icon: str

    model_config = {"from_attributes": True}


class AttractionResponse(BaseModel):
    id: int
    name: str
    category: str
    description: str
    entry_fee_inr: int
    timings: str
    latitude: float
    longitude: float

    model_config = {"from_attributes": True}


class HotelResponse(BaseModel):
    id: int
    name: str
    description: str
    price_band: str
    rating: float
    amenities: list[str]
    contact_info: str
    external_url: str | None
    image_url: str | None
    latitude: float
    longitude: float

    model_config = {"from_attributes": True}


class DestinationSummaryResponse(BaseModel):
    id: int
    slug: str
    name: str
    city: str
    state_or_region: str
    country: str
    circuit_tag: str | None
    short_description: str
    image_url: str
    estimated_budget_inr: int
    budget_tier: str
    best_time_to_visit: str
    weather_preference: str
    rating: float
    popularity_score: int
    is_featured: bool
    category: CategoryResponse

    model_config = {"from_attributes": True}


class DestinationDetailResponse(DestinationSummaryResponse):
    description: str
    gallery_urls: list[str]
    weather_summary: str
    local_transport: str
    popular_activities: list[str]
    latitude: float
    longitude: float
    attractions: list[AttractionResponse]
    hotels: list[HotelResponse]
    season_badge: str | None = None
    altitude_note: str | None = None
    registration_note: str | None = None
    transit_estimates: list[dict[str, str]] = []
