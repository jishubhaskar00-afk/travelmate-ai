"use client";

import React, { useEffect, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  Calendar,
  CloudSun,
  ExternalLink,
  Heart,
  Hotel as HotelIcon,
  IndianRupee,
  Info,
  Loader2,
  MapPin,
  Sparkles,
  Star,
  Train,
} from "lucide-react";
import { InteractiveMap } from "@/components/maps/InteractiveMap";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface DestinationDetail {
  id: number;
  slug: string;
  name: string;
  city: string;
  state_or_region: string;
  country: string;
  short_description: string;
  description: string;
  image_url: string;
  estimated_budget_inr: number;
  budget_tier: string;
  best_time_to_visit: string;
  weather_summary: string;
  local_transport: string;
  popular_activities: string[];
  latitude: number;
  longitude: number;
  rating: number;
  category: { name: string };
  attractions: Array<{
    id: number;
    name: string;
    category: string;
    description: string;
    entry_fee_inr: number;
    timings: string;
  }>;
  hotels: Array<{
    id: number;
    name: string;
    description: string;
    price_band: string;
    rating: number;
    amenities: string[];
    contact_info: string;
    external_url: string | null;
  }>;
  season_badge?: string | null;
  altitude_note?: string | null;
  registration_note?: string | null;
  transit_estimates?: Array<{ mode: string; estimate_inr: string; notes: string }>;
}

export default function DestinationDetailPage() {
  const params = useParams<{ slug: string }>();
  const [data, setData] = useState<DestinationDetail | null>(null);
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const toggleWishlist = async () => {
    if (!localStorage.getItem("tm_access_token")) {
      alert("Sign in to save destinations to your wishlist.");
      return;
    }
    await apiRequest(`/api/v1/destinations/${params.slug}/save`, {
      method: saved ? "DELETE" : "POST",
    });
    setSaved((prev) => !prev);
  };

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const res = await apiRequest<DestinationDetail>(
          `/api/v1/destinations/${params.slug}`
        );
        if (active) setData(res);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Destination not found");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    if (params.slug) load();
    return () => {
      active = false;
    };
  }, [params.slug]);

  if (loading) {
    return (
      <div className="py-24 flex justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-[#3730A3]" />
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-20 text-center space-y-4">
        <h1 className="text-2xl font-bold text-[#0F172A]">
          Destination Not Found
        </h1>
        <p className="text-sm text-slate-600">{error}</p>
        <Link href="/explore">
          <Button variant="primary">Back to Explore</Button>
        </Link>
      </div>
    );
  }

  const mapsUrl = `https://www.google.com/maps/search/?api=1&query=${data.latitude},${data.longitude}`;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-10">
      <Link
        href="/explore"
        className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-[#3730A3]"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Explore
      </Link>

      {/* Hero Banner */}
      <div className="relative h-72 sm:h-96 w-full overflow-hidden rounded-3xl bg-slate-200 shadow-lg">
        <Image
          src={data.image_url}
          alt={data.name}
          fill
          className="object-cover"
          priority
        />
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950/85 via-slate-900/30 to-transparent" />
        <div className="absolute bottom-6 left-6 right-6 flex flex-col sm:flex-row sm:items-end justify-between gap-4 text-white">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <Badge variant="sky" className="bg-white/20 text-white border-white/30">
                {data.category.name}
              </Badge>
              <span className="inline-flex items-center gap-1 rounded-full bg-white/20 px-2.5 py-0.5 text-xs font-semibold">
                <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                {data.rating.toFixed(1)}
              </span>
            </div>
            <h1 className="text-3xl sm:text-4xl font-bold">{data.name}</h1>
            <p className="mt-1 flex items-center gap-1.5 text-sm text-slate-200">
              <MapPin className="h-4 w-4" />
              {data.city}, {data.state_or_region}, {data.country}
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5">
            <Button
              variant="outline"
              onClick={toggleWishlist}
              className="bg-white/95 text-[#0F172A]"
            >
              <Heart className={`h-4 w-4 ${saved ? "fill-red-500 text-red-500" : ""}`} />
              {saved ? "Saved" : "Save"}
            </Button>
            <Link
              href={`/ai-planner?destination=${encodeURIComponent(data.name)}&budget=${data.estimated_budget_inr}`}
            >
              <Button variant="secondary">
                <Sparkles className="h-4 w-4" />
                Plan This Trip with AI
              </Button>
            </Link>
          </div>
        </div>
      </div>

      {/* Key Info Strip */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardContent className="p-4 flex items-center gap-3">
            <IndianRupee className="h-5 w-5 text-[#10B981]" />
            <div>
              <p className="text-xs text-slate-500">Estimated Budget</p>
              <p className="font-bold text-[#0F172A]">
                {formatCurrency(data.estimated_budget_inr)} ({data.budget_tier})
              </p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 flex items-center gap-3">
            <Calendar className="h-5 w-5 text-[#3730A3]" />
            <div>
              <p className="text-xs text-slate-500">Best Time to Visit</p>
              <p className="font-bold text-[#0F172A]">{data.best_time_to_visit}</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 flex items-center gap-3">
            <CloudSun className="h-5 w-5 text-[#0EA5E9]" />
            <div>
              <p className="text-xs text-slate-500">Weather</p>
              <p className="font-bold text-[#0F172A]">{data.weather_summary}</p>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 flex items-center gap-3">
            <Train className="h-5 w-5 text-[#3730A3]" />
            <div>
              <p className="text-xs text-slate-500">Coordinates</p>
              <p className="font-bold text-[#0F172A]">
                {data.latitude.toFixed(3)}, {data.longitude.toFixed(3)}
              </p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Description & Transport */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardContent className="space-y-4">
            <h2 className="text-xl font-bold text-[#0F172A]">
              About {data.name}
            </h2>
            <p className="text-slate-700 leading-relaxed">{data.description}</p>
            <div>
              <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-500 mb-2">
                Popular Activities
              </h3>
              <div className="flex flex-wrap gap-2">
                {data.popular_activities.map((act) => (
                  <Badge key={act} variant="indigo">
                    {act}
                  </Badge>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="space-y-3">
            <h2 className="text-xl font-bold text-[#0F172A]">
              Local Transportation
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              {data.local_transport}
            </p>
            {data.season_badge && (
              <Badge variant="sky">{data.season_badge}</Badge>
            )}
            {data.altitude_note && (
              <p className="text-xs text-slate-600 rounded-lg bg-slate-50 p-2.5">
                {data.altitude_note}
              </p>
            )}
            {data.registration_note && (
              <p className="text-xs text-amber-900 rounded-lg bg-amber-50 border border-amber-200 p-2.5 flex items-start gap-1.5">
                <Info className="h-3.5 w-3.5 shrink-0 mt-0.5 text-amber-700" />
                {data.registration_note}
              </p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Transit Fare Estimator & Interactive Map */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {data.transit_estimates && data.transit_estimates.length > 0 && (
          <Card>
            <CardContent className="space-y-3">
              <div className="flex items-center gap-2">
                <Train className="h-5 w-5 text-[#3730A3]" />
                <h2 className="text-lg font-bold text-[#0F172A]">
                  Train &amp; Transit Fare Estimator (INR)
                </h2>
              </div>
              <div className="space-y-2.5">
                {data.transit_estimates.map((t) => (
                  <div
                    key={t.mode}
                    className="flex items-start justify-between gap-3 rounded-xl border border-slate-100 bg-slate-50/70 p-3 text-xs"
                  >
                    <div>
                      <p className="font-semibold text-[#0F172A]">{t.mode}</p>
                      <p className="text-slate-500">{t.notes}</p>
                    </div>
                    <Badge variant="emerald" className="shrink-0">
                      {t.estimate_inr}
                    </Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        <InteractiveMap
          title={`${data.name} Location Map`}
          query={`${data.name}, ${data.city}, ${data.country}`}
          lat={data.latitude}
          lng={data.longitude}
          pins={data.attractions.map((a) => ({ label: a.name }))}
        />
      </div>

      {/* Attractions */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-[#0F172A]">
          Popular Attractions
        </h2>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {data.attractions.map((attr) => (
            <Card key={attr.id}>
              <CardContent className="space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-[#0F172A]">{attr.name}</h3>
                  <Badge variant="emerald">
                    {attr.entry_fee_inr === 0
                      ? "Free"
                      : formatCurrency(attr.entry_fee_inr)}
                  </Badge>
                </div>
                <p className="text-xs text-slate-500">{attr.timings}</p>
                <p className="text-sm text-slate-600">{attr.description}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      {/* Nearby Hotels */}
      <div className="space-y-4">
        <h2 className="text-2xl font-bold text-[#0F172A]">
          Recommended Stays &amp; Hotels
        </h2>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {data.hotels.map((hotel) => (
            <Card key={hotel.id}>
              <CardContent className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <HotelIcon className="h-5 w-5 text-[#3730A3]" />
                    <h3 className="font-bold text-[#0F172A]">{hotel.name}</h3>
                  </div>
                  <Badge variant="sky">{hotel.price_band}</Badge>
                </div>
                <p className="text-sm text-slate-600">{hotel.description}</p>
                <div className="flex flex-wrap gap-1.5">
                  {hotel.amenities.map((a) => (
                    <Badge key={a} variant="slate">
                      {a}
                    </Badge>
                  ))}
                </div>
                <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                  <span>{hotel.contact_info}</span>
                  {hotel.external_url && (
                    <a
                      href={hotel.external_url}
                      target="_blank"
                      rel="noreferrer"
                      className="font-semibold text-[#3730A3] hover:underline inline-flex items-center gap-1"
                    >
                      Check Availability <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
