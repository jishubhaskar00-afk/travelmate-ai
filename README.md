# TravelMate AI — Smart Travel Planning Platform

A full-stack AI-powered travel planning SaaS platform built with **Next.js (App Router, TypeScript, Tailwind CSS)** and **FastAPI (Python, SQLAlchemy, Pydantic, Google Gemini API)**.

## Key Features
- **Indian & Global Destination Discovery**: Includes all **12 Jyotirlingas**, **Uttarakhand Char Dham** (Yamunotri, Gangotri, Kedarnath, Badrinath), and iconic Indian destinations with INR budgets from **₹5,000 to ₹5,00,000**.
- **AI Travel Planner & Chatbot**: Structured day-by-day itinerary generation and interactive chat via Google Gemini API (with deterministic fallback when no API key is configured).
- **Trip Management & Smart Itineraries**: Create, duplicate, edit, and organize trips with daily schedules, activity voting, and Google Maps links.
- **Budget & Weather**: Track INR expenses across 7 categories with Recharts analytics, CSV export, live Open-Meteo weather forecasts, and ExchangeRate currency conversion.
- **Group Collaboration & RBAC**: Traveler, Trip Organizer, and Admin roles, trip invitations, notifications, WebSocket live sync, and Admin analytics dashboard.

## Local Setup (Windows PowerShell)

### 1. Backend (FastAPI)
```powershell
cd D:\travelmate-ai\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend (Next.js)
```powershell
cd D:\travelmate-ai\frontend
npm run dev
```
App URL: `http://localhost:3000`

### 3. Demo Accounts
- **Traveler**: `traveler@travelmate.ai` / `Traveler@123`
- **Trip Organizer**: `organizer@travelmate.ai` / `Organizer@123`
- **Admin**: `admin@travelmate.ai` / `Admin@123`

## Docker Deployment
Copy `.env.example` to `.env`, configure your `GEMINI_API_KEY`, `SECRET_KEY`, and `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY`, then run:
```bash
docker compose up --build
```
