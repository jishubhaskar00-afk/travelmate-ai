import csv
import io
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.trips import get_accessible_trip
from app.core.database import get_db
from app.core.security import get_current_user
from app.integrations.weather_currency import (
    convert_currency_from_inr,
    fetch_weather_forecast,
)
from app.models.entities import Budget, Expense, Notification, User
from app.models.enums import ExpenseCategory, NotificationType

router = APIRouter(tags=["Budget & Weather"])


class BudgetUpdateRequest(BaseModel):
    total_budget_inr: float = Field(gt=0)
    estimated_expenses_inr: float = Field(ge=0)


class ExpenseCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    category: ExpenseCategory = ExpenseCategory.MISCELLANEOUS
    amount_inr: float = Field(gt=0)
    expense_date: date
    notes: str | None = None


@router.get("/trips/{trip_id}/budget")
def get_trip_budget_summary(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    trip = get_accessible_trip(trip_id, current_user, db)
    budget = db.query(Budget).filter(Budget.trip_id == trip_id).first()
    total_budget = budget.total_budget_inr if budget else trip.estimated_budget_inr
    estimated = budget.estimated_expenses_inr if budget else trip.estimated_budget_inr

    expenses = (
        db.query(Expense)
        .filter(Expense.trip_id == trip_id)
        .order_by(Expense.expense_date.desc())
        .all()
    )
    actual_total = sum(e.amount_inr for e in expenses)
    by_category: dict[str, float] = {cat.value: 0.0 for cat in ExpenseCategory}
    for e in expenses:
        by_category[e.category.value] = by_category.get(e.category.value, 0.0) + e.amount_inr

    return {
        "trip_id": trip_id,
        "total_budget_inr": total_budget,
        "estimated_expenses_inr": estimated,
        "actual_expenses_inr": actual_total,
        "remaining_balance_inr": total_budget - actual_total,
        "category_breakdown": [
            {"category": k, "amount_inr": v} for k, v in by_category.items()
        ],
        "expenses": [
            {
                "id": e.id,
                "title": e.title,
                "category": e.category.value,
                "amount_inr": e.amount_inr,
                "expense_date": e.expense_date.isoformat(),
                "notes": e.notes,
            }
            for e in expenses
        ],
    }


@router.put("/trips/{trip_id}/budget")
def update_trip_budget(
    trip_id: int,
    payload: BudgetUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    get_accessible_trip(trip_id, current_user, db, require_edit=True)
    budget = db.query(Budget).filter(Budget.trip_id == trip_id).first()
    if not budget:
        budget = Budget(trip_id=trip_id, **payload.model_dump())
        db.add(budget)
    else:
        budget.total_budget_inr = payload.total_budget_inr
        budget.estimated_expenses_inr = payload.estimated_expenses_inr
    db.commit()
    return {"status": "updated", "total_budget_inr": budget.total_budget_inr}


@router.post("/trips/{trip_id}/expenses", status_code=status.HTTP_201_CREATED)
def add_expense(
    trip_id: int,
    payload: ExpenseCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    trip = get_accessible_trip(trip_id, current_user, db, require_edit=True)
    expense = Expense(
        trip_id=trip_id,
        paid_by_user_id=current_user.id,
        title=payload.title,
        category=payload.category,
        amount_inr=payload.amount_inr,
        expense_date=payload.expense_date,
        notes=payload.notes,
    )
    db.add(expense)
    db.flush()

    budget = db.query(Budget).filter(Budget.trip_id == trip_id).first()
    limit = budget.total_budget_inr if budget else trip.estimated_budget_inr
    total_spent = sum(
        e.amount_inr for e in db.query(Expense).filter(Expense.trip_id == trip_id).all()
    )
    if total_spent > limit * 0.9:
        db.add(
            Notification(
                user_id=current_user.id,
                notification_type=NotificationType.BUDGET_ALERT,
                title=f"Budget Alert: {trip.title}",
                message=f"Actual expenses (₹{total_spent:,.0f}) have reached 90%+ of your ₹{limit:,.0f} budget.",
            )
        )

    db.commit()
    db.refresh(expense)
    return {"id": expense.id, "title": expense.title, "amount_inr": expense.amount_inr}


@router.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    exp = db.query(Expense).filter(Expense.id == expense_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Expense not found")
    get_accessible_trip(exp.trip_id, current_user, db, require_edit=True)
    db.delete(exp)
    db.commit()


@router.get("/trips/{trip_id}/expenses/export")
def export_expenses_csv(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    get_accessible_trip(trip_id, current_user, db)
    expenses = db.query(Expense).filter(Expense.trip_id == trip_id).all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Title", "Category", "Amount (INR)", "Date", "Notes"])
    for e in expenses:
        writer.writerow([e.id, e.title, e.category.value, e.amount_inr, e.expense_date, e.notes or ""])

    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=trip_{trip_id}_expenses.csv"},
    )


@router.get("/weather")
async def get_weather(
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
) -> dict:
    return await fetch_weather_forecast(lat, lng)


@router.get("/currency/convert")
async def convert_currency(
    amount_inr: float = Query(..., ge=0),
    to: str = Query(default="USD", min_length=3, max_length=3),
) -> dict:
    return await convert_currency_from_inr(amount_inr, to)
