import json
import httpx
from pydantic import ValidationError

from app.core.config import get_settings
from app.schemas.ai import (
    AIActivityItem,
    AIBudgetBreakdown,
    AIDayPlan,
    AIItineraryResponse,
    AIPlannerRequest,
)

settings = get_settings()


async def generate_itinerary_with_ai(req: AIPlannerRequest) -> AIItineraryResponse:
    num_days = max(1, min(10, (req.end_date - req.start_date).days + 1))

    if settings.GEMINI_API_KEY:
        prompt = (
            f"Create a realistic {num_days}-day travel itinerary from {req.origin_city} to "
            f"{req.destination} for {req.travelers_count} travelers with total budget ₹{req.total_budget_inr:.0f} INR. "
            f"Style: {req.travel_style}. Transport: {req.preferred_transport}. "
            f"Stay: {req.accommodation_preference}. Food: {req.food_preferences}. "
            "Never invent confirmed bookings or live ticket prices; clearly treat all costs as estimates in INR. "
            "Return ONLY valid JSON matching keys: destination, summary, recommended_transport, "
            "recommended_stay_area, days (list of day_number, title, activities with title, description, "
            "start_time, end_time, location_name, estimated_cost_inr, travel_duration_mins, category), "
            "budget_breakdown (transportation_inr, accommodation_inr, food_inr, activities_inr, "
            "miscellaneous_inr, total_estimated_inr), alternative_suggestions (list of strings)."
        )
        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(
                    "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
                    params={"key": settings.GEMINI_API_KEY},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"responseMimeType": "application/json"},
                    },
                )
                if resp.status_code == 200:
                    raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(raw_text)
                    parsed["source"] = "gemini"
                    return AIItineraryResponse.model_validate(parsed)
        except (httpx.HTTPError, KeyError, json.JSONDecodeError, ValidationError):
            pass

    # Deterministic structured planner when GEMINI_API_KEY is unset or unavailable
    per_day_budget = round(req.total_budget_inr / num_days, 0)
    route_stops = [s.strip() for s in req.stops if s.strip()] or [req.destination]
    days: list[AIDayPlan] = []
    for d in range(1, num_days + 1):
        stop_name = route_stops[(d - 1) % len(route_stops)]
        if d == 1:
            title = f"Day {d} — Arrival in {stop_name} & Local Orientation"
        elif d == num_days:
            title = f"Day {d} — {stop_name} Highlights & Return to {req.origin_city}"
        else:
            title = f"Day {d} — Exploring {stop_name}"

        activities = [
            AIActivityItem(
                title=f"Morning Visit & Heritage Walk in {stop_name}",
                description=f"Explore key landmarks and scenic spots suited for {req.travel_style} travelers.",
                start_time="08:30 AM",
                end_time="11:30 AM",
                location_name=f"Central {stop_name}",
                estimated_cost_inr=round(per_day_budget * 0.15, 0),
                travel_duration_mins=20,
                category="Sightseeing",
            ),
            AIActivityItem(
                title="Local Regional Lunch",
                description=f"Authentic local dining ({req.food_preferences}).",
                start_time="01:00 PM",
                end_time="02:15 PM",
                location_name=f"{stop_name} Main Market",
                estimated_cost_inr=round(per_day_budget * 0.12, 0),
                travel_duration_mins=15,
                category="Food",
            ),
            AIActivityItem(
                title=f"Afternoon Cultural / Nature Experience in {stop_name}",
                description="Visit nearby viewpoints, ghats, or local craft markets with buffer time.",
                start_time="03:30 PM",
                end_time="06:30 PM",
                location_name=f"{stop_name} Viewpoint",
                estimated_cost_inr=round(per_day_budget * 0.18, 0),
                travel_duration_mins=25,
                category="Culture",
            ),
            AIActivityItem(
                title="Evening Aarti / Sunset Walk & Dinner",
                description="Relaxed evening stroll and dinner near your stay.",
                start_time="07:00 PM",
                end_time="09:00 PM",
                location_name=f"{stop_name} Promenade",
                estimated_cost_inr=round(per_day_budget * 0.15, 0),
                travel_duration_mins=15,
                category="Leisure",
            ),
        ]
        days.append(AIDayPlan(day_number=d, title=title, activities=activities))

    b = req.total_budget_inr
    breakdown = AIBudgetBreakdown(
        transportation_inr=round(b * 0.28, 0),
        accommodation_inr=round(b * 0.34, 0),
        food_inr=round(b * 0.18, 0),
        activities_inr=round(b * 0.12, 0),
        miscellaneous_inr=round(b * 0.08, 0),
        total_estimated_inr=round(b, 0),
    )

    return AIItineraryResponse(
        destination=req.destination,
        summary=(
            f"Structured {num_days}-day {req.travel_style.lower()} itinerary from {req.origin_city} "
            f"to {req.destination} for {req.travelers_count} traveler(s) within ₹{req.total_budget_inr:,.0f}."
        ),
        source="ai_structured_planner",
        recommended_transport=f"{req.preferred_transport} from {req.origin_city} with local autos/cabs",
        recommended_stay_area=f"Central {req.destination} ({req.accommodation_preference})",
        days=days,
        budget_breakdown=breakdown,
        alternative_suggestions=[
            f"Add an extra buffer day in {req.destination} if traveling during peak festival season.",
            "Book Indian Railways (IRCTC) or state buses 30+ days early to stay within the ₹5k–₹15k tier.",
        ],
    )


async def generate_chat_reply(message: str, history: list[tuple[str, str]]) -> tuple[str, list[str], str]:
    if settings.GEMINI_API_KEY:
        try:
            contents = [
                {"role": "user" if r == "user" else "model", "parts": [{"text": c}]}
                for r, c in history[-8:]
            ]
            contents.append(
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                "You are TravelMate AI, an expert Indian and global travel assistant. "
                                "Use INR (₹) by default, never pretend a hotel or ticket is booked, "
                                "and give practical, concise advice.\n\nUser: " + message
                            )
                        }
                    ],
                }
            )
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
                    params={"key": settings.GEMINI_API_KEY},
                    json={"contents": contents},
                )
                if resp.status_code == 200:
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return (
                        text,
                        [
                            "Break this down into a day-by-day INR budget",
                            "What should I pack for the weather?",
                            "Suggest nearby Jyotirlingas or heritage spots",
                        ],
                        "gemini",
                    )
        except (httpx.HTTPError, KeyError):
            pass

    lower = message.lower()
    if "jyotirlinga" in lower or "char dham" in lower or "kedarnath" in lower or "badrinath" in lower:
        reply = (
            "For Uttarakhand Char Dham (Yamunotri, Gangotri, Kedarnath, Badrinath), the ideal window is "
            "May–June and September–October. A typical budget starts around ₹14,000–₹22,000 per person "
            "from Rishikesh/Haridwar using shared transport and dharamshala/budget stays.\n"
            "For the 12 Jyotirlingas, popular budget circuits include Ujjain–Omkareshwar (₹6,500–₹10,000) "
            "and Somnath–Nageshwar–Dwarka (₹10,000–₹16,000)."
        )
    elif "darjeeling" in lower or "sikkim" in lower or "gangtok" in lower:
        reply = (
            "5-Day Darjeeling / Sikkim Plan (Est. ₹18,000–₹25,000 per person):\n"
            "• Day 1: Arrive NJP/Bagdogra → transfer to Darjeeling, evening Mall Road walk.\n"
            "• Day 2: Tiger Hill sunrise, Batasia Loop, Ghoom Monastery, Toy Train & Tea Estate.\n"
            "• Day 3: Transfer to Gangtok (Sikkim), MG Marg evening.\n"
            "• Day 4: Tsomgo Lake & Baba Mandir excursion.\n"
            "• Day 5: Rumtek Monastery & return to NJP/Bagdogra."
        )
    elif "december" in lower or "winter" in lower or "family" in lower:
        reply = (
            "Top Destinations for December & Family Travel in India:\n"
            "• Goa & Andaman Islands (24°C–31°C, beaches & water sports, ₹24,000–₹68,000).\n"
            "• Jaipur, Udaipur & Agra (pleasant 14°C–26°C, palaces & Taj Mahal, ₹8,500–₹45,000).\n"
            "• Kerala Backwaters & Munnar (lush hills & houseboats, ~₹36,000).\n"
            "• Varanasi & Rameswaram (warm spiritual winter escapes, ₹7,500–₹12,500)."
        )
    elif "pack" in lower or "mountain" in lower:
        reply = (
            "Mountain Trip Packing Checklist:\n"
            "• Thermal base layers, fleece/down jacket, windproof outer shell.\n"
            "• Waterproof trekking shoes with good grip & extra woollen socks.\n"
            "• Sunglasses (UV), sunscreen, lip balm, power bank, & basic altitude/motion meds.\n"
            "• Government ID & printed/digital yatra permits where required."
        )
    elif "budget" in lower or "5000" in lower or "money" in lower:
        reply = (
            "For ₹5,000–₹12,000 weekend trips in India, top picks include Varanasi (Kashi Vishwanath), "
            "Ujjain (Mahakaleshwar), Rishikesh, Agra, Hampi, and Amritsar using Sleeper/3AC trains and "
            "homestays. Keep ~15% buffer for local autos and temple/monument entry fees."
        )
    else:
        reply = (
            f"Here is a quick TravelMate AI recommendation for '{message}':\n"
            "• Best seasons in India: Oct–Mar for plains, heritage, and beaches; May–Jun & Sep–Oct for Himalayan shrines.\n"
            "• Estimated daily budget: ₹1,800–₹3,500/day (Budget), ₹4,000–₹8,000/day (Balanced), ₹12,000+/day (Luxury).\n"
            "• Use the AI Travel Planner on the left to generate a full day-by-day schedule and save it to My Trips."
        )

    return (
        reply,
        [
            "Plan a 5-day trip to Darjeeling under ₹22,000",
            "Suggest a ₹7,500 trip to Varanasi & Kashi Vishwanath",
            "What should I pack for Uttarakhand Char Dham?",
        ],
        "ai_assistant",
    )


async def regenerate_single_day_plan(
    destination: str,
    day_number: int,
    daily_budget_inr: float,
    travel_style: str = "Balanced",
    focus: str | None = None,
) -> AIDayPlan:
    focus_label = focus.strip() if focus else "Relaxed & Local Gems"
    activities = [
        AIActivityItem(
            title=f"Early Morning Darshan / Scenic Walk ({focus_label})",
            description=f"Freshly curated morning stop in {destination} tailored for {travel_style} pace.",
            start_time="07:30 AM",
            end_time="10:30 AM",
            location_name=f"{destination} Heritage Zone",
            estimated_cost_inr=round(daily_budget_inr * 0.15, 0),
            travel_duration_mins=15,
            category="Sightseeing",
        ),
        AIActivityItem(
            title="Artisan Cafe & Regional Thali Lunch",
            description="Sample authentic regional dishes at a popular local eatery.",
            start_time="12:45 PM",
            end_time="02:00 PM",
            location_name=f"{destination} Bazaar",
            estimated_cost_inr=round(daily_budget_inr * 0.15, 0),
            travel_duration_mins=15,
            category="Food",
        ),
        AIActivityItem(
            title=f"Hidden Gem & Sunset Viewpoint ({focus_label})",
            description="Unwind at a quieter viewpoint with photography and tea.",
            start_time="04:00 PM",
            end_time="06:45 PM",
            location_name=f"{destination} Ridge / Ghat",
            estimated_cost_inr=round(daily_budget_inr * 0.15, 0),
            travel_duration_mins=20,
            category="Culture",
        ),
    ]
    return AIDayPlan(
        day_number=day_number,
        title=f"Day {day_number} — {destination} ({focus_label})",
        activities=activities,
    )
