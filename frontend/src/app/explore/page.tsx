"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { useSearchParams } from "next/navigation";
import {
  Calendar,
  Filter,
  Heart,
  Loader2,
  MapPin,
  Search,
  Sparkles,
  Star,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";
import { TRAVEL_CATEGORIES } from "@/data/destinations";

interface ApiDestination {
  id: number;
  slug: string;
  name: string;
  city: string;
  state_or_region: string;
  country: string;
  circuit_tag: string | null;
  short_description: string;
  image_url: string;
  estimated_budget_inr: number;
  budget_tier: string;
  best_time_to_visit: string;
  weather_preference: string;
  rating: number;
  popularity_score: number;
  is_featured: boolean;
  category: { id: number; name: string; slug: string };
}

const BUDGET_OPTIONS = [
  { label: "All Budgets (₹5k – ₹5L)", value: "all" },
  { label: "₹5,000 – ₹15,000 (Budget)", value: "5000-15000" },
  { label: "₹15,000 – ₹35,000 (Economy)", value: "15000-35000" },
  { label: "₹35,000 – ₹75,000 (Balanced)", value: "35000-75000" },
  { label: "₹75,000 – ₹1,50,000 (Comfort)", value: "75000-150000" },
  { label: "₹1,50,000 – ₹5,00,000 (Luxury)", value: "150000-500000" },
];

const CIRCUITS = [
  { label: "All Destinations", value: "" },
  { label: "12 Jyotirlingas", value: "12-jyotirlinga" },
  { label: "Uttarakhand Char Dham", value: "char-dham" },
  { label: "All-India Iconic", value: "india-iconic" },
];

function ExploreContent() {
  const searchParams = useSearchParams();
  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [category, setCategory] = useState(searchParams.get("category") || "");
  const [circuit, setCircuit] = useState(searchParams.get("circuit") || "");
  const [budgetRange, setBudgetRange] = useState(() => {
    const minB = searchParams.get("minBudget");
    const maxB = searchParams.get("maxBudget");
    if (minB && maxB) return `${minB}-${maxB}`;
    return "all";
  });
  const [weather, setWeather] = useState("");
  const [sort, setSort] = useState(searchParams.get("sort") || "recommended");
  const [destinations, setDestinations] = useState<ApiDestination[]>([]);
  const [savedSlugs, setSavedSlugs] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (localStorage.getItem("tm_access_token")) {
      apiRequest<ApiDestination[]>("/api/v1/destinations/saved/me")
        .then((list) => setSavedSlugs(new Set(list.map((d) => d.slug))))
        .catch(() => {});
    }
  }, []);

  const toggleSave = async (e: React.MouseEvent, slug: string) => {
    e.preventDefault();
    e.stopPropagation();
    if (!localStorage.getItem("tm_access_token")) {
      alert("Sign in to save destinations to your wishlist.");
      return;
    }
    const isSaved = savedSlugs.has(slug);
    await apiRequest(`/api/v1/destinations/${slug}/save`, {
      method: isSaved ? "DELETE" : "POST",
    });
    setSavedSlugs((prev) => {
      const next = new Set(prev);
      if (isSaved) next.delete(slug);
      else next.add(slug);
      return next;
    });
  };

  useEffect(() => {
    let active = true;
    async function loadDestinations() {
      setLoading(true);
      setError(null);
      try {
        const params = new URLSearchParams();
        if (query.trim()) params.set("q", query.trim());
        if (category) params.set("category", category);
        if (circuit) params.set("circuit", circuit);
        if (weather) params.set("weather", weather);
        if (sort) params.set("sort", sort);
        if (budgetRange !== "all") {
          const [minB, maxB] = budgetRange.split("-");
          if (minB) params.set("min_budget", minB);
          if (maxB) params.set("max_budget", maxB);
        }
        const data = await apiRequest<ApiDestination[]>(
          `/api/v1/destinations?${params.toString()}`
        );
        if (active) setDestinations(data);
      } catch (err) {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Could not reach backend API. Ensure FastAPI is running on port 8000."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    loadDestinations();
    return () => {
      active = false;
    };
  }, [query, category, circuit, budgetRange, weather, sort]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 pb-6 border-b border-slate-200">
        <div>
          <Badge variant="indigo">Destination Discovery</Badge>
          <h1 className="mt-2 text-3xl font-bold text-[#0F172A]">
            Explore India &amp; Sacred Circuits
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Browse all 12 Jyotirlingas, Uttarakhand Char Dham, and iconic Indian
            destinations from ₹5,000 to ₹5,00,000.
          </p>
        </div>
        <Link href="/ai-planner">
          <Button variant="primary">
            <Sparkles className="h-4 w-4" />
            Plan Custom Trip with AI
          </Button>
        </Link>
      </div>

      {/* Circuit Tabs */}
      <div className="mt-6 flex flex-wrap gap-2">
        {CIRCUITS.map((c) => (
          <button
            key={c.label}
            type="button"
            onClick={() => setCircuit(c.value)}
            className={`rounded-full px-4 py-1.5 text-sm font-medium transition-colors cursor-pointer ${
              circuit === c.value
                ? "bg-[#3730A3] text-white shadow-sm"
                : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
            }`}
          >
            {c.label}
          </button>
        ))}
      </div>

      {/* Filters Bar */}
      <div className="mt-5 grid grid-cols-1 gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-5">
        <div className="relative">
          <Search className="absolute left-3 top-3 h-4 w-4 text-slate-400" />
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search city, state, shrine..."
            className="pl-9"
          />
        </div>

        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-sm text-[#0F172A]"
        >
          <option value="">All Categories</option>
          {TRAVEL_CATEGORIES.map((c) => (
            <option key={c.name} value={c.name}>
              {c.name}
            </option>
          ))}
        </select>

        <select
          value={budgetRange}
          onChange={(e) => setBudgetRange(e.target.value)}
          className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-sm text-[#0F172A]"
        >
          {BUDGET_OPTIONS.map((b) => (
            <option key={b.value} value={b.value}>
              {b.label}
            </option>
          ))}
        </select>

        <select
          value={weather}
          onChange={(e) => setWeather(e.target.value)}
          className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-sm text-[#0F172A]"
        >
          <option value="">Any Weather</option>
          <option value="Pleasant">Pleasant</option>
          <option value="Cold">Cold / Alpine</option>
          <option value="Cool">Cool Hills</option>
          <option value="Warm">Warm / Coastal</option>
        </select>

        <select
          value={sort}
          onChange={(e) => setSort(e.target.value)}
          className="h-10 rounded-xl border border-slate-200 bg-white px-3 text-sm text-[#0F172A]"
        >
          <option value="recommended">Sort: Recommended</option>
          <option value="popularity">Sort: Most Popular</option>
          <option value="budget_asc">Budget: Low to High</option>
          <option value="budget_desc">Budget: High to Low</option>
          <option value="alphabetical">Sort: A – Z</option>
        </select>
      </div>

      {/* Results */}
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-slate-500">
          <Loader2 className="h-7 w-7 animate-spin text-[#3730A3]" />
          <p className="text-sm">Loading destinations...</p>
        </div>
      ) : error ? (
        <div className="mt-8 rounded-2xl border border-red-200 bg-red-50 p-6 text-center">
          <p className="font-semibold text-red-800">Unable to load destinations</p>
          <p className="mt-1 text-sm text-red-600">{error}</p>
        </div>
      ) : destinations.length === 0 ? (
        <div className="mt-8 rounded-2xl border border-slate-200 bg-white p-12 text-center space-y-3">
          <Filter className="mx-auto h-8 w-8 text-slate-400" />
          <p className="font-semibold text-[#0F172A]">No matching destinations</p>
          <p className="text-sm text-slate-500">
            Try clearing your search or expanding the INR budget range.
          </p>
          <Button
            variant="outline"
            onClick={() => {
              setQuery("");
              setCategory("");
              setCircuit("");
              setBudgetRange("all");
              setWeather("");
            }}
          >
            Reset Filters
          </Button>
        </div>
      ) : (
        <div className="mt-8">
          <p className="mb-4 text-xs font-medium text-slate-500">
            Showing {destinations.length} destinations
          </p>
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {destinations.map((dest) => (
              <Link
                key={dest.slug}
                href={`/destinations/${dest.slug}`}
                className="group block"
              >
                <Card className="overflow-hidden h-full hover:-translate-y-1 hover:shadow-lg transition-all duration-300">
                  <div className="relative h-52 w-full bg-slate-200 overflow-hidden">
                    <Image
                      src={dest.image_url}
                      alt={dest.name}
                      fill
                      sizes="(max-width: 768px) 100vw, 33vw"
                      className="object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-slate-900/70 via-transparent to-transparent" />
                    <div className="absolute top-3 left-3 flex gap-1.5">
                      <Badge variant="indigo" className="bg-white/95">
                        {dest.category.name}
                      </Badge>
                    </div>
                    <div className="absolute top-3 right-3 flex items-center gap-1.5">
                      <button
                        type="button"
                        onClick={(e) => toggleSave(e, dest.slug)}
                        aria-label="Save to wishlist"
                        className="flex h-7 w-7 items-center justify-center rounded-full bg-white/95 text-slate-700 hover:text-red-500 cursor-pointer shadow-sm"
                      >
                        <Heart
                          className={`h-3.5 w-3.5 ${
                            savedSlugs.has(dest.slug)
                              ? "fill-red-500 text-red-500"
                              : ""
                          }`}
                        />
                      </button>
                      <div className="flex items-center gap-1 rounded-full bg-white/95 px-2.5 py-1 text-xs font-semibold text-[#0F172A]">
                        <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                        {dest.rating.toFixed(1)}
                      </div>
                    </div>
                    <div className="absolute bottom-3 left-3 right-3 text-white">
                      <p className="text-lg font-bold leading-tight">{dest.name}</p>
                      <p className="flex items-center gap-1 text-xs text-slate-200">
                        <MapPin className="h-3 w-3" />
                        {dest.city}, {dest.state_or_region}
                      </p>
                    </div>
                  </div>
                  <div className="p-4 space-y-3">
                    <p className="text-sm text-slate-600 line-clamp-2">
                      {dest.short_description}
                    </p>
                    <div className="flex items-center justify-between pt-2 border-t border-slate-100 text-xs text-slate-500">
                      <span className="flex items-center gap-1">
                        <Calendar className="h-3.5 w-3.5 text-[#0EA5E9]" />
                        {dest.best_time_to_visit}
                      </span>
                      <span className="font-semibold text-[#3730A3]">
                        Est. {formatCurrency(dest.estimated_budget_inr)}
                      </span>
                    </div>
                  </div>
                </Card>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default function ExplorePage() {
  return (
    <Suspense
      fallback={
        <div className="py-20 flex justify-center">
          <Loader2 className="h-7 w-7 animate-spin text-[#3730A3]" />
        </div>
      }
    >
      <ExploreContent />
    </Suspense>
  );
}
