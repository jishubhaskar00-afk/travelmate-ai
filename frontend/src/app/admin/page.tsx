"use client";

import React, { useEffect, useState } from "react";
import { Loader2, ShieldCheck, Users } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { apiRequest } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

interface AdminStats {
  total_users: number;
  total_trips: number;
  total_destinations: number;
  total_categories: number;
  active_group_trips: number;
  popular_destinations: Array<{
    slug: string;
    name: string;
    state: string;
    popularity_score: number;
    estimated_budget_inr: number;
  }>;
}

interface AdminUser {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

export default function AdminDashboardPage() {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAdmin() {
    setLoading(true);
    setError(null);
    try {
      const [s, u] = await Promise.all([
        apiRequest<AdminStats>("/api/v1/admin/stats"),
        apiRequest<AdminUser[]>("/api/v1/admin/users"),
      ]);
      setStats(s);
      setUsers(u);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Admin authentication required (admin@travelmate.ai)."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAdmin();
  }, []);

  if (loading) {
    return (
      <div className="py-24 flex justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-[#3730A3]" />
      </div>
    );
  }

  if (error || !stats) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-20 text-center space-y-3">
        <ShieldCheck className="mx-auto h-10 w-10 text-[#3730A3]" />
        <h1 className="text-2xl font-bold text-[#0F172A]">Admin Access Only</h1>
        <p className="text-sm text-slate-600">{error}</p>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8 space-y-8">
      <div>
        <Badge variant="indigo">Platform Administration</Badge>
        <h1 className="mt-2 text-3xl font-bold text-[#0F172A]">Admin Dashboard</h1>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <Card><CardContent className="p-4"><p className="text-xs text-slate-500">Users</p><p className="text-2xl font-bold">{stats.total_users}</p></CardContent></Card>
        <Card><CardContent className="p-4"><p className="text-xs text-slate-500">Trips</p><p className="text-2xl font-bold">{stats.total_trips}</p></CardContent></Card>
        <Card><CardContent className="p-4"><p className="text-xs text-slate-500">Destinations</p><p className="text-2xl font-bold">{stats.total_destinations}</p></CardContent></Card>
        <Card><CardContent className="p-4"><p className="text-xs text-slate-500">Categories</p><p className="text-2xl font-bold">{stats.total_categories}</p></CardContent></Card>
        <Card><CardContent className="p-4"><p className="text-xs text-slate-500">Group Trips</p><p className="text-2xl font-bold">{stats.active_group_trips}</p></CardContent></Card>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardContent className="space-y-3">
            <h2 className="font-bold text-[#0F172A]">Top Popular Destinations</h2>
            {stats.popular_destinations.map((d) => (
              <div key={d.slug} className="flex items-center justify-between text-sm border-b border-slate-100 pb-2">
                <span>{d.name} ({d.state})</span>
                <span className="font-semibold text-[#3730A3]">
                  {formatCurrency(d.estimated_budget_inr)}
                </span>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardContent className="space-y-3">
            <div className="flex items-center gap-2">
              <Users className="h-5 w-5 text-[#3730A3]" />
              <h2 className="font-bold text-[#0F172A]">User Management</h2>
            </div>
            {users.map((u) => (
              <div key={u.id} className="flex items-center justify-between text-xs border-b border-slate-100 pb-2">
                <div>
                  <p className="font-semibold text-[#0F172A]">{u.full_name} ({u.role})</p>
                  <p className="text-slate-500">{u.email}</p>
                </div>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={async () => {
                    await apiRequest(`/api/v1/admin/users/${u.id}/toggle-active`, {
                      method: "PATCH",
                    });
                    await loadAdmin();
                  }}
                >
                  {u.is_active ? "Active" : "Disabled"}
                </Button>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
