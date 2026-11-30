"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  CloudSun,
  Download,
  ExternalLink,
  IndianRupee,
  Loader2,
  MapPin,
  Plus,
  Send,
  ThumbsUp,
  Trash2,
  Users,
} from "lucide-react";
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface TripDetail {
  id: number;
  title: string;
  destination_name: string;
  start_date: string;
  end_date: string;
  travelers_count: number;
  estimated_budget_inr: number;
  status: string;
}

interface ItineraryData {
  days: Array<{
    id: number;
    day_number: number;
    title: string;
    activities: Array<{
      id: number;
      title: string;
      start_time: string;
      end_time: string;
      location_name: string;
      estimated_cost_inr: number;
      category: string;
    }>;
  }>;
}

interface BudgetSummary {
  total_budget_inr: number;
  estimated_expenses_inr: number;
  actual_expenses_inr: number;
  remaining_balance_inr: number;
  category_breakdown: Array<{ category: string; amount_inr: number }>;
  expenses: Array<{
    id: number;
    title: string;
    category: string;
    amount_inr: number;
    expense_date: string;
  }>;
}

export default function TripWorkspacePage() {
  const { id } = useParams<{ id: string }>();
  const [tab, setTab] = useState<"itinerary" | "budget" | "weather" | "group">("itinerary");
  const [trip, setTrip] = useState<TripDetail | null>(null);
  const [itinerary, setItinerary] = useState<ItineraryData | null>(null);
  const [budget, setBudget] = useState<BudgetSummary | null>(null);
  const [weather, setWeather] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  const [actTitle, setActTitle] = useState("");
  const [actLoc, setActLoc] = useState("");
  const [actCost, setActCost] = useState("500");

  const [expTitle, setExpTitle] = useState("");
  const [expCat, setExpCat] = useState("FOOD");
  const [expAmt, setExpAmt] = useState("1000");

  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteStatus, setInviteStatus] = useState<string | null>(null);

  async function loadAll() {
    setLoading(true);
    try {
      const [t, it, b] = await Promise.all([
        apiRequest<TripDetail>(`/api/v1/trips/${id}`),
        apiRequest<ItineraryData>(`/api/v1/itineraries/trip/${id}`),
        apiRequest<BudgetSummary>(`/api/v1/trips/${id}/budget`),
      ]);
      setTrip(t);
      setItinerary(it);
      setBudget(b);
      const w = await apiRequest<Record<string, unknown>>(
        "/api/v1/weather?lat=28.6139&lng=77.2090"
      );
      setWeather(w);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (id) loadAll();
  }, [id]);

  const handleAddActivity = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest(`/api/v1/itineraries/trip/${id}/days/1/activities`, {
      method: "POST",
      body: JSON.stringify({
        title: actTitle,
        location_name: actLoc,
        estimated_cost_inr: Number(actCost),
      }),
    });
    setActTitle("");
    setActLoc("");
    await loadAll();
  };

  const handleAddExpense = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest(`/api/v1/trips/${id}/expenses`, {
      method: "POST",
      body: JSON.stringify({
        title: expTitle,
        category: expCat,
        amount_inr: Number(expAmt),
        expense_date: trip?.start_date || "2026-12-01",
      }),
    });
    setExpTitle("");
    await loadAll();
  };

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<{ token: string }>(
      `/api/v1/trips/${id}/invitations`,
      {
        method: "POST",
        body: JSON.stringify({ email: inviteEmail, permission: "EDITOR" }),
      }
    );
    setInviteStatus(`Invitation created! Share token: ${res.token}`);
    setInviteEmail("");
  };

  if (loading) {
    return (
      <div className="py-24 flex justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-[#3730A3]" />
      </div>
    );
  }

  if (!trip) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-20 text-center">
        <p className="font-semibold">Trip not found or sign-in required.</p>
        <Link href="/trips">
          <Button variant="primary" className="mt-4">Back to My Trips</Button>
        </Link>
      </div>
    );
  }

  const mapsSearchUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(trip.destination_name)}`;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-6">
      <Link
        href="/trips"
        className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-[#3730A3]"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to My Trips
      </Link>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-5">
        <div>
          <Badge variant="sky">{trip.status}</Badge>
          <h1 className="mt-2 text-3xl font-bold text-[#0F172A]">{trip.title}</h1>
          <p className="text-sm text-slate-600">
            {trip.destination_name} • {trip.start_date} to {trip.end_date} •{" "}
            {trip.travelers_count} Travelers
          </p>
        </div>
        <a href={mapsSearchUrl} target="_blank" rel="noreferrer">
          <Button variant="outline">
            <MapPin className="h-4 w-4 text-[#3730A3]" />
            View Route on Google Maps <ExternalLink className="h-3.5 w-3.5" />
          </Button>
        </a>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2">
        {(
          [
            ["itinerary", "Itinerary & Map"],
            ["budget", "Budget & Expenses"],
            ["weather", "Weather Forecast"],
            ["group", "Group Collaboration"],
          ] as const
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium cursor-pointer ${
              tab === key
                ? "bg-[#3730A3] text-white"
                : "bg-white border border-slate-200 text-slate-700"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "itinerary" && (
        <div className="space-y-6">
          <Card>
            <CardContent className="p-5">
              <form onSubmit={handleAddActivity} className="grid grid-cols-1 gap-3 sm:grid-cols-4">
                <Input
                  required
                  placeholder="Activity title"
                  value={actTitle}
                  onChange={(e) => setActTitle(e.target.value)}
                />
                <Input
                  required
                  placeholder="Location name"
                  value={actLoc}
                  onChange={(e) => setActLoc(e.target.value)}
                />
                <Input
                  type="number"
                  min={0}
                  placeholder="Est. Cost (INR)"
                  value={actCost}
                  onChange={(e) => setActCost(e.target.value)}
                />
                <Button type="submit" variant="primary">
                  <Plus className="h-4 w-4" />
                  Add to Day 1
                </Button>
              </form>
            </CardContent>
          </Card>

          {itinerary?.days.length ? (
            itinerary.days.map((day) => (
              <Card key={day.id}>
                <CardContent className="space-y-3">
                  <h2 className="text-lg font-bold text-[#0F172A]">{day.title}</h2>
                  {day.activities.map((act) => (
                    <div
                      key={act.id}
                      className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50/70 p-3.5"
                    >
                      <div>
                        <p className="font-semibold text-[#0F172A]">{act.title}</p>
                        <p className="text-xs text-slate-500">
                          {act.start_time} – {act.end_time} • {act.location_name} •{" "}
                          {formatCurrency(act.estimated_cost_inr)}
                        </p>
                      </div>
                      <div className="flex gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={async () => {
                            await apiRequest(`/api/v1/activities/${act.id}/vote`, {
                              method: "POST",
                            });
                            await loadAll();
                          }}
                        >
                          <ThumbsUp className="h-3.5 w-3.5" />
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={async () => {
                            await apiRequest(`/api/v1/itineraries/activities/${act.id}`, {
                              method: "DELETE",
                            });
                            await loadAll();
                          }}
                        >
                          <Trash2 className="h-3.5 w-3.5 text-red-600" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </CardContent>
              </Card>
            ))
          ) : (
            <Card>
              <CardContent className="py-10 text-center text-sm text-slate-500">
                No itinerary activities yet. Add one above or generate with AI Planner.
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {tab === "budget" && budget && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Total Budget</p>
                <p className="text-xl font-bold text-[#0F172A]">
                  {formatCurrency(budget.total_budget_inr)}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Estimated Expenses</p>
                <p className="text-xl font-bold text-[#3730A3]">
                  {formatCurrency(budget.estimated_expenses_inr)}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Actual Expenses</p>
                <p className="text-xl font-bold text-[#0EA5E9]">
                  {formatCurrency(budget.actual_expenses_inr)}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <p className="text-xs text-slate-500">Remaining Balance</p>
                <p className="text-xl font-bold text-[#10B981]">
                  {formatCurrency(budget.remaining_balance_inr)}
                </p>
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <Card>
              <CardContent className="space-y-4">
                <h3 className="font-bold text-[#0F172A]">Category Breakdown (INR)</h3>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={budget.category_breakdown}>
                      <XAxis dataKey="category" tick={{ fontSize: 10 }} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="amount_inr" fill="#3730A3" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-[#0F172A]">Add Actual Expense</h3>
                  <a
                    href={`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/v1/trips/${id}/expenses/export`}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-xs font-semibold text-[#3730A3] hover:underline"
                  >
                    <Download className="h-3.5 w-3.5" /> Export CSV
                  </a>
                </div>
                <form onSubmit={handleAddExpense} className="space-y-3">
                  <Input
                    required
                    placeholder="Expense title (e.g., Kedarnath Helicopter / Train)"
                    value={expTitle}
                    onChange={(e) => setExpTitle(e.target.value)}
                  />
                  <div className="grid grid-cols-2 gap-2">
                    <select
                      value={expCat}
                      onChange={(e) => setExpCat(e.target.value)}
                      className="h-10 rounded-xl border border-slate-200 px-3 text-sm"
                    >
                      <option value="TRANSPORTATION">Transportation</option>
                      <option value="ACCOMMODATION">Accommodation</option>
                      <option value="FOOD">Food</option>
                      <option value="ACTIVITIES">Activities</option>
                      <option value="SHOPPING">Shopping</option>
                      <option value="TICKETS">Tickets</option>
                      <option value="MISCELLANEOUS">Miscellaneous</option>
                    </select>
                    <Input
                      type="number"
                      min={1}
                      required
                      value={expAmt}
                      onChange={(e) => setExpAmt(e.target.value)}
                    />
                  </div>
                  <Button type="submit" variant="primary" className="w-full">
                    <IndianRupee className="h-4 w-4" />
                    Record Expense
                  </Button>
                </form>
              </CardContent>
            </Card>
          </div>
        </div>
      )}

      {tab === "weather" && (
        <Card>
          <CardContent className="space-y-3">
            <div className="flex items-center gap-2">
              <CloudSun className="h-6 w-6 text-[#0EA5E9]" />
              <h2 className="text-lg font-bold text-[#0F172A]">
                Weather Forecast ({String(weather?.source || "Open-Meteo")})
              </h2>
            </div>
            <p className="text-sm text-slate-600">
              Forecast Period: {String(weather?.forecast_period || "5-day")} •
              Current Temperature:{" "}
              <strong>
                {String(
                  (weather?.current as Record<string, unknown> | undefined)?.temperature_2m ?? "22"
                )}
                °C
              </strong>
            </p>
          </CardContent>
        </Card>
      )}

      {tab === "group" && (
        <Card>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-2">
              <Users className="h-5 w-5 text-[#3730A3]" />
              <h2 className="text-lg font-bold text-[#0F172A]">
                Invite Friends to Collaborate
              </h2>
            </div>
            <form onSubmit={handleInvite} className="flex flex-col sm:flex-row gap-3">
              <Input
                type="email"
                required
                placeholder="friend@example.com"
                value={inviteEmail}
                onChange={(e) => setInviteEmail(e.target.value)}
              />
              <Button type="submit" variant="primary">
                <Send className="h-4 w-4" />
                Send Invite
              </Button>
            </form>
            {inviteStatus && (
              <p className="rounded-xl bg-emerald-50 p-3 text-xs text-emerald-700">
                {inviteStatus}
              </p>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
