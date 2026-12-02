"use client";

import React, { Suspense, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  Bot,
  IndianRupee,
  Loader2,
  MapPin,
  MessageSquare,
  Send,
  Sparkles,
  Users,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface AIPlanResult {
  destination: string;
  summary: string;
  source: string;
  recommended_transport: string;
  recommended_stay_area: string;
  days: Array<{
    day_number: number;
    title: string;
    activities: Array<{
      title: string;
      description: string;
      start_time: string;
      end_time: string;
      location_name: string;
      estimated_cost_inr: number;
    }>;
  }>;
  budget_breakdown: {
    total_estimated_inr: number;
    disclaimer: string;
  };
  saved_trip_id: number | null;
}

function AIPlannerContent() {
  const searchParams = useSearchParams();
  const [destination, setDestination] = useState(
    searchParams.get("destination") || "Kedarnath Dham & Jyotirlinga"
  );
  const [origin, setOrigin] = useState(searchParams.get("origin") || "Delhi");
  const [stopsInput, setStopsInput] = useState("");
  const [startDate, setStartDate] = useState("2026-05-15");
  const [endDate, setEndDate] = useState("2026-05-18");
  const [travelers, setTravelers] = useState(searchParams.get("travelers") || "2");
  const [budget, setBudget] = useState(searchParams.get("budget") || "25000");
  const [style, setStyle] = useState("Balanced");
  const [planning, setPlanning] = useState(false);
  const [planResult, setPlanResult] = useState<AIPlanResult | null>(null);
  const [planError, setPlanError] = useState<string | null>(null);

  // AI Chat state
  const [chatInput, setChatInput] = useState("");
  const [chatSessionId, setChatSessionId] = useState<number | null>(null);
  const [chatHistory, setChatHistory] = useState<Array<{ role: string; text: string }>>([]);
  const [followups, setFollowups] = useState<string[]>([
    "Best time for Uttarakhand Char Dham?",
    "Budget trip under ₹5,000 from Delhi",
    "Plan a 5-day trip to Darjeeling",
  ]);
  const [chatLoading, setChatLoading] = useState(false);

  const handleGeneratePlan = async () => {
    setPlanning(true);
    setPlanError(null);
    try {
      const res = await apiRequest<AIPlanResult>("/api/v1/ai/plan", {
        method: "POST",
        body: JSON.stringify({
          origin_city: origin,
          destination,
          stops: stopsInput
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean),
          start_date: startDate,
          end_date: endDate,
          travelers_count: Number(travelers),
          total_budget_inr: Number(budget),
          travel_style: style,
          save_to_trip: true,
        }),
      });
      setPlanResult(res);
    } catch (err) {
      setPlanError(
        err instanceof Error
          ? err.message
          : "Sign in first to generate and save AI itineraries."
      );
    } finally {
      setPlanning(false);
    }
  };

  const handleSendChat = async (msg?: string) => {
    const text = (msg ?? chatInput).trim();
    if (!text) return;
    setChatHistory((prev) => [...prev, { role: "user", text }]);
    if (!msg) setChatInput("");
    setChatLoading(true);
    try {
      const res = await apiRequest<{
        session_id: number;
        reply: string;
        suggested_followups?: string[];
      }>("/api/v1/ai/chat", {
        method: "POST",
        body: JSON.stringify({
          session_id: chatSessionId && chatSessionId > 0 ? chatSessionId : null,
          message: text,
        }),
      });
      if (res.session_id > 0) setChatSessionId(res.session_id);
      setChatHistory((prev) => [...prev, { role: "assistant", text: res.reply }]);
      if (res.suggested_followups?.length) {
        setFollowups(res.suggested_followups);
      }
    } catch (err) {
      setChatHistory((prev) => [
        ...prev,
        {
          role: "assistant",
          text:
            err instanceof Error
              ? err.message
              : "Could not reach AI Travel Assistant.",
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 space-y-10">
      <div className="space-y-2">
        <Badge variant="sky">
          <Bot className="h-3.5 w-3.5" />
          Gemini AI Travel Planner &amp; Assistant
        </Badge>
        <h1 className="text-3xl font-bold text-[#0F172A]">
          Plan Your Custom Journey in Seconds
        </h1>
        <p className="text-sm text-slate-600">
          Generate structured day-by-day Indian &amp; global itineraries from
          ₹5,000 to ₹5,00,000 and chat with TravelMate AI.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">
        {/* Left: AI Planner Form + Output */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardContent className="p-6 space-y-5">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-600 flex items-center gap-1">
                    <MapPin className="h-3.5 w-3.5 text-[#3730A3]" />
                    Destination
                  </label>
                  <Input value={destination} onChange={(e) => setDestination(e.target.value)} />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-600">
                    Starting City
                  </label>
                  <Input value={origin} onChange={(e) => setOrigin(e.target.value)} />
                </div>
                <div className="space-y-1.5 sm:col-span-2">
                  <label className="text-xs font-semibold text-slate-600">
                    Multi-City Circuit Stops (Optional, comma-separated)
                  </label>
                  <Input
                    placeholder="e.g. Haridwar, Kedarnath, Badrinath"
                    value={stopsInput}
                    onChange={(e) => setStopsInput(e.target.value)}
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-600">Start Date</label>
                  <Input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-600">End Date</label>
                  <Input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-600 flex items-center gap-1">
                    <Users className="h-3.5 w-3.5 text-[#0EA5E9]" />
                    Travelers
                  </label>
                  <Input type="number" min={1} value={travelers} onChange={(e) => setTravelers(e.target.value)} />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-600 flex items-center gap-1">
                    <IndianRupee className="h-3.5 w-3.5 text-[#10B981]" />
                    Total Budget (INR)
                  </label>
                  <Input
                    type="number"
                    min={5000}
                    max={500000}
                    step={1000}
                    value={budget}
                    onChange={(e) => setBudget(e.target.value)}
                  />
                </div>
              </div>

              <div className="flex flex-wrap gap-2">
                {["Budget", "Adventure", "Luxury", "Family", "Solo", "Cultural", "Balanced"].map(
                  (s) => (
                    <button
                      key={s}
                      type="button"
                      onClick={() => setStyle(s)}
                      className={`rounded-full px-3.5 py-1.5 text-xs font-medium cursor-pointer ${
                        style === s
                          ? "bg-[#3730A3] text-white"
                          : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                      }`}
                    >
                      {s}
                    </button>
                  )
                )}
              </div>

              {planError && (
                <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-800 flex items-center justify-between">
                  <span>{planError}</span>
                  <Link href="/login" className="font-semibold underline">
                    Sign In
                  </Link>
                </div>
              )}

              <Button
                variant="primary"
                size="lg"
                className="w-full"
                onClick={handleGeneratePlan}
                disabled={planning}
              >
                {planning ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Generating Itinerary...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4" />
                    Generate &amp; Save AI Itinerary
                  </>
                )}
              </Button>
            </CardContent>
          </Card>

          {planResult && (
            <Card>
              <CardContent className="space-y-5 p-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    {planResult.saved_trip_id ? (
                      <Badge variant="emerald">Saved to My Trips</Badge>
                    ) : (
                      <Badge variant="sky">Preview Mode — Sign in to save to My Trips</Badge>
                    )}
                    <h2 className="mt-1 text-xl font-bold text-[#0F172A]">
                      {planResult.destination}
                    </h2>
                  </div>
                  {planResult.saved_trip_id ? (
                    <Link href={`/trips/${planResult.saved_trip_id}`}>
                      <Button variant="secondary" size="sm">
                        Open in Trip Workspace
                      </Button>
                    </Link>
                  ) : (
                    <Link href="/login">
                      <Button variant="outline" size="sm">
                        Sign In to Save Trip
                      </Button>
                    </Link>
                  )}
                </div>
                <p className="text-sm text-slate-600">{planResult.summary}</p>
                <p className="text-xs text-slate-500">
                  {planResult.budget_breakdown.disclaimer}
                </p>

                <div className="space-y-4">
                  {planResult.days.map((day) => (
                    <div
                      key={day.day_number}
                      className="rounded-xl border border-slate-200 p-4 space-y-2.5"
                    >
                      <h3 className="font-bold text-[#3730A3]">{day.title}</h3>
                      {day.activities.map((a, idx) => (
                        <div key={idx} className="text-xs text-slate-700 flex justify-between gap-2 border-t border-slate-100 pt-2">
                          <div>
                            <p className="font-semibold">{a.title}</p>
                            <p className="text-slate-500">
                              {a.start_time} – {a.end_time} • {a.location_name}
                            </p>
                          </div>
                          <span className="font-semibold text-[#10B981] shrink-0">
                            {formatCurrency(a.estimated_cost_inr)}
                          </span>
                        </div>
                      ))}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Right: AI Travel Assistant Chatbot */}
        <Card className="h-fit lg:sticky lg:top-20">
          <CardContent className="p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2">
                <MessageSquare className="h-5 w-5 text-[#0EA5E9]" />
                <h2 className="font-bold text-[#0F172A]">AI Travel Assistant</h2>
              </div>
              {chatHistory.length > 0 && (
                <button
                  type="button"
                  onClick={() => {
                    setChatHistory([]);
                    setChatSessionId(null);
                  }}
                  className="text-xs text-slate-500 hover:text-[#3730A3] cursor-pointer"
                >
                  New Chat
                </button>
              )}
            </div>

            <div className="h-72 overflow-y-auto space-y-3 pr-1">
              {chatHistory.length === 0 ? (
                <div className="text-xs text-slate-500 space-y-2">
                  <p>Ask me anything about Indian or global travel:</p>
                  {followups.map((q) => (
                    <button
                      key={q}
                      type="button"
                      onClick={() => handleSendChat(q)}
                      className="block w-full text-left rounded-lg bg-slate-100 px-3 py-2 hover:bg-indigo-50 text-[#3730A3] font-medium cursor-pointer"
                    >
                      {q}
                    </button>
                  ))}
                </div>
              ) : (
                <>
                  {chatHistory.map((m, i) => (
                    <div
                      key={i}
                      className={`rounded-xl p-3 text-xs whitespace-pre-line ${
                        m.role === "user"
                          ? "bg-[#3730A3] text-white ml-6"
                          : "bg-slate-100 text-[#0F172A] mr-4"
                      }`}
                    >
                      {m.text}
                    </div>
                  ))}
                  {chatLoading && (
                    <div className="rounded-xl bg-slate-100 text-slate-500 mr-4 p-3 text-xs flex items-center gap-2">
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-[#0EA5E9]" />
                      Thinking...
                    </div>
                  )}
                </>
              )}
            </div>

            {chatHistory.length > 0 && !chatLoading && (
              <div className="flex flex-wrap gap-1.5">
                {followups.slice(0, 2).map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => handleSendChat(q)}
                    className="rounded-full bg-indigo-50 px-2.5 py-1 text-[11px] font-medium text-[#3730A3] hover:bg-indigo-100 cursor-pointer"
                  >
                    {q}
                  </button>
                ))}
              </div>
            )}

            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSendChat();
              }}
              className="flex gap-2"
            >
              <Input
                placeholder="Ask TravelMate AI..."
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
              />
              <Button type="submit" variant="primary" disabled={chatLoading}>
                <Send className="h-4 w-4" />
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default function AIPlannerPage() {
  return (
    <Suspense fallback={<div className="py-20 text-center">Loading planner...</div>}>
      <AIPlannerContent />
    </Suspense>
  );
}
