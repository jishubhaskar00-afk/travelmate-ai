from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_role
from app.models.entities import Destination, DestinationCategory, Trip, User
from app.models.enums import UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def get_admin_stats(
    _: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
    total_users = db.query(User).count()
    total_trips = db.query(Trip).count()
    total_destinations = db.query(Destination).count()
    total_categories = db.query(DestinationCategory).count()
    active_group_trips = db.query(Trip).filter(Trip.is_group_trip.is_(True)).count()

    top_dests = (
        db.query(Destination)
        .order_by(desc(Destination.popularity_score))
        .limit(5)
        .all()
    )

    return {
        "total_users": total_users,
        "total_trips": total_trips,
        "total_destinations": total_destinations,
        "total_categories": total_categories,
        "active_group_trips": active_group_trips,
        "popular_destinations": [
            {
                "slug": d.slug,
                "name": d.name,
                "state": d.state_or_region,
                "popularity_score": d.popularity_score,
                "estimated_budget_inr": d.estimated_budget_inr,
            }
            for d in top_dests
        ],
    }


@router.get("/users")
def list_users(
    _: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> list[dict]:
    users = db.query(User).order_by(desc(User.created_at)).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role.value,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


@router.patch("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    admin_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
    if user_id == admin_user.id:
        raise HTTPException(status_code=400, detail="Cannot deactivate your own admin account")
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    u.is_active = not u.is_active
    db.commit()
    return {"id": u.id, "is_active": u.is_active}
