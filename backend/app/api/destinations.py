from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.models.entities import Destination, DestinationCategory
from app.schemas.destination import (
    CategoryResponse,
    DestinationDetailResponse,
    DestinationSummaryResponse,
)

router = APIRouter(tags=["Destinations"])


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


@router.get("/destinations/{slug}", response_model=DestinationDetailResponse)
def get_destination_detail(slug: str, db: Session = Depends(get_db)) -> Destination:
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
    return dest
