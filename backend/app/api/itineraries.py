from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from app.api.trips import get_accessible_trip
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    Itinerary,
    ItineraryActivity,
    ItineraryDay,
    User,
)

router = APIRouter(prefix="/itineraries", tags=["Itineraries"])


class ActivityCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str | None = None
    start_time: str = "09:00 AM"
    end_time: str = "11:00 AM"
    location_name: str
    estimated_cost_inr: float = Field(default=0.0, ge=0)
    travel_duration_mins: int = Field(default=15, ge=0)
    category: str = "Sightseeing"
    latitude: float | None = None
    longitude: float | None = None


class ReorderActivitiesRequest(BaseModel):
    activity_ids: list[int]


@router.get("/trip/{trip_id}")
def get_trip_itinerary(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    get_accessible_trip(trip_id, current_user, db)
    itinerary = (
        db.query(Itinerary)
        .options(joinedload(Itinerary.days).joinedload(ItineraryDay.activities))
        .filter(Itinerary.trip_id == trip_id)
        .first()
    )
    if not itinerary:
        return {"trip_id": trip_id, "travel_style": "Balanced", "ai_summary": None, "days": []}

    return {
        "id": itinerary.id,
        "trip_id": trip_id,
        "travel_style": itinerary.travel_style,
        "ai_summary": itinerary.ai_summary,
        "days": [
            {
                "id": d.id,
                "day_number": d.day_number,
                "title": d.title,
                "activities": [
                    {
                        "id": a.id,
                        "title": a.title,
                        "description": a.description,
                        "start_time": a.start_time,
                        "end_time": a.end_time,
                        "location_name": a.location_name,
                        "estimated_cost_inr": a.estimated_cost_inr,
                        "travel_duration_mins": a.travel_duration_mins,
                        "category": a.category,
                        "latitude": a.latitude,
                        "longitude": a.longitude,
                        "sort_order": a.sort_order,
                    }
                    for a in d.activities
                ],
            }
            for d in itinerary.days
        ],
    }


@router.post("/trip/{trip_id}/days/{day_number}/activities", status_code=status.HTTP_201_CREATED)
def add_activity_to_day(
    trip_id: int,
    day_number: int,
    payload: ActivityCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    get_accessible_trip(trip_id, current_user, db, require_edit=True)
    itinerary = db.query(Itinerary).filter(Itinerary.trip_id == trip_id).first()
    if not itinerary:
        itinerary = Itinerary(trip_id=trip_id)
        db.add(itinerary)
        db.flush()

    day = (
        db.query(ItineraryDay)
        .filter(ItineraryDay.itinerary_id == itinerary.id, ItineraryDay.day_number == day_number)
        .first()
    )
    if not day:
        day = ItineraryDay(
            itinerary_id=itinerary.id,
            day_number=day_number,
            title=f"Day {day_number}",
        )
        db.add(day)
        db.flush()

    next_order = len(day.activities)
    activity = ItineraryActivity(
        day_id=day.id,
        title=payload.title,
        description=payload.description,
        start_time=payload.start_time,
        end_time=payload.end_time,
        location_name=payload.location_name,
        estimated_cost_inr=payload.estimated_cost_inr,
        travel_duration_mins=payload.travel_duration_mins,
        category=payload.category,
        latitude=payload.latitude,
        longitude=payload.longitude,
        sort_order=next_order,
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return {"id": activity.id, "title": activity.title, "day_number": day_number}


@router.put("/days/{day_id}/reorder")
def reorder_day_activities(
    day_id: int,
    payload: ReorderActivitiesRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    day = db.query(ItineraryDay).filter(ItineraryDay.id == day_id).first()
    if not day:
        raise HTTPException(status_code=404, detail="Itinerary day not found")
    get_accessible_trip(day.itinerary.trip_id, current_user, db, require_edit=True)

    for order, act_id in enumerate(payload.activity_ids):
        db.query(ItineraryActivity).filter(
            ItineraryActivity.id == act_id,
            ItineraryActivity.day_id == day_id,
        ).update({"sort_order": order})
    db.commit()
    return {"status": "reordered", "day_id": day_id}


@router.delete("/activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(
    activity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    act = db.query(ItineraryActivity).filter(ItineraryActivity.id == activity_id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Activity not found")
    get_accessible_trip(act.day.itinerary.trip_id, current_user, db, require_edit=True)
    db.delete(act)
    db.commit()
