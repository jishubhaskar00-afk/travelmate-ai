from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import Budget, Trip, TripMember, User
from app.models.enums import TripPermission, TripStatus
from app.schemas.trip import TripCreateRequest, TripResponse, TripUpdateRequest

router = APIRouter(prefix="/trips", tags=["Trips"])


def get_accessible_trip(trip_id: int, user: User, db: Session, require_edit: bool = False) -> Trip:
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")

    if trip.owner_id == user.id:
        return trip

    membership = (
        db.query(TripMember)
        .filter(TripMember.trip_id == trip_id, TripMember.user_id == user.id)
        .first()
    )
    if not membership:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this trip")

    if require_edit and membership.permission == TripPermission.VIEWER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="View-only permission")

    return trip


@router.get("", response_model=list[TripResponse])
def list_my_trips(
    status_filter: TripStatus | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Trip]:
    member_trip_ids = [
        m.trip_id
        for m in db.query(TripMember).filter(TripMember.user_id == current_user.id).all()
    ]
    query = db.query(Trip).filter(
        or_(Trip.owner_id == current_user.id, Trip.id.in_(member_trip_ids))
    )
    if status_filter:
        query = query.filter(Trip.status == status_filter)
    return query.order_by(desc(Trip.created_at)).all()


@router.post("", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def create_trip(
    payload: TripCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Trip:
    if payload.end_date < payload.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be on or after start date",
        )

    trip = Trip(
        owner_id=current_user.id,
        title=payload.title.strip(),
        destination_name=payload.destination_name.strip(),
        origin_city=payload.origin_city,
        start_date=payload.start_date,
        end_date=payload.end_date,
        travelers_count=payload.travelers_count,
        estimated_budget_inr=payload.estimated_budget_inr,
        currency=payload.currency,
        cover_image_url=payload.cover_image_url
        or "https://images.unsplash.com/photo-1589182373726-e4f658ab50f0?auto=format&fit=crop&w=1000&q=80",
        notes=payload.notes,
        is_group_trip=payload.is_group_trip,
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
            total_budget_inr=payload.estimated_budget_inr,
            estimated_expenses_inr=payload.estimated_budget_inr * 0.85,
        )
    )
    db.commit()
    db.refresh(trip)
    return trip


@router.get("/{trip_id}", response_model=TripResponse)
def get_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Trip:
    return get_accessible_trip(trip_id, current_user, db)


@router.patch("/{trip_id}", response_model=TripResponse)
def update_trip(
    trip_id: int,
    payload: TripUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Trip:
    trip = get_accessible_trip(trip_id, current_user, db, require_edit=True)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(trip, field, value)
    db.commit()
    db.refresh(trip)
    return trip


@router.post("/{trip_id}/duplicate", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
def duplicate_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Trip:
    src = get_accessible_trip(trip_id, current_user, db)
    copy = Trip(
        owner_id=current_user.id,
        title=f"{src.title} (Copy)",
        destination_name=src.destination_name,
        origin_city=src.origin_city,
        start_date=src.start_date,
        end_date=src.end_date,
        travelers_count=src.travelers_count,
        estimated_budget_inr=src.estimated_budget_inr,
        currency=src.currency,
        status=TripStatus.PLANNING,
        cover_image_url=src.cover_image_url,
        notes=src.notes,
        is_group_trip=src.is_group_trip,
    )
    db.add(copy)
    db.flush()
    db.add(TripMember(trip_id=copy.id, user_id=current_user.id, permission=TripPermission.OWNER))
    db.add(Budget(trip_id=copy.id, total_budget_inr=copy.estimated_budget_inr))
    db.commit()
    db.refresh(copy)
    return copy


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    trip = get_accessible_trip(trip_id, current_user, db)
    if trip.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the trip owner can delete this trip",
        )
    db.delete(trip)
    db.commit()
