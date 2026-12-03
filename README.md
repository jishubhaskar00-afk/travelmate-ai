# TravelMate AI — Smart Travel Planning Platform

**TravelMate AI** is a full-stack, AI-powered travel planning SaaS platform designed for discovering Indian and global destinations, generating personalized multi-day itineraries with Google Gemini, managing INR (`₹`) budgets with Splitwise-style group settlements, and collaborating in real time.

---

## Key Highlights

- **India-First Spiritual & Iconic Circuits**: Curated data for all **12 Jyotirlingas**, **Uttarakhand Char Dham** (Yamunotri, Gangotri, Kedarnath, Badrinath), and iconic Indian destinations with budgets ranging from **₹5,000 to ₹5,00,000**.
- **AI-Powered Itinerary & Chat**: Structured day-by-day trip generation, multi-city circuit planning, single-day regeneration, and conversational travel assistance powered by **Google Gemini API** (with deterministic fallback when no key is set).
- **Splitwise-Style Group Expense Settlement**: Track expenses across 7 categories in INR (`₹`), visualize spending with Recharts, export CSVs, and auto-calculate net group balances ("who owes whom").
- **Interactive Maps & Live Weather**: Embedded Google Maps / OpenStreetMap views with numbered activity pins, live 5-day Open-Meteo weather forecasts, and ExchangeRate-API currency conversion.
- **Real-Time Group Collaboration & Sharing**: WebSocket live activity feed (`/ws/trips/{trip_id}`), role-based access control (`TRAVELER`, `TRIP_ORGANIZER`, `ADMIN`), public read-only `/share/[token]` links, and printable/PDF trip exports.

---

## Features

1. **Modern Travel Homepage & Discovery (`/`, `/explore`, `/destinations`, `/destinations/[slug]`)**
   - Hero search bar with destination, departure city, dates, travelers, and INR budget tiers (`₹5,000` – `₹5,00,000`).
   - Filter by circuit (`12-jyotirlinga`, `char-dham`, `india-iconic`), category, INR budget range, weather preference, and sort order.
   - Sequential Uttarakhand Char Dham route guide, altitude & biometric registration reminders, and Train/Cab INR fare estimator.
   - Save destinations to a personal **Wishlist** synced to `/dashboard`.

2. **AI Travel Planner & Travel Assistant (`/ai-planner`)**
   - Multi-city circuit stops (`Haridwar, Kedarnath, Badrinath`), travel styles (`Budget`, `Adventure`, `Luxury`, `Family`, `Solo`, `Cultural`, `Balanced`), and automatic saving to **My Trips**.
   - Sticky **AI Travel Assistant** chat with session history and suggested follow-ups.

3. **Trip Workspace (`/trips`, `/trips/[id]`, `/share/[token]`)**
   - **Itinerary & Map**: Add/delete/vote on activities, **Regenerate Day** with AI, and view locations on an interactive map.
   - **Budget & Splitwise**: Budget summary cards, Recharts category breakdown, CSV export, and automatic group settlement transfers.
   - **Checklist & Permits**: Auto-generated weather/terrain-aware packing & yatra permit checklists.
   - **Weather & Group Collaboration**: Live Open-Meteo weather, email invitations, WebSocket live updates, WhatsApp/public share links, and Print/Save PDF.

4. **User & Admin Dashboards (`/dashboard`, `/admin`)**
   - Personalized traveler dashboard with Saved Destinations wishlist and Notifications.
   - Admin analytics dashboard (`total_users`, `total_trips`, `total_destinations`, `active_group_trips`) and user activation management.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 16 (App Router, Turbopack), React 19, TypeScript, Tailwind CSS v4, Lucide React, Framer Motion, React Hook Form, Zod, Recharts |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0, Alembic, WebSockets, HTTPX |
| **Database** | PostgreSQL 16 (production / Docker) & SQLite (zero-config local dev) |
| **AI & External APIs** | Google Gemini API (`gemini-2.0-flash`), Google Maps Embed / OpenStreetMap, Open-Meteo Weather API, ExchangeRate-API |
| **Auth & Security** | JWT (`python-jose`), `bcrypt` (`passlib`), Role-Based Access Control (`TRAVELER`, `TRIP_ORGANIZER`, `ADMIN`), Security Headers Middleware |
| **Testing & DevOps** | Pytest, Docker, Docker Compose, GitHub Actions CI |

---

## System Architecture

```mermaid
flowchart LR
    Client["Next.js App Router Frontend (Port 3000)"] -->|"REST JSON + JWT"| API["FastAPI Backend (Port 8000)"]
    Client -->|"WebSocket (/ws/trips/{id})"| WS["FastAPI WebSocket Hub"]
    API --> DB[("PostgreSQL 16 / SQLite + SQLAlchemy")]
    API --> Gemini["Google Gemini API (Planner & Chat)"]
    API --> Weather["Open-Meteo & ExchangeRate APIs"]
    Client --> Maps["Google Maps / OpenStreetMap Embed"]
```

---

## Project Structure

```text
travelmate-ai/
├── .github/
│   └── workflows/
│       └── ci.yml                 # GitHub Actions CI (Pytest + Next.js build)
├── backend/
│   ├── alembic/                   # Database migrations
│   ├── app/
│   │   ├── ai/                    # Gemini AI planner & chat service
│   │   ├── api/                   # REST & WebSocket routers (auth, destinations, trips, ai, itineraries, budget_weather, checklist_share, collaboration, admin)
│   │   ├── core/                  # Config, database engine, JWT & RBAC security
│   │   ├── integrations/          # Open-Meteo weather & ExchangeRate currency clients
│   │   ├── models/                # SQLAlchemy ORM models & enums
│   │   ├── schemas/               # Pydantic v2 request/response schemas
│   │   ├── seeds/                 # 12 Jyotirlingas, Char Dham & India destination seeds
│   │   └── main.py                # FastAPI entrypoint, CORS, security headers, lifespan seeding
│   ├── tests/                     # Pytest integration & RBAC test suites
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   └── images/                # Local destination & pilgrimage photography
│   ├── src/
│   │   ├── app/                   # App Router pages (/, /explore, /destinations, /trips, /ai-planner, /dashboard, /admin, /login, /register, /share/[token])
│   │   ├── components/            # Reusable UI, layout, homepage & InteractiveMap components
│   │   ├── data/                  # Homepage destination previews & categories
│   │   └── lib/                   # Typed API client & INR currency utilities
│   ├── Dockerfile
│   ├── next.config.ts
│   └── package.json
├── images/                        # Source destination image assets
├── .env.example                   # Environment variable template
├── .gitignore
├── docker-compose.yml             # Postgres, Redis, FastAPI, and Next.js stack
└── README.md
```

---

## Developer, Privacy & Security

- **Zero Hardcoded Secrets**: All API keys (`GEMINI_API_KEY`, `SECRET_KEY`, `DATABASE_URL`, `GOOGLE_MAPS_SERVER_API_KEY`) are loaded strictly from `.env` via Pydantic `BaseSettings`. `.env` and `*.db` are excluded in `.gitignore`.
- **Backend AI Proxy**: All Google Gemini requests are routed through the FastAPI backend so private AI keys are never exposed to browser clients.
- **Password & Token Security**: Passwords are hashed using `bcrypt`; sessions use signed JWT bearer tokens with expiration and active-account verification.
- **Role-Based Access Control (RBAC)**:
  - Public registration cannot self-assign `ADMIN` privileges.
  - Private trips, budgets, checklists, and invitations enforce owner/member permissions (`OWNER`, `ADMIN`, `EDITOR`, `VIEWER`).
  - Admin endpoints (`/api/v1/admin/*`) strictly require `UserRole.ADMIN`.
- **HTTP Security Headers**: FastAPI attaches `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin` on every response.
- **Honest AI & Pricing Disclaimers**: AI-generated itineraries and transit/hotel estimates are clearly labeled as estimates in INR (`₹`) and never fabricate confirmed bookings or live ticket availability.

---

## Local Setup (Windows PowerShell)

### 1. Environment Configuration
Copy `.env.example` to `.env` in `D:\travelmate-ai\` and add your `GEMINI_API_KEY` (and optional `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY`).

### 2. Start Backend (FastAPI)
```powershell
cd D:\travelmate-ai\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- API Docs: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`

### 3. Start Frontend (Next.js)
```powershell
cd D:\travelmate-ai\frontend
npm run dev
```
- App URL: `http://localhost:3000`

### 4. Demo Accounts
- **Traveler**: `traveler@travelmate.ai` / `Traveler@123`
- **Trip Organizer**: `organizer@travelmate.ai` / `Organizer@123`
- **Admin**: `admin@travelmate.ai` / `Admin@123`

---

## Testing & Verification

### Backend Tests (Pytest)
```powershell
D:\travelmate-ai\backend\.venv\Scripts\python.exe -m pytest D:\travelmate-ai\backend\tests -v
```

### Frontend Production Build
```powershell
npm --prefix D:\travelmate-ai\frontend run build
```

---

## Docker Deployment
```bash
cp .env.example .env
docker compose up --build
```
