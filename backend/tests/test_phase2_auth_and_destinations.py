import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app  # noqa: E402


def test_destinations_circuits_and_budgets():
    with TestClient(app) as client:
        jyotirlingas = client.get("/api/v1/destinations?circuit=12-jyotirlinga")
        assert jyotirlingas.status_code == 200
        assert len(jyotirlingas.json()) == 12

        char_dham = client.get("/api/v1/destinations?circuit=char-dham")
        assert char_dham.status_code == 200
        assert len(char_dham.json()) == 4

        budget_5k_to_10k = client.get("/api/v1/destinations?min_budget=5000&max_budget=10000")
        assert budget_5k_to_10k.status_code == 200
        assert len(budget_5k_to_10k.json()) >= 5

        detail = client.get("/api/v1/destinations/kedarnath-dham")
        assert detail.status_code == 200
        data = detail.json()
        assert data["name"] == "Kedarnath Dham & Jyotirlinga"
        assert len(data["attractions"]) > 0
        assert len(data["hotels"]) > 0


def test_auth_register_login_and_me():
    with TestClient(app) as client:
        res = client.post(
            "/api/v1/auth/register",
            json={
                "email": "pytest_user@travelmate.ai",
                "full_name": "Pytest Traveler",
                "password": "StrongPassword123",
            },
        )
        assert res.status_code in (201, 409)

        login_res = client.post(
            "/api/v1/auth/login",
            json={
                "email": "pytest_user@travelmate.ai",
                "password": "StrongPassword123",
            },
        )
        assert login_res.status_code == 200
        token = login_res.json()["access_token"]

        me_res = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert me_res.status_code == 200
        assert me_res.json()["email"] == "pytest_user@travelmate.ai"
