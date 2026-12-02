"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { Calendar, IndianRupee, Loader2, MapPin, Users } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface SharedTrip {
  title: string;
  destination_name: string;
  origin_city: string | null;
  start_date: string;
  end_date: string;
  travelers_count: number;
  estimated_budget_inr: number;
  actual_expenses_inr: number;
  days: Array<{
    day_number: number;
    title: string;
    activities: Array<{
      title: string;
      start_time: string;
      end_time: string;
      location_name: string;
      estimated_cost_inr: number;
    }>;
  }>;
}

export default function SharedTripPage() {
  const { token } = useParams<{ token: string }>();
  const [data, setData] = useState<SharedTrip | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) return;
    apiRequest<SharedTrip>(`/api/v1/share/${token}`)
      .then(setData)
      .catch(() => setData(null))
      .finally(() => setLoading(false));
  }, [token]);

  if (loading) {
    return (
      <div className="py-24 flex justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-[#3730A3]" />
      </div>
    );
  }

  if (!data) {
    return (
      <div className="mx-auto max-w-xl px-4 py-20 text-center space-y-4">
        <h1 className="text-2xl font-bold text-[#0F172A]">Shared Trip Not Found</h1>
        <Link href="/">
          <Button variant="primary">Go to TravelMate AI</Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 space-y-8">
      <div className="space-y-2 border-b border-slate-200 pb-6">
        <Badge variant="sky">Shared TravelMate AI Itinerary</Badge>
        <h1 className="text-3xl font-bold text-[#0F172A]">{data.title}</h1>
        <div className="flex flex-wrap gap-4 text-sm text-slate-600">
          <span className="flex items-center gap-1"><MapPin className="h-4 w-4 text-[#3730A3]" /> {data.destination_name}</span>
          <span className="flex items-center gap-1"><Calendar className="h-4 w-4 text-[#0EA5E9]" /> {data.start_date} – {data.end_date}</span>
          <span className="flex items-center gap-1"><Users className="h-4 w-4" /> {data.travelers_count} Travelers</span>
          <span className="flex items-center gap-1 font-semibold text-[#10B981]">
            <IndianRupee className="h-4 w-4" /> Est. {formatCurrency(data.estimated_budget_inr)}
          </span>
        </div>
      </div>

      <div className="space-y-4">
        {data.days.map((d) => (
          <Card key={d.day_number}>
            <CardContent className="space-y-3">
              <h2 className="font-bold text-[#3730A3]">{d.title}</h2>
              {d.activities.map((a, idx) => (
                <div key={idx} className="flex justify-between gap-3 border-t border-slate-100 pt-2 text-xs">
                  <div>
                    <p className="font-semibold text-[#0F172A]">{a.title}</p>
                    <p className="text-slate-500">{a.start_time} – {a.end_time} • {a.location_name}</p>
                  </div>
                  <span className="font-semibold text-[#10B981]">
                    {formatCurrency(a.estimated_cost_inr)}
                  </span>
                </div>
              ))}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
