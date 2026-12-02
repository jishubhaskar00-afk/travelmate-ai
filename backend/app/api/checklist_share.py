import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload

from app.api.trips import get_accessible_trip
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    Budget,
    Expense,
    Itinerary,
    ItineraryDay,
    Trip,
    TripChecklistItem,
    TripShareLink,
    User,
)

router = APIRouter(tags=["Checklist & Sharing"])


class ChecklistCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    category: str = "Packing"
    notes: str | None = None


class ChecklistUpdateRequest(BaseModel):
    is_completed: bool | None = None
    notes: str | None = None


@router.get("/trips/{trip_id}/checklist")
def list_checklist(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    get_accessible_trip(trip_id, current_user, db)
    items = (
        db.query(TripChecklistItem)
        .filter(TripChecklistItem.trip_id == trip_id)
        .order_by(TripChecklistItem.id)
        .all()
    )
    return [
        {
            "id": i.id,
            "title": i.title,
            "category": i.category,
            "is_completed": i.is_completed,
            "notes": i.notes,
        }
        for i in items
    ]


@router.post("/trips/{trip_id}/checklist", status_code=status.HTTP_201_CREATED)
def add_checklist_item(
    trip_id: int,
    payload: ChecklistCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    get_accessible_trip(trip_id, current_user, db, require_edit=True)
    item = TripChecklistItem(
        trip_id=trip_id,
        title=payload.title.strip(),
        category=payload.category,
        notes=payload.notes,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "id": item.id,
        "title": item.title,
        "category": item.category,
        "is_completed": item.is_completed,
        "notes": item.notes,
    }


@router.post("/trips/{trip_id}/checklist/auto-generate", status_code=status.HTTP_201_CREATED)
def auto_generate_checklist(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    trip = get_accessible_trip(trip_id, current_user, db, require_edit=True)
    dest_lower = trip.destination_name.lower()

    suggestions = [
        ("Government Photo ID (Aadhaar / Passport)", "Permit"),
        ("Train / Flight / Bus Tickets & Hotel Confirmation", "Booking"),
        ("Power bank, charger & universal adapter", "Packing"),
        ("First-aid kit & personal prescriptions", "Packing"),
    ]
    if any(
        k in dest_lower
        for k in ["kedarnath", "badrinath", "gangotri", "yamunotri", "ladakh", "darjeeling"]
    ):
        suggestions.extend(
            [
                ("Thermal base layers, fleece jacket & rain poncho", "Packing"),
                ("Waterproof trekking shoes & woollen socks", "Packing"),
                ("Uttarakhand Char Dham / Inner Line Yatra Registration", "Permit"),
            ]
        )
    elif any(k in dest_lower for k in ["goa", "andaman", "kerala", "rameswaram"]):
        suggestions.extend(
            [
                ("Light cotton wear, sunglasses & SPF 50 sunscreen", "Packing"),
                ("Waterproof phone pouch & flip-flops", "Packing"),
            ]
        )

    existing_titles = {
        i.title
        for i in db.query(TripChecklistItem).filter(TripChecklistItem.trip_id == trip_id).all()
    }
    created: list[TripChecklistItem] = []
    for title, category in suggestions:
        if title not in existing_titles:
            row = TripChecklistItem(trip_id=trip_id, title=title, category=category)
            db.add(row)
            created.append(row)
    db.commit()
    return [
        {
            "id": i.id,
            "title": i.title,
            "category": i.category,
            "is_completed": i.is_completed,
            "notes": i.notes,
        }
        for i in db.query(TripChecklistItem).filter(TripChecklistItem.trip_id == trip_id).all()
    ]


@router.patch("/checklist/{item_id}")
def update_checklist_item(
    item_id: int,
    payload: ChecklistUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    item = db.query(TripChecklistItem).filter(TripChecklistItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    get_accessible_trip(item.trip_id, current_user, db, require_edit=True)
    if payload.is_completed is not None:
        item.is_completed = payload.is_completed
    if payload.notes is not None:
        item.notes = payload.notes
    db.commit()
    return {"id": item.id, "is_completed": item.is_completed, "notes": item.notes}


@router.delete("/checklist/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_checklist_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    item = db.query(TripChecklistItem).filter(TripChecklistItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    get_accessible_trip(item.trip_id, current_user, db, require_edit=True)
    db.delete(item)
    db.commit()


@router.post("/trips/{trip_id}/share", status_code=status.HTTP_201_CREATED)
def create_share_link(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    get_accessible_trip(trip_id, current_user, db)
    existing = db.query(TripShareLink).filter(TripShareLink.trip_id == trip_id).first()
    if existing:
        return {"token": existing.token, "share_path": f"/share/{existing.token}"}

    token = secrets.token_urlsafe(16)
    link = TripShareLink(
        trip_id=trip_id,
        token=token,
        created_by_user_id=current_user.id,
    )
    db.add(link)
    db.commit()
    return {"token": token, "share_path": f"/share/{token}"}


@router.get("/share/{token}")
def get_shared_trip(token: str, db: Session = Depends(get_db)) -> dict:
    link = db.query(TripShareLink).filter(TripShareLink.token == token).first()
    if not link:
        raise HTTPException(status_code=404, detail="Shared trip link not found")

    trip = db.query(Trip).filter(Trip.id == link.trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    itinerary = (
        db.query(Itinerary)
        .options(joinedload(Itinerary.days).joinedload(ItineraryDay.activities))
        .filter(Itinerary.trip_id == trip.id)
        .first()
    )
    budget = db.query(Budget).filter(Budget.trip_id == trip.id).first()
    expenses = db.query(Expense).filter(Expense.trip_id == trip.id).all()

    return {
        "title": trip.title,
        "destination_name": trip.destination_name,
        "origin_city": trip.origin_city,
        "start_date": trip.start_date.isoformat(),
        "end_date": trip.end_date.isoformat(),
        "travelers_count": trip.travelers_count,
        "estimated_budget_inr": budget.total_budget_inr if budget else trip.estimated_budget_inr,
        "actual_expenses_inr": sum(e.amount_inr for e in expenses),
        "days": [
            {
                "day_number": d.day_number,
                "title": d.title,
                "activities": [
                    {
                        "title": a.title,
                        "start_time": a.start_time,
                        "end_time": a.end_time,
                        "location_name": a.location_name,
                        "estimated_cost_inr": a.estimated_cost_inr,
                    }
                    for a in d.activities
                ],
            }
            for d in (itinerary.days if itinerary else [])
        ],
    }
