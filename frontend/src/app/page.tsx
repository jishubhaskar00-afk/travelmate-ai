import Link from "next/link";
import {
  ArrowRight,
  Binoculars,
  Bot,
  CalendarCheck,
  Compass,
  Gem,
  Globe,
  Landmark,
  Map,
  Mountain,
  Quote,
  Sparkles,
  Trees,
  Users,
  Wallet,
  Waves,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { DestinationCard } from "@/components/home/DestinationCard";
import { HeroSearch } from "@/components/home/HeroSearch";
import { NewsletterSection } from "@/components/home/NewsletterSection";
import {
  HOMEPAGE_DESTINATIONS,
  TRAVEL_CATEGORIES,
} from "@/data/destinations";

const CATEGORY_ICONS: Record<string, React.ComponentType<{ className?: string }>> = {
  Waves,
  Mountain,
  Compass,
  Landmark,
  Trees,
  Globe,
  Sparkles,
  Binoculars,
  Gem,
  Wallet,
};

const TESTIMONIALS = [
  {
    name: "Aarav Sen",
    role: "Solo Traveler from Kolkata",
    quote:
      "TravelMate AI planned my 5-day Darjeeling & Sikkim trip under budget with realistic travel times and local food stops.",
  },
  {
    name: "Elena Rostova",
    role: "Group Trip Organizer",
    quote:
      "Splitting expenses and voting on activities with 6 friends in real time saved us hours of spreadsheet chaos.",
  },
  {
    name: "Marcus Vance",
    role: "Frequent Flyer",
    quote:
      "Having Google Maps routes, weather alerts, and AI itinerary regeneration in one workspace feels like magic.",
  },
];

export default function HomePage() {
  const featured = HOMEPAGE_DESTINATIONS.filter((d) => d.tag === "Featured");
  const popular = HOMEPAGE_DESTINATIONS.filter(
    (d) => d.tag === "Popular" || d.tag === "Trending"
  );
  const recommended = HOMEPAGE_DESTINATIONS.filter(
    (d) => d.tag === "Recommended" || d.tag === "Featured"
  ).slice(0, 3);
  const budgetTrips = HOMEPAGE_DESTINATIONS.filter(
    (d) => d.estimatedBudgetInr <= 70000
  );

  return (
    <div className="flex flex-col">
      {/* HERO SECTION */}
      <section className="relative overflow-hidden bg-[#0F172A] py-20 sm:py-28">
        <div
          className="absolute inset-0 bg-cover bg-center opacity-35"
          style={{
            backgroundImage:
              "url('https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=1800&q=80')",
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-b from-[#0F172A]/75 via-[#3730A3]/45 to-[#0F172A]/90" />

        <div className="relative mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 text-center">
          <Badge variant="sky" className="mb-5 bg-white/15 text-sky-200 border-sky-300/30">
            <Sparkles className="h-3.5 w-3.5" />
            Powered by Google Gemini & Maps Platform
          </Badge>
          <h1 className="mx-auto max-w-4xl text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl">
            Your Next Adventure Starts with AI.
          </h1>
          <p className="mx-auto mt-5 max-w-2xl text-base sm:text-lg text-slate-200 leading-relaxed">
            Discover amazing destinations, create personalized itineraries, and
            plan unforgettable journeys with your intelligent travel companion.
          </p>

          <HeroSearch />
        </div>
      </section>

      {/* 1. FEATURED DESTINATIONS */}
      <section className="mx-auto w-full max-w-7xl px-4 pt-16 pb-10 sm:px-6 lg:px-8">
        <div className="flex items-end justify-between gap-4 mb-8">
          <div>
            <Badge variant="indigo">Curated Picks</Badge>
            <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
              Featured Destinations
            </h2>
          </div>
          <Link
            href="/explore"
            className="inline-flex items-center gap-1 text-sm font-semibold text-[#3730A3] hover:underline"
          >
            View all <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {HOMEPAGE_DESTINATIONS.slice(0, 3).map((dest) => (
            <DestinationCard key={dest.slug} destination={dest} />
          ))}
        </div>
      </section>

      {/* 2 & 3. POPULAR & TRENDING LOCATIONS */}
      <section className="mx-auto w-full max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="flex items-end justify-between gap-4 mb-8">
          <div>
            <Badge variant="sky">Traveler Favorites</Badge>
            <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
              Popular &amp; Trending Travel Locations
            </h2>
          </div>
          <Link
            href="/explore?sort=popularity"
            className="inline-flex items-center gap-1 text-sm font-semibold text-[#3730A3] hover:underline"
          >
            Explore trending <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
          {[...popular, ...featured].slice(0, 3).map((dest) => (
            <DestinationCard key={`pop-${dest.slug}`} destination={dest} />
          ))}
        </div>
      </section>

      {/* 4. RECOMMENDED & 5. BUDGET-FRIENDLY TRIPS */}
      <section className="bg-white border-y border-slate-200/80 py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 space-y-14">
          <div>
            <div className="flex items-end justify-between gap-4 mb-8">
              <div>
                <Badge variant="emerald">Smart Value</Badge>
                <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
                  Budget-Friendly Trips
                </h2>
              </div>
              <Link
                href="/explore?category=Budget+Travel"
                className="inline-flex items-center gap-1 text-sm font-semibold text-[#10B981] hover:underline"
              >
                More budget trips <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
            <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
              {budgetTrips.map((dest) => (
                <DestinationCard key={`budget-${dest.slug}`} destination={dest} />
              ))}
            </div>
          </div>

          <div>
            <div className="flex items-end justify-between gap-4 mb-8">
              <div>
                <Badge variant="indigo">AI Matched</Badge>
                <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
                  Recommended for You
                </h2>
              </div>
            </div>
            <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
              {recommended.map((dest) => (
                <DestinationCard key={`rec-${dest.slug}`} destination={dest} />
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* 6. TRAVEL CATEGORIES */}
      <section className="mx-auto w-full max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <Badge variant="sky">Explore by Interest</Badge>
          <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
            Browse Travel Categories
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Find destinations tailored to your favorite experiences and pace.
          </p>
        </div>

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-5">
          {TRAVEL_CATEGORIES.map((cat) => {
            const Icon = CATEGORY_ICONS[cat.icon] || Compass;
            return (
              <Link
                key={cat.name}
                href={`/explore?category=${encodeURIComponent(cat.name)}`}
                className="group rounded-2xl border border-slate-200 bg-white p-4 text-center shadow-sm hover:border-[#3730A3] hover:shadow-md transition-all"
              >
                <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-[#3730A3] group-hover:bg-[#3730A3] group-hover:text-white transition-colors">
                  <Icon className="h-5 w-5" />
                </div>
                <p className="mt-3 text-sm font-semibold text-[#0F172A]">
                  {cat.name}
                </p>
                <p className="mt-0.5 text-xs text-slate-500">
                  {cat.count} destinations
                </p>
              </Link>
            );
          })}
        </div>
      </section>

      {/* 7. AI TRAVEL PLANNER PROMOTION */}
      <section className="mx-auto w-full max-w-7xl px-4 pb-16 sm:px-6 lg:px-8">
        <div className="overflow-hidden rounded-3xl bg-[#0F172A] text-white shadow-xl">
          <div className="grid grid-cols-1 lg:grid-cols-2 items-center">
            <div className="p-8 sm:p-12 space-y-5">
              <Badge variant="sky" className="bg-sky-500/20 text-sky-300 border-sky-400/30">
                <Bot className="h-3.5 w-3.5" />
                Gemini AI Travel Assistant
              </Badge>
              <h2 className="text-3xl sm:text-4xl font-bold leading-tight">
                Build a Complete Day-by-Day Itinerary in Seconds
              </h2>
              <p className="text-slate-300 text-sm sm:text-base leading-relaxed">
                Tell TravelMate AI your starting city, dates, budget, and travel
                style. Get route-optimized daily schedules, realistic cost
                estimates, hotel suggestions, and instant chat refinements.
              </p>
              <div className="flex flex-wrap gap-3 pt-2">
                <Link href="/ai-planner">
                  <Button variant="secondary" size="lg">
                    <Sparkles className="h-4 w-4" />
                    Launch AI Planner
                  </Button>
                </Link>
                <Link href="/trips">
                  <Button
                    variant="outline"
                    size="lg"
                    className="border-slate-600 bg-transparent text-white hover:bg-slate-800"
                  >
                    Manage My Trips
                  </Button>
                </Link>
              </div>
            </div>
            <div className="bg-gradient-to-br from-[#3730A3]/40 to-[#0EA5E9]/20 p-8 sm:p-10 border-t lg:border-t-0 lg:border-l border-slate-800">
              <div className="rounded-2xl border border-slate-700/80 bg-slate-900/90 p-5 space-y-3 text-sm">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span className="font-semibold text-[#0EA5E9]">
                    DAY 1 — ARRIVAL IN DARJEELING
                  </span>
                  <span>Est. ₹7,000 / day</span>
                </div>
                <div className="space-y-2.5">
                  <div className="rounded-xl bg-slate-800/80 p-3">
                    <p className="font-medium text-white">09:00 AM — Hotel Check-in &amp; Tea</p>
                    <p className="text-xs text-slate-400">Mall Road Ridge • 20 min transfer</p>
                  </div>
                  <div className="rounded-xl bg-slate-800/80 p-3">
                    <p className="font-medium text-white">11:30 AM — Batasia Loop &amp; Toy Train</p>
                    <p className="text-xs text-slate-400">UNESCO Heritage • Est. ₹1,000</p>
                  </div>
                  <div className="rounded-xl bg-slate-800/80 p-3">
                    <p className="font-medium text-white">06:00 PM — Chowrasta Market Walk</p>
                    <p className="text-xs text-slate-400">Local eateries &amp; handicrafts</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 8. HOW TRAVELMATE AI WORKS */}
      <section
        id="how-it-works"
        className="bg-white border-y border-slate-200/80 py-16"
      >
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <Badge variant="emerald">Simple Workflow</Badge>
            <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
              How TravelMate AI Works
            </h2>
          </div>

          <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
            <Card>
              <CardContent className="space-y-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-[#3730A3]">
                  <Sparkles className="h-5 w-5" />
                </div>
                <h3 className="text-lg font-bold text-[#0F172A]">
                  1. Share Your Preferences
                </h3>
                <p className="text-sm text-slate-600">
                  Choose your destination, travel dates, budget, and preferred
                  travel style—from backpacking to luxury.
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="space-y-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-50 text-[#0EA5E9]">
                  <Map className="h-5 w-5" />
                </div>
                <h3 className="text-lg font-bold text-[#0F172A]">
                  2. Generate &amp; Visualize
                </h3>
                <p className="text-sm text-slate-600">
                  Gemini creates a structured day-by-day schedule mapped on
                  Google Maps with realistic travel durations.
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="space-y-3">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-50 text-[#10B981]">
                  <Users className="h-5 w-5" />
                </div>
                <h3 className="text-lg font-bold text-[#0F172A]">
                  3. Collaborate &amp; Track Budget
                </h3>
                <p className="text-sm text-slate-600">
                  Invite friends, vote on activities in real time, and track
                  every expense against your trip budget.
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* 9. USER TESTIMONIALS */}
      <section className="mx-auto w-full max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <Badge variant="indigo">Community Stories</Badge>
          <h2 className="mt-2 text-2xl sm:text-3xl font-bold text-[#0F172A]">
            Loved by Modern Travelers
          </h2>
        </div>

        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          {TESTIMONIALS.map((t) => (
            <Card key={t.name} className="h-full">
              <CardContent className="flex flex-col justify-between h-full space-y-4">
                <div className="space-y-3">
                  <Quote className="h-6 w-6 text-[#0EA5E9]" />
                  <p className="text-sm text-slate-700 leading-relaxed">
                    &ldquo;{t.quote}&rdquo;
                  </p>
                </div>
                <div className="pt-3 border-t border-slate-100 flex items-center gap-3">
                  <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#3730A3] text-xs font-bold text-white">
                    {t.name
                      .split(" ")
                      .map((n) => n[0])
                      .join("")}
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-[#0F172A]">
                      {t.name}
                    </p>
                    <p className="text-xs text-slate-500">{t.role}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* 10. NEWSLETTER SUBSCRIPTION */}
      <NewsletterSection />
    </div>
  );
}
