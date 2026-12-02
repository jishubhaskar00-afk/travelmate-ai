from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.ai.gemini_service import (
    generate_chat_reply,
    generate_itinerary_with_ai,
    regenerate_single_day_plan,
)
from app.api.trips import get_accessible_trip
from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.models.entities import (
    Budget,
    ChatMessage,
    ChatSession,
    Itinerary,
    ItineraryActivity,
    ItineraryDay,
    Trip,
    TripMember,
    User,
)
from app.models.enums import TripPermission
from app.schemas.ai import (
    AIItineraryResponse,
    AIPlannerRequest,
    ChatMessageRequest,
    ChatMessageResponse,
)

router = APIRouter(prefix="/ai", tags=["AI Planner & Assistant"])


@router.post("/plan", response_model=AIItineraryResponse)
async def plan_trip_with_ai(
    payload: AIPlannerRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> AIItineraryResponse:
    if payload.end_date < payload.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be on or after start date",
        )

    result = await generate_itinerary_with_ai(payload)

    if payload.save_to_trip and current_user is not None:
        trip = Trip(
            owner_id=current_user.id,
            title=f"{payload.destination} ({payload.travel_style})",
            destination_name=payload.destination,
            origin_city=payload.origin_city,
            start_date=payload.start_date,
            end_date=payload.end_date,
            travelers_count=payload.travelers_count,
            estimated_budget_inr=payload.total_budget_inr,
            currency="INR",
        )
        db.add(trip)
        db.flush()
        db.add(
            TripMember(
                trip_id=trip.id,
                user_id=current_user.id,
                permission=TripPermission.OWNER,
            )
        )
        db.add(
            Budget(
                trip_id=trip.id,
                total_budget_inr=payload.total_budget_inr,
                estimated_expenses_inr=result.budget_breakdown.total_estimated_inr,
            )
        )
        itinerary = Itinerary(
            trip_id=trip.id,
            travel_style=payload.travel_style,
            ai_summary=result.summary,
        )
        db.add(itinerary)
        db.flush()

        for day_plan in result.days:
            day_row = ItineraryDay(
                itinerary_id=itinerary.id,
                day_number=day_plan.day_number,
                title=day_plan.title,
            )
            db.add(day_row)
            db.flush()
            for idx, act in enumerate(day_plan.activities):
                db.add(
                    ItineraryActivity(
                        day_id=day_row.id,
                        title=act.title,
                        description=act.description,
                        start_time=act.start_time,
                        end_time=act.end_time,
                        location_name=act.location_name,
                        estimated_cost_inr=act.estimated_cost_inr,
                        travel_duration_mins=act.travel_duration_mins,
                        category=act.category,
                        sort_order=idx,
                    )
                )
        db.commit()
        result.saved_trip_id = trip.id

    return result


@router.post("/chat", response_model=ChatMessageResponse)
async def chat_with_ai(
    payload: ChatMessageRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ChatMessageResponse:
    if current_user is None:
        reply, followups, source = await generate_chat_reply(payload.message, [])
        return ChatMessageResponse(
            session_id=0,
            reply=reply,
            suggested_followups=followups,
            source=source,
        )

    if payload.session_id:
        session = (
            db.query(ChatSession)
            .filter(
                ChatSession.id == payload.session_id,
                ChatSession.user_id == current_user.id,
            )
            .first()
        )
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
    else:
        session = ChatSession(
            user_id=current_user.id,
            title=payload.message[:60],
        )
        db.add(session)
        db.flush()

    history_rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.id)
        .all()
    )
    history = [(m.role, m.content) for m in history_rows]

    reply, followups, source = await generate_chat_reply(payload.message, history)

    db.add(ChatMessage(session_id=session.id, role="user", content=payload.message))
    db.add(ChatMessage(session_id=session.id, role="assistant", content=reply))
    db.commit()

    return ChatMessageResponse(
        session_id=session.id,
        reply=reply,
        suggested_followups=followups,
        source=source,
    )


@router.post("/trips/{trip_id}/days/{day_number}/regenerate")
async def regenerate_trip_day(
    trip_id: int,
    day_number: int,
    focus: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    trip = get_accessible_trip(trip_id, current_user, db, require_edit=True)
    itinerary = db.query(Itinerary).filter(Itinerary.trip_id == trip_id).first()
    if not itinerary:
        itinerary = Itinerary(trip_id=trip_id, travel_style="Balanced")
        db.add(itinerary)
        db.flush()

    day_row = (
        db.query(ItineraryDay)
        .filter(
            ItineraryDay.itinerary_id == itinerary.id,
            ItineraryDay.day_number == day_number,
        )
        .first()
    )
    if not day_row:
        day_row = ItineraryDay(
            itinerary_id=itinerary.id,
            day_number=day_number,
            title=f"Day {day_number}",
        )
        db.add(day_row)
        db.flush()

    total_days = max(1, (trip.end_date - trip.start_date).days + 1)
    daily_budget = round(trip.estimated_budget_inr / total_days, 0)
    new_plan = await regenerate_single_day_plan(
        destination=trip.destination_name,
        day_number=day_number,
        daily_budget_inr=daily_budget,
        travel_style=itinerary.travel_style,
        focus=focus,
    )

    day_row.title = new_plan.title
    db.query(ItineraryActivity).filter(ItineraryActivity.day_id == day_row.id).delete()
    for idx, act in enumerate(new_plan.activities):
        db.add(
            ItineraryActivity(
                day_id=day_row.id,
                title=act.title,
                description=act.description,
                start_time=act.start_time,
                end_time=act.end_time,
                location_name=act.location_name,
                estimated_cost_inr=act.estimated_cost_inr,
                travel_duration_mins=act.travel_duration_mins,
                category=act.category,
                sort_order=idx,
            )
        )
    db.commit()
    return {"status": "regenerated", "day_number": day_number, "title": new_plan.title}
