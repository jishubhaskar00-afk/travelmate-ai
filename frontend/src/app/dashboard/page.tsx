"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Bell,
  Compass,
  Heart,
  Loader2,
  LogOut,
  Map,
  Sparkles,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface UserProfile {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_verified: boolean;
}

interface SavedDest {
  slug: string;
  name: string;
  city: string;
  state_or_region: string;
  estimated_budget_inr: number;
}

interface NotificationItem {
  id: number;
  title: string;
  message: string;
  is_read: boolean;
}

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [saved, setSaved] = useState<SavedDest[]>([]);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function loadMe() {
      try {
        const [me, savedList, notifs] = await Promise.all([
          apiRequest<UserProfile>("/api/v1/auth/me"),
          apiRequest<SavedDest[]>("/api/v1/destinations/saved/me"),
          apiRequest<NotificationItem[]>("/api/v1/notifications"),
        ]);
        if (active) {
          setUser(me);
          setSaved(savedList);
          setNotifications(notifs);
        }
      } catch {
        if (active) router.push("/login");
      } finally {
        if (active) setLoading(false);
      }
    }
    loadMe();
    return () => {
      active = false;
    };
  }, [router]);

  const handleLogout = () => {
    localStorage.removeItem("tm_access_token");
    window.dispatchEvent(new Event("tm-auth-changed"));
    router.push("/login");
  };

  if (loading) {
    return (
      <div className="py-24 flex justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-[#3730A3]" />
      </div>
    );
  }

  if (!user) return null;

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <div className="flex items-center gap-2">
            <Badge variant="indigo">{user.role}</Badge>
            <Badge variant="emerald">INR (₹)</Badge>
          </div>
          <h1 className="mt-2 text-3xl font-bold text-[#0F172A]">
            Welcome, {user.full_name}
          </h1>
          <p className="text-sm text-slate-600">{user.email}</p>
        </div>
        <Button variant="outline" onClick={handleLogout}>
          <LogOut className="h-4 w-4" />
          Sign Out
        </Button>
      </div>

      <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
        <Card>
          <CardContent className="space-y-3">
            <Compass className="h-6 w-6 text-[#3730A3]" />
            <h2 className="text-lg font-bold text-[#0F172A]">Explore India</h2>
            <p className="text-sm text-slate-600">
              Browse all 12 Jyotirlingas, Uttarakhand Char Dham, and iconic
              destinations from ₹5,000 to ₹5,00,000.
            </p>
            <Link href="/explore">
              <Button variant="primary" size="sm">Open Explorer</Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="space-y-3">
            <Sparkles className="h-6 w-6 text-[#0EA5E9]" />
            <h2 className="text-lg font-bold text-[#0F172A]">AI Travel Planner</h2>
            <p className="text-sm text-slate-600">
              Generate day-by-day itineraries tailored to your INR budget and
              travel style.
            </p>
            <Link href="/ai-planner">
              <Button variant="secondary" size="sm">Launch AI Planner</Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="space-y-3">
            <Map className="h-6 w-6 text-[#10B981]" />
            <h2 className="text-lg font-bold text-[#0F172A]">My Trips</h2>
            <p className="text-sm text-slate-600">
              Manage your upcoming, ongoing, and completed journeys and budgets.
            </p>
            <Link href="/trips">
              <Button variant="accent" size="sm">View My Trips</Button>
            </Link>
          </CardContent>
        </Card>
      </div>

      {/* Saved Wishlist & Notifications */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardContent className="space-y-3">
            <div className="flex items-center gap-2">
              <Heart className="h-5 w-5 text-red-500" />
              <h2 className="text-lg font-bold text-[#0F172A]">
                Saved Destinations Wishlist ({saved.length})
              </h2>
            </div>
            {saved.length === 0 ? (
              <p className="text-sm text-slate-500">
                No saved destinations yet. Click the heart icon in Explore to
                bookmark places.
              </p>
            ) : (
              <div className="space-y-2">
                {saved.map((d) => (
                  <Link
                    key={d.slug}
                    href={`/destinations/${d.slug}`}
                    className="flex items-center justify-between rounded-xl border border-slate-200 p-3 hover:bg-slate-50 text-sm"
                  >
                    <div>
                      <p className="font-semibold text-[#0F172A]">{d.name}</p>
                      <p className="text-xs text-slate-500">
                        {d.city}, {d.state_or_region}
                      </p>
                    </div>
                    <span className="font-semibold text-[#3730A3]">
                      {formatCurrency(d.estimated_budget_inr)}
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardContent className="space-y-3">
            <div className="flex items-center gap-2">
              <Bell className="h-5 w-5 text-[#0EA5E9]" />
              <h2 className="text-lg font-bold text-[#0F172A]">
                Notifications ({notifications.length})
              </h2>
            </div>
            {notifications.length === 0 ? (
              <p className="text-sm text-slate-500">No notifications yet.</p>
            ) : (
              <div className="space-y-2">
                {notifications.slice(0, 6).map((n) => (
                  <div
                    key={n.id}
                    className="rounded-xl border border-slate-200 p-3 text-xs space-y-1"
                  >
                    <p className="font-semibold text-[#0F172A]">{n.title}</p>
                    <p className="text-slate-600">{n.message}</p>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
