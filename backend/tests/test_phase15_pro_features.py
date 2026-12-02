import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_wishlist_and_india_intelligence():
    with TestClient(app) as client:
        token = _login(client, "traveler@travelmate.ai", "Traveler@123")
        headers = {"Authorization": f"Bearer {token}"}

        # Detail includes India intelligence & transit estimates
        detail = client.get("/api/v1/destinations/kedarnath-dham")
        assert detail.status_code == 200
        body = detail.json()
        assert body["season_badge"] is not None
        assert body["registration_note"] is not None
        assert len(body["transit_estimates"]) >= 3

        # Save & fetch wishlist
        save_res = client.post("/api/v1/destinations/kedarnath-dham/save", headers=headers)
        assert save_res.status_code == 201
        saved = client.get("/api/v1/destinations/saved/me", headers=headers)
        assert saved.status_code == 200
        assert any(d["slug"] == "kedarnath-dham" for d in saved.json())

        unsave_res = client.delete("/api/v1/destinations/kedarnath-dham/save", headers=headers)
        assert unsave_res.status_code == 200


def test_multicity_ai_regenerate_checklist_settlement_and_share():
    with TestClient(app) as client:
        trav_token = _login(client, "traveler@travelmate.ai", "Traveler@123")
        org_token = _login(client, "organizer@travelmate.ai", "Organizer@123")
        trav_headers = {"Authorization": f"Bearer {trav_token}"}
        org_headers = {"Authorization": f"Bearer {org_token}"}

        # Multi-city AI plan
        plan = client.post(
            "/api/v1/ai/plan",
            headers=trav_headers,
            json={
                "origin_city": "Delhi",
                "destination": "Uttarakhand Char Dham",
                "stops": ["Haridwar", "Kedarnath", "Badrinath"],
                "start_date": "2026-05-15",
                "end_date": "2026-05-17",
                "travelers_count": 2,
                "total_budget_inr": 30000,
                "save_to_trip": True,
            },
        )
        assert plan.status_code == 200
        trip_id = plan.json()["saved_trip_id"]
        assert trip_id is not None

        # Regenerate Day 2
        regen = client.post(
            f"/api/v1/ai/trips/{trip_id}/days/2/regenerate?focus=Temple+Darshan",
            headers=trav_headers,
        )
        assert regen.status_code == 200
        assert "Temple Darshan" in regen.json()["title"]

        # Auto-generate checklist
        chk = client.post(
            f"/api/v1/trips/{trip_id}/checklist/auto-generate",
            headers=trav_headers,
        )
        assert chk.status_code == 201
        assert len(chk.json()) >= 4

        # Invite organizer & accept so we have 2 members for Splitwise settlement
        inv = client.post(
            f"/api/v1/trips/{trip_id}/invitations",
            headers=trav_headers,
            json={"email": "organizer@travelmate.ai", "permission": "EDITOR"},
        )
        assert inv.status_code == 201
        acc = client.post(
            f"/api/v1/invitations/{inv.json()['token']}/accept",
            headers=org_headers,
        )
        assert acc.status_code == 200

        # Traveler pays ₹4,000 shared equally between 2 members -> organizer owes traveler ₹2,000
        exp = client.post(
            f"/api/v1/trips/{trip_id}/expenses",
            headers=trav_headers,
            json={
                "title": "Shared Tempo Traveller",
                "category": "TRANSPORTATION",
                "amount_inr": 4000,
                "expense_date": "2026-05-15",
            },
        )
        assert exp.status_code == 201

        settlement = client.get(
            f"/api/v1/trips/{trip_id}/expenses/settlement",
            headers=trav_headers,
        )
        assert settlement.status_code == 200
        transfers = settlement.json()["transfers"]
        assert len(transfers) == 1
        assert transfers[0]["amount_inr"] == 2000.0

        # Public share link (no auth required to view)
        share = client.post(f"/api/v1/trips/{trip_id}/share", headers=trav_headers)
        assert share.status_code == 201
        share_token = share.json()["token"]

        public_view = client.get(f"/api/v1/share/{share_token}")
        assert public_view.status_code == 200
        assert public_view.json()["destination_name"] == "Uttarakhand Char Dham"
        assert len(public_view.json()["days"]) == 3
