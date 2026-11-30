import Link from "next/link";
import { ArrowRight, Compass, Mountain, Sparkles } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export default function DestinationsDirectoryPage() {
  return (
    <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8 space-y-12">
      <div className="max-w-3xl">
        <Badge variant="indigo">Curated India Circuits</Badge>
        <h1 className="mt-2 text-3xl sm:text-4xl font-bold text-[#0F172A]">
          Sacred Pilgrimages &amp; Iconic Indian Destinations
        </h1>
        <p className="mt-3 text-slate-600">
          Choose a curated circuit below or browse all destinations with custom
          INR budgets from ₹5,000 to ₹5,00,000.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
        <Card className="hover:shadow-md transition-shadow">
          <CardContent className="space-y-4">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-amber-50 text-amber-600">
              <Sparkles className="h-5 w-5" />
            </div>
            <h2 className="text-xl font-bold text-[#0F172A]">
              12 Jyotirlingas of India
            </h2>
            <p className="text-sm text-slate-600">
              Somnath, Mallikarjuna, Mahakaleshwar, Omkareshwar, Kedarnath,
              Bhimashankar, Kashi Vishwanath, Trimbakeshwar, Baidyanath,
              Nageshwar, Rameshwaram &amp; Grishneshwar.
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
            <h2 className="text-xl font-bold text-[#0F172A]">
              Uttarakhand Char Dham
            </h2>
            <p className="text-sm text-slate-600">
              Complete Himalayan pilgrimage guide covering Yamunotri, Gangotri,
              Kedarnath, and Badrinath with trek &amp; transit details.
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
            <h2 className="text-xl font-bold text-[#0F172A]">
              All-India Famous Places
            </h2>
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
    </div>
  );
}
