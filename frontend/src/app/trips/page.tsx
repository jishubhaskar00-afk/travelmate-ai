"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Calendar,
  Copy,
  IndianRupee,
  Loader2,
  MapPin,
  Plus,
  Sparkles,
  Trash2,
  Users,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface Trip {
  id: number;
  title: string;
  destination_name: string;
  origin_city: string | null;
  start_date: string;
  end_date: string;
  travelers_count: number;
  estimated_budget_inr: number;
  status: string;
  is_group_trip: boolean;
}

export default function TripsPage() {
  const [trips, setTrips] = useState<Trip[]>([]);
  const [loading, setLoading] = useState(true);
  const [needsAuth, setNeedsAuth] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState("");
  const [destination, setDestination] = useState("");
  const [origin, setOrigin] = useState("Delhi");
  const [startDate, setStartDate] = useState("2026-12-10");
  const [endDate, setEndDate] = useState("2026-12-14");
  const [travelers, setTravelers] = useState("2");
  const [budget, setBudget] = useState("25000");

  async function fetchTrips() {
    setLoading(true);
    try {
      const data = await apiRequest<Trip[]>("/api/v1/trips");
      setTrips(data);
      setNeedsAuth(false);
    } catch {
      setNeedsAuth(true);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchTrips();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiRequest("/api/v1/trips", {
        method: "POST",
        body: JSON.stringify({
          title,
          destination_name: destination,
          origin_city: origin,
          start_date: startDate,
          end_date: endDate,
          travelers_count: Number(travelers),
          estimated_budget_inr: Number(budget),
        }),
      });
      setTitle("");
      setDestination("");
      setShowForm(false);
      await fetchTrips();
    } catch (err) {
      alert(err instanceof Error ? err.message : "Could not create trip");
    }
  };

  const handleDuplicate = async (id: number) => {
    await apiRequest(`/api/v1/trips/${id}/duplicate`, { method: "POST" });
    await fetchTrips();
  };

  const handleDelete = async (id: number) => {
    await apiRequest(`/api/v1/trips/${id}`, { method: "DELETE" });
    await fetchTrips();
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <Badge variant="indigo">Trip Management</Badge>
          <h1 className="mt-2 text-3xl font-bold text-[#0F172A]">My Trips</h1>
          <p className="mt-1 text-sm text-slate-600">
            Manage itineraries, budgets in INR, weather, and group collaboration.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          {!needsAuth && (
            <Button variant="primary" onClick={() => setShowForm((s) => !s)}>
              <Plus className="h-4 w-4" />
              New Trip
            </Button>
          )}
          <Link href="/ai-planner">
            <Button variant="secondary">
              <Sparkles className="h-4 w-4" />
              Plan with AI
            </Button>
          </Link>
        </div>
      </div>

      {showForm && (
        <Card>
          <CardContent className="p-6">
            <form onSubmit={handleCreate} className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <Input
                required
                placeholder="Trip Title (e.g., Char Dham Yatra)"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
              <Input
                required
                placeholder="Destination (e.g., Kedarnath)"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
              />
              <Input
                placeholder="Origin City"
                value={origin}
                onChange={(e) => setOrigin(e.target.value)}
              />
              <Input
                type="date"
                required
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
              <Input
                type="date"
                required
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
              />
              <div className="flex gap-2">
                <Input
                  type="number"
                  min={1}
                  placeholder="Travelers"
                  value={travelers}
                  onChange={(e) => setTravelers(e.target.value)}
                />
                <Input
                  type="number"
                  min={5000}
                  step={1000}
                  placeholder="Budget (INR)"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                />
              </div>
              <div className="sm:col-span-3 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setShowForm(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="primary">
                  Save Trip
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {loading ? (
        <div className="py-20 flex justify-center">
          <Loader2 className="h-7 w-7 animate-spin text-[#3730A3]" />
        </div>
      ) : needsAuth ? (
        <Card>
          <CardContent className="py-16 text-center space-y-4">
            <Calendar className="mx-auto h-10 w-10 text-[#3730A3]" />
            <h2 className="text-xl font-bold text-[#0F172A]">
              Sign in to view and manage your trips
            </h2>
            <p className="text-sm text-slate-600">
              Use your account or the Traveler demo login to create trips, track
              INR expenses, and collaborate with friends.
            </p>
            <Link href="/login">
              <Button variant="primary">Sign In</Button>
            </Link>
          </CardContent>
        </Card>
      ) : trips.length === 0 ? (
        <Card>
          <CardContent className="py-16 text-center space-y-4">
            <Calendar className="mx-auto h-10 w-10 text-[#3730A3]" />
            <h2 className="text-xl font-bold text-[#0F172A]">No trips yet</h2>
            <p className="text-sm text-slate-600">
              Create a trip above or generate a complete schedule with Gemini AI.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {trips.map((trip) => (
            <Card key={trip.id} className="hover:shadow-md transition-shadow">
              <CardContent className="space-y-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <Badge variant="sky">{trip.status}</Badge>
                    <h2 className="mt-2 text-lg font-bold text-[#0F172A]">
                      {trip.title}
                    </h2>
                    <p className="flex items-center gap-1 text-xs text-slate-500">
                      <MapPin className="h-3.5 w-3.5 text-[#3730A3]" />
                      {trip.destination_name}
                    </p>
                  </div>
                  {trip.is_group_trip && <Badge variant="emerald">Group</Badge>}
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs text-slate-600 pt-2 border-t border-slate-100">
                  <span className="flex items-center gap-1">
                    <Calendar className="h-3.5 w-3.5 text-[#0EA5E9]" />
                    {trip.start_date}
                  </span>
                  <span className="flex items-center gap-1">
                    <Users className="h-3.5 w-3.5 text-[#3730A3]" />
                    {trip.travelers_count} Travelers
                  </span>
                  <span className="col-span-2 flex items-center gap-1 font-semibold text-[#10B981]">
                    <IndianRupee className="h-3.5 w-3.5" />
                    Budget: {formatCurrency(trip.estimated_budget_inr)}
                  </span>
                </div>

                <div className="flex items-center justify-between gap-2 pt-2">
                  <Link href={`/trips/${trip.id}`} className="flex-1">
                    <Button variant="primary" size="sm" className="w-full">
                      Open Workspace
                    </Button>
                  </Link>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleDuplicate(trip.id)}
                    title="Duplicate trip"
                  >
                    <Copy className="h-3.5 w-3.5" />
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleDelete(trip.id)}
                    title="Delete trip"
                  >
                    <Trash2 className="h-3.5 w-3.5 text-red-600" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
