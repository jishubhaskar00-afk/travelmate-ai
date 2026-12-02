import Link from "next/link";
import { ArrowRight, Compass, Info, Mountain, Sparkles } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

const CHAR_DHAM_ROUTE = [
  { step: 1, name: "Yamunotri Dham", slug: "yamunotri-dham", alt: "3,293 m", note: "6 km trek from Janki Chatti" },
  { step: 2, name: "Gangotri Dham", slug: "gangotri-dham", alt: "3,100 m", note: "Road access via Harsil Valley" },
  { step: 3, name: "Kedarnath Dham", slug: "kedarnath-dham", alt: "3,583 m", note: "16 km trek from Gaurikund" },
  { step: 4, name: "Badrinath Dham", slug: "badrinath-dham", alt: "3,133 m", note: "Road access + Mana Village" },
];

const JYOTIRLINGA_STOPS = [
  { name: "Somnath", slug: "somnath-jyotirlinga", state: "Gujarat" },
  { name: "Mallikarjuna", slug: "mallikarjuna-srisailam", state: "Andhra Pradesh" },
  { name: "Mahakaleshwar", slug: "mahakaleshwar-ujjain", state: "Madhya Pradesh" },
  { name: "Omkareshwar", slug: "omkareshwar-jyotirlinga", state: "Madhya Pradesh" },
  { name: "Kedarnath", slug: "kedarnath-dham", state: "Uttarakhand" },
  { name: "Bhimashankar", slug: "bhimashankar-jyotirlinga", state: "Maharashtra" },
  { name: "Kashi Vishwanath", slug: "kashi-vishwanath-varanasi", state: "Uttar Pradesh" },
  { name: "Trimbakeshwar", slug: "trimbakeshwar-jyotirlinga", state: "Maharashtra" },
  { name: "Baidyanath", slug: "vaidyanath-deoghar", state: "Jharkhand" },
  { name: "Nageshwar", slug: "nageshwar-dwarka", state: "Gujarat" },
  { name: "Ramanathaswamy", slug: "rameshwaram-jyotirlinga", state: "Tamil Nadu" },
  { name: "Grishneshwar", slug: "grishneshwar-ellora", state: "Maharashtra" },
];

export default function DestinationsDirectoryPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8 space-y-12">
      <div className="max-w-3xl">
        <Badge variant="indigo">Curated India Circuits</Badge>
        <h1 className="mt-2 text-3xl sm:text-4xl font-bold text-[#0F172A]">
          Sacred Pilgrimages &amp; Iconic Indian Destinations
        </h1>
        <p className="mt-3 text-slate-600">
          Follow sequential route guides for Uttarakhand Char Dham and all 12
          Jyotirlingas, or explore iconic Indian trips from ₹5,000 to ₹5,00,000.
        </p>
      </div>

      {/* Circuit Overview Cards */}
      <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
        <Card className="hover:shadow-md transition-shadow">
          <CardContent className="space-y-4">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-amber-50 text-amber-600">
              <Sparkles className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-bold text-[#0F172A]">12 Jyotirlingas of India</h2>
            <p className="text-sm text-slate-600">
              Complete spiritual circuit across Gujarat, MP, Maharashtra, UP,
              Uttarakhand, Jharkhand, Andhra Pradesh, and Tamil Nadu.
            </p>
            <Link href="/explore?circuit=12-jyotirlinga" className="inline-block">
              <Button variant="primary" size="sm">
                View All 12 <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:shadow-md transition-shadow">
          <CardContent className="space-y-4">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-50 text-[#0EA5E9]">
              <Mountain className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-bold text-[#0F172A]">Uttarakhand Char Dham</h2>
            <p className="text-sm text-slate-600">
              Traditional West-to-East Himalayan sequence: Yamunotri → Gangotri →
              Kedarnath → Badrinath (May–Oct window).
            </p>
            <Link href="/explore?circuit=char-dham" className="inline-block">
              <Button variant="secondary" size="sm">
                Explore Char Dham <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:shadow-md transition-shadow">
          <CardContent className="space-y-4">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-50 text-[#10B981]">
              <Compass className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-bold text-[#0F172A]">All-India Famous Places</h2>
            <p className="text-sm text-slate-600">
              Taj Mahal, Jaipur, Udaipur, Goa, Kerala Backwaters, Leh-Ladakh,
              Rishikesh, Darjeeling, Andaman Islands, Hampi &amp; Amritsar.
            </p>
            <Link href="/explore?circuit=india-iconic" className="inline-block">
              <Button variant="accent" size="sm">
                Explore India <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </CardContent>
        </Card>
      </div>

      {/* Uttarakhand Char Dham Sequential Route */}
      <Card>
        <CardContent className="space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <Badge variant="sky">Sequential Route Guide</Badge>
              <h2 className="mt-1.5 text-2xl font-bold text-[#0F172A]">
                Uttarakhand Char Dham Yatra Order
              </h2>
            </div>
            <Link href="/ai-planner?destination=Uttarakhand+Char+Dham&budget=45000">
              <Button variant="primary" size="sm">
                Plan Char Dham with AI
              </Button>
            </Link>
          </div>
          <div className="rounded-xl bg-amber-50 border border-amber-200 p-3.5 text-xs text-amber-900 flex items-start gap-2">
            <Info className="h-4 w-4 shrink-0 mt-0.5 text-amber-700" />
            <span>
              <strong>Yatra Reminder:</strong> Mandatory Uttarakhand Char Dham
              online/biometric registration is required before commencing the
              journey from Haridwar or Rishikesh.
            </span>
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {CHAR_DHAM_ROUTE.map((stop) => (
              <Link
                key={stop.slug}
                href={`/destinations/${stop.slug}`}
                className="rounded-2xl border border-slate-200 p-4 hover:border-[#3730A3] hover:bg-indigo-50/30 transition-colors"
              >
                <span className="inline-flex h-6 w-6 items-center justify-center rounded-full bg-[#3730A3] text-xs font-bold text-white">
                  {stop.step}
                </span>
                <p className="mt-2 font-bold text-[#0F172A]">{stop.name}</p>
                <p className="text-xs text-[#0EA5E9] font-medium">Altitude: {stop.alt}</p>
                <p className="mt-1 text-xs text-slate-500">{stop.note}</p>
              </Link>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* 12 Jyotirlingas Directory */}
      <Card>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <Badge variant="indigo">Sacred 12</Badge>
              <h2 className="mt-1.5 text-2xl font-bold text-[#0F172A]">
                All 12 Jyotirlingas Quick Directory
              </h2>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
            {JYOTIRLINGA_STOPS.map((j, i) => (
              <Link
                key={j.slug}
                href={`/destinations/${j.slug}`}
                className="rounded-xl border border-slate-200 p-3 hover:border-[#3730A3] transition-colors"
              >
                <p className="text-xs font-semibold text-[#3730A3]">#{i + 1}</p>
                <p className="font-bold text-sm text-[#0F172A]">{j.name}</p>
                <p className="text-xs text-slate-500">{j.state}</p>
              </Link>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
