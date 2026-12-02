from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    Destination,
    DestinationCategory,
    SavedDestination,
    User,
)
from app.schemas.destination import (
    CategoryResponse,
    DestinationDetailResponse,
    DestinationSummaryResponse,
)

router = APIRouter(tags=["Destinations"])


def _compute_india_intelligence(dest: Destination) -> dict:
    circuit = dest.circuit_tag or ""
    if "char-dham" in circuit:
        season_badge = "Char Dham Window (May–Oct)"
        altitude_note = "High-altitude Himalayan zone (3,100m – 3,583m). Acclimatize & carry warm layers."
        registration_note = "Mandatory Uttarakhand Char Dham biometric/online registration required before travel."
    elif "12-jyotirlinga" in circuit:
        season_badge = "Shravan & Maha Shivratri Peak"
        altitude_note = "Mild elevation; expect heavy temple queues during Shravan Mondays & festivals."
        registration_note = "Check official temple trust portal for VIP/Bhasma Aarti slot booking."
    elif dest.weather_preference == "Cold":
        season_badge = "Summer & Early Autumn Window"
        altitude_note = "Mountain terrain; check road/pass status before departure."
        registration_note = None
    else:
        season_badge = "Oct–Mar Peak Season"
        altitude_note = None
        registration_note = None

    transit_estimates = [
        {
            "mode": "Indian Railways (Sleeper / 3AC)",
            "estimate_inr": "₹450 – ₹1,850 (Est.)",
            "notes": f"Via nearest junction mentioned in local transit for {dest.city}.",
        },
        {
            "mode": "Vande Bharat / Chair Car",
            "estimate_inr": "₹950 – ₹2,400 (Est.)",
            "notes": "Fast intercity rail option on major trunk corridors.",
        },
        {
            "mode": "Shared Jeep / State Bus",
            "estimate_inr": "₹250 – ₹900 (Est.)",
            "notes": "Last-mile hill or temple corridor connectivity.",
        },
        {
            "mode": "Private Cab / Outstation Taxi",
            "estimate_inr": "₹2,800 – ₹6,500 / day (Est.)",
            "notes": "Recommended for family & Char Dham multi-stop routes.",
        },
    ]
    return {
        "season_badge": season_badge,
        "altitude_note": altitude_note,
        "registration_note": registration_note,
        "transit_estimates": transit_estimates,
    }


@router.get("/categories", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)) -> list[DestinationCategory]:
    return db.query(DestinationCategory).order_by(asc(DestinationCategory.name)).all()


@router.get("/destinations", response_model=list[DestinationSummaryResponse])
def list_destinations(
    q: str | None = Query(default=None, description="Search name, city, state, or country"),
    category: str | None = Query(default=None, description="Category name or slug"),
    circuit: str | None = Query(default=None, description="e.g. 12-jyotirlinga, char-dham, india-iconic"),
    min_budget: int | None = Query(default=None, ge=0),
    max_budget: int | None = Query(default=None, ge=0),
    weather: str | None = Query(default=None),
    sort: str = Query(default="recommended", pattern="^(recommended|popularity|alphabetical|budget_asc|budget_desc)$"),
    db: Session = Depends(get_db),
) -> list[Destination]:
    query = db.query(Destination).options(joinedload(Destination.category))

    if q:
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Destination.name.ilike(term),
                Destination.city.ilike(term),
                Destination.state_or_region.ilike(term),
                Destination.country.ilike(term),
                Destination.short_description.ilike(term),
            )
        )

    if category:
        query = query.join(DestinationCategory).filter(
            or_(
                DestinationCategory.name.ilike(category),
                DestinationCategory.slug.ilike(category),
            )
        )

    if circuit:
        query = query.filter(Destination.circuit_tag.ilike(f"%{circuit}%"))

    if min_budget is not None:
        query = query.filter(Destination.estimated_budget_inr >= min_budget)

    if max_budget is not None:
        query = query.filter(Destination.estimated_budget_inr <= max_budget)

    if weather:
        query = query.filter(Destination.weather_preference.ilike(weather))

    if sort == "popularity":
        query = query.order_by(desc(Destination.popularity_score))
    elif sort == "alphabetical":
        query = query.order_by(asc(Destination.name))
    elif sort == "budget_asc":
        query = query.order_by(asc(Destination.estimated_budget_inr))
    elif sort == "budget_desc":
        query = query.order_by(desc(Destination.estimated_budget_inr))
    else:
        query = query.order_by(desc(Destination.is_featured), desc(Destination.rating))

    return query.all()


@router.get("/destinations/saved/me", response_model=list[DestinationSummaryResponse])
def list_saved_destinations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Destination]:
    saved_ids = [
        s.destination_id
        for s in db.query(SavedDestination).filter(SavedDestination.user_id == current_user.id).all()
    ]
    if not saved_ids:
        return []
    return (
        db.query(Destination)
        .options(joinedload(Destination.category))
        .filter(Destination.id.in_(saved_ids))
        .all()
    )


@router.post("/destinations/{slug}/save", status_code=status.HTTP_201_CREATED)
def save_destination(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    dest = db.query(Destination).filter(Destination.slug == slug).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    existing = (
        db.query(SavedDestination)
        .filter(
            SavedDestination.user_id == current_user.id,
            SavedDestination.destination_id == dest.id,
        )
        .first()
    )
    if not existing:
        db.add(SavedDestination(user_id=current_user.id, destination_id=dest.id))
        db.commit()
    return {"status": "saved", "slug": slug}


@router.delete("/destinations/{slug}/save", status_code=status.HTTP_200_OK)
def unsave_destination(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    dest = db.query(Destination).filter(Destination.slug == slug).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    db.query(SavedDestination).filter(
        SavedDestination.user_id == current_user.id,
        SavedDestination.destination_id == dest.id,
    ).delete()
    db.commit()
    return {"status": "removed", "slug": slug}


@router.get("/destinations/{slug}", response_model=DestinationDetailResponse)
def get_destination_detail(slug: str, db: Session = Depends(get_db)) -> dict:
    dest = (
        db.query(Destination)
        .options(
            joinedload(Destination.category),
            joinedload(Destination.attractions),
            joinedload(Destination.hotels),
        )
        .filter(Destination.slug == slug)
        .first()
    )
    if not dest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found",
        )
    intel = _compute_india_intelligence(dest)
    base = DestinationDetailResponse.model_validate(dest).model_dump()
    base.update(intel)
    return base
