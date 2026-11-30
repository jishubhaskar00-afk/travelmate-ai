import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402


def _get_token(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_trips_ai_itinerary_budget_and_collaboration():
    with TestClient(app) as client:
        token = _get_token(client, "traveler@travelmate.ai", "Traveler@123")
        headers = {"Authorization": f"Bearer {token}"}

        # 1. Create trip
        trip_res = client.post(
            "/api/v1/trips",
            headers=headers,
            json={
                "title": "Char Dham Yatra 2026",
                "destination_name": "Kedarnath & Badrinath",
                "origin_city": "Delhi",
                "start_date": "2026-05-15",
                "end_date": "2026-05-21",
                "travelers_count": 4,
                "estimated_budget_inr": 65000,
                "is_group_trip": True,
            },
        )
        assert trip_res.status_code == 201
        trip_id = trip_res.json()["id"]

        # 2. Update trip status
        patch_res = client.patch(
            f"/api/v1/trips/{trip_id}",
            headers=headers,
            json={"status": "UPCOMING"},
        )
        assert patch_res.status_code == 200
        assert patch_res.json()["status"] == "UPCOMING"

        # 3. Duplicate trip
        dup_res = client.post(f"/api/v1/trips/{trip_id}/duplicate", headers=headers)
        assert dup_res.status_code == 201
        dup_id = dup_res.json()["id"]

        # 4. Add itinerary activity & reorder
        act_res = client.post(
            f"/api/v1/itineraries/trip/{trip_id}/days/1/activities",
            headers=headers,
            json={
                "title": "Haridwar Ganga Aarti",
                "location_name": "Har Ki Pauri",
                "estimated_cost_inr": 500,
            },
        )
        assert act_res.status_code == 201

        itin_res = client.get(f"/api/v1/itineraries/trip/{trip_id}", headers=headers)
        assert itin_res.status_code == 200
        assert len(itin_res.json()["days"]) == 1

        # 5. Add expense & check budget + CSV export
        exp_res = client.post(
            f"/api/v1/trips/{trip_id}/expenses",
            headers=headers,
            json={
                "title": "Tempo Traveller Advance",
                "category": "TRANSPORTATION",
                "amount_inr": 12000,
                "expense_date": "2026-05-15",
            },
        )
        assert exp_res.status_code == 201

        budget_res = client.get(f"/api/v1/trips/{trip_id}/budget", headers=headers)
        assert budget_res.status_code == 200
        assert budget_res.json()["actual_expenses_inr"] == 12000
        assert budget_res.json()["remaining_balance_inr"] == 53000

        csv_res = client.get(f"/api/v1/trips/{trip_id}/expenses/export", headers=headers)
        assert csv_res.status_code == 200
        assert "Tempo Traveller Advance" in csv_res.text

        # 6. Group invitation & acceptance by organizer
        inv_res = client.post(
            f"/api/v1/trips/{trip_id}/invitations",
            headers=headers,
            json={"email": "organizer@travelmate.ai", "permission": "EDITOR"},
        )
        assert inv_res.status_code == 201
        inv_token = inv_res.json()["token"]

        org_token = _get_token(client, "organizer@travelmate.ai", "Organizer@123")
        acc_res = client.post(
            f"/api/v1/invitations/{inv_token}/accept",
            headers={"Authorization": f"Bearer {org_token}"},
        )
        assert acc_res.status_code == 200

        # 7. AI Planner & Chat
        ai_plan = client.post(
            "/api/v1/ai/plan",
            headers=headers,
            json={
                "origin_city": "Kolkata",
                "destination": "Darjeeling",
                "start_date": "2026-12-10",
                "end_date": "2026-12-13",
                "travelers_count": 2,
                "total_budget_inr": 22000,
                "save_to_trip": True,
            },
        )
        assert ai_plan.status_code == 200
        assert len(ai_plan.json()["days"]) == 4
        assert ai_plan.json()["saved_trip_id"] is not None

        chat_res = client.post(
            "/api/v1/ai/chat",
            headers=headers,
            json={"message": "Suggest a budget trip under 5000"},
        )
        assert chat_res.status_code == 200
        assert len(chat_res.json()["reply"]) > 20

        # 8. Delete duplicated trip
        del_res = client.delete(f"/api/v1/trips/{dup_id}", headers=headers)
        assert del_res.status_code == 204


def test_admin_rbac_and_stats():
    with TestClient(app) as client:
        trav_token = _get_token(client, "traveler@travelmate.ai", "Traveler@123")
        forbidden = client.get(
            "/api/v1/admin/stats",
            headers={"Authorization": f"Bearer {trav_token}"},
        )
        assert forbidden.status_code == 403

        admin_token = _get_token(client, "admin@travelmate.ai", "Admin@123")
        stats = client.get(
            "/api/v1/admin/stats",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert stats.status_code == 200
        assert stats.json()["total_destinations"] >= 20
