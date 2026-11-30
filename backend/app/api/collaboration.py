import secrets
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.trips import get_accessible_trip
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import (
    ActivityVote,
    ItineraryActivity,
    Notification,
    TripInvitation,
    TripMember,
    User,
)
from app.models.enums import InvitationStatus, NotificationType, TripPermission

router = APIRouter(tags=["Collaboration & Notifications"])


class ConnectionManager:
    def __init__(self) -> None:
        self.rooms: dict[int, list[WebSocket]] = {}

    async def connect(self, trip_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(trip_id, []).append(websocket)

    def disconnect(self, trip_id: int, websocket: WebSocket) -> None:
        if trip_id in self.rooms and websocket in self.rooms[trip_id]:
            self.rooms[trip_id].remove(websocket)

    async def broadcast(self, trip_id: int, message: dict) -> None:
        for ws in self.rooms.get(trip_id, []):
            await ws.send_json(message)


ws_manager = ConnectionManager()


class InviteRequest(BaseModel):
    email: EmailStr
    permission: TripPermission = TripPermission.EDITOR


@router.post("/trips/{trip_id}/invitations", status_code=status.HTTP_201_CREATED)
def invite_member(
    trip_id: int,
    payload: InviteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    trip = get_accessible_trip(trip_id, current_user, db, require_edit=True)
    token = secrets.token_urlsafe(24)
    inv = TripInvitation(
        trip_id=trip_id,
        invited_email=payload.email.lower(),
        token=token,
        permission=payload.permission,
    )
    db.add(inv)
    trip.is_group_trip = True

    invited_user = db.query(User).filter(User.email == payload.email.lower()).first()
    if invited_user:
        db.add(
            Notification(
                user_id=invited_user.id,
                notification_type=NotificationType.INVITATION,
                title=f"Trip Invitation: {trip.title}",
                message=f"{current_user.full_name} invited you to collaborate on {trip.title}.",
            )
        )

    db.commit()
    return {"token": token, "invited_email": inv.invited_email, "status": inv.status.value}


@router.post("/invitations/{token}/accept")
def accept_invitation(
    token: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    inv = db.query(TripInvitation).filter(TripInvitation.token == token).first()
    if not inv or inv.status != InvitationStatus.PENDING:
        raise HTTPException(status_code=404, detail="Valid pending invitation not found")

    existing = (
        db.query(TripMember)
        .filter(TripMember.trip_id == inv.trip_id, TripMember.user_id == current_user.id)
        .first()
    )
    if not existing:
        db.add(
            TripMember(
                trip_id=inv.trip_id,
                user_id=current_user.id,
                permission=inv.permission,
            )
        )
    inv.status = InvitationStatus.ACCEPTED
    db.commit()
    return {"status": "accepted", "trip_id": inv.trip_id}


@router.post("/activities/{activity_id}/vote")
def vote_activity(
    activity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    act = db.query(ItineraryActivity).filter(ItineraryActivity.id == activity_id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Activity not found")
    get_accessible_trip(act.day.itinerary.trip_id, current_user, db)

    existing = (
        db.query(ActivityVote)
        .filter(
            ActivityVote.activity_id == activity_id,
            ActivityVote.user_id == current_user.id,
        )
        .first()
    )
    if existing:
        db.delete(existing)
        voted = False
    else:
        db.add(ActivityVote(activity_id=activity_id, user_id=current_user.id, vote_value=1))
        voted = True
    db.commit()

    count = db.query(ActivityVote).filter(ActivityVote.activity_id == activity_id).count()
    return {"activity_id": activity_id, "voted": voted, "votes_count": count}


@router.get("/notifications")
def list_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(desc(Notification.created_at))
        .limit(30)
        .all()
    )
    return [
        {
            "id": n.id,
            "type": n.notification_type.value,
            "title": n.title,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in rows
    ]


@router.patch("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    n = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == current_user.id)
        .first()
    )
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")
    n.is_read = True
    db.commit()
    return {"status": "read"}


@router.websocket("/ws/trips/{trip_id}")
async def trip_collaboration_ws(websocket: WebSocket, trip_id: int) -> None:
    await ws_manager.connect(trip_id, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            await ws_manager.broadcast(trip_id, payload)
    except WebSocketDisconnect:
        ws_manager.disconnect(trip_id, websocket)
