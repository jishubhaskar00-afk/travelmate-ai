"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Calendar,
  IndianRupee,
  MapPin,
  Navigation,
  Search,
  Sparkles,
  Users,
} from "lucide-react";
import { Button } from "@/components/ui/button";

export function HeroSearch() {
  const router = useRouter();
  const [destination, setDestination] = useState("");
  const [departure, setDeparture] = useState("");
  const [dates, setDates] = useState("");
  const [travelers, setTravelers] = useState("2");
  const [budgetRange, setBudgetRange] = useState("5000-500000");

  const handleSearchDestinations = (e: React.FormEvent) => {
    e.preventDefault();
    const params = new URLSearchParams();
    if (destination.trim()) params.set("q", destination.trim());
    if (budgetRange && budgetRange !== "all") {
      const [minB, maxB] = budgetRange.split("-");
      if (minB) params.set("minBudget", minB);
      if (maxB) params.set("maxBudget", maxB);
    }
    router.push(`/explore?${params.toString()}`);
  };

  const handlePlanWithAI = () => {
    const params = new URLSearchParams();
    if (destination.trim()) params.set("destination", destination.trim());
    if (departure.trim()) params.set("origin", departure.trim());
    if (dates.trim()) params.set("dates", dates.trim());
    if (travelers) params.set("travelers", travelers);
    if (budgetRange && budgetRange !== "all") {
      const [, maxB] = budgetRange.split("-");
      if (maxB) params.set("budget", maxB);
    }
    router.push(`/ai-planner?${params.toString()}`);
  };

  return (
    <form
      onSubmit={handleSearchDestinations}
      className="mx-auto mt-10 max-w-5xl rounded-2xl border border-white/25 bg-white/95 p-4 sm:p-5 shadow-2xl backdrop-blur-md"
    >
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {/* Destination */}
        <div className="flex flex-col gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-left">
          <label className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            <MapPin className="h-3.5 w-3.5 text-[#3730A3]" />
            Destination
          </label>
          <input
            type="text"
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
            placeholder="Kedarnath, Varanasi, Goa..."
            className="bg-transparent text-sm font-medium text-[#0F172A] placeholder:text-slate-400 focus:outline-none"
          />
        </div>

        {/* Departure */}
        <div className="flex flex-col gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-left">
          <label className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            <Navigation className="h-3.5 w-3.5 text-[#0EA5E9]" />
            Departure
          </label>
          <input
            type="text"
            value={departure}
            onChange={(e) => setDeparture(e.target.value)}
            placeholder="Delhi, Kolkata, Mumbai..."
            className="bg-transparent text-sm font-medium text-[#0F172A] placeholder:text-slate-400 focus:outline-none"
          />
        </div>

        {/* Dates */}
        <div className="flex flex-col gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-left">
          <label className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            <Calendar className="h-3.5 w-3.5 text-[#3730A3]" />
            Travel Dates
          </label>
          <input
            type="text"
            value={dates}
            onChange={(e) => setDates(e.target.value)}
            placeholder="May 15 - May 22"
            className="bg-transparent text-sm font-medium text-[#0F172A] placeholder:text-slate-400 focus:outline-none"
          />
        </div>

        {/* Travelers */}
        <div className="flex flex-col gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-left">
          <label className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            <Users className="h-3.5 w-3.5 text-[#0EA5E9]" />
            Travelers
          </label>
          <select
            value={travelers}
            onChange={(e) => setTravelers(e.target.value)}
            className="bg-transparent text-sm font-medium text-[#0F172A] focus:outline-none"
          >
            <option value="1">1 Traveler (Solo)</option>
            <option value="2">2 Travelers</option>
            <option value="4">4 Travelers (Family)</option>
            <option value="6">6+ Travelers (Group)</option>
          </select>
        </div>

        {/* Budget */}
        <div className="flex flex-col gap-1 rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 text-left">
          <label className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
            <IndianRupee className="h-3.5 w-3.5 text-[#10B981]" />
            Budget (INR)
          </label>
          <select
            value={budgetRange}
            onChange={(e) => setBudgetRange(e.target.value)}
            className="bg-transparent text-sm font-medium text-[#0F172A] focus:outline-none"
          >
            <option value="5000-500000">All Budgets (₹5k – ₹5L)</option>
            <option value="5000-15000">₹5,000 – ₹15,000 (Budget)</option>
            <option value="15000-35000">₹15,000 – ₹35,000 (Economy)</option>
            <option value="35000-75000">₹35,000 – ₹75,000 (Balanced)</option>
            <option value="75000-150000">₹75,000 – ₹1,50,000 (Comfort)</option>
            <option value="150000-300000">₹1,50,000 – ₹3,00,000 (Premium)</option>
            <option value="300000-500000">₹3,00,000 – ₹5,00,000 (Luxury)</option>
          </select>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="mt-4 flex flex-col sm:flex-row items-center justify-end gap-3">
        <Button type="submit" variant="outline" size="lg" className="w-full sm:w-auto">
          <Search className="h-4 w-4" />
          Search Destinations
        </Button>
        <Button
          type="button"
          onClick={handlePlanWithAI}
          variant="primary"
          size="lg"
          className="w-full sm:w-auto bg-gradient-to-r from-[#3730A3] to-[#0EA5E9] hover:opacity-95"
        >
          <Sparkles className="h-4 w-4" />
          Plan with AI
        </Button>
      </div>
    </form>
  );
}
