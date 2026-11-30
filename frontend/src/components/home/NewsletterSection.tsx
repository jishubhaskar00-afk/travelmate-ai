"use client";

import React, { useState } from "react";
import { CheckCircle2, Mail } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export function NewsletterSection() {
  const [email, setEmail] = useState("");
  const [subscribed, setSubscribed] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim()) return;
    setSubscribed(true);
    setEmail("");
  };

  return (
    <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="rounded-3xl bg-gradient-to-br from-[#3730A3] via-[#312E81] to-[#0EA5E9] p-8 sm:p-12 text-white shadow-xl">
        <div className="mx-auto max-w-2xl text-center space-y-4">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-white/15 backdrop-blur-sm">
            <Mail className="h-6 w-6 text-white" />
          </div>
          <h2 className="text-2xl sm:text-3xl font-bold tracking-tight">
            Get Smart Travel Deals & AI Destination Guides
          </h2>
          <p className="text-sm sm:text-base text-indigo-100">
            Join 25,000+ travelers receiving seasonal weather alerts, budget
            hacks, and curated AI itineraries every week.
          </p>

          {subscribed ? (
            <div className="mt-6 inline-flex items-center gap-2 rounded-xl bg-emerald-500/20 border border-emerald-300/40 px-5 py-3 text-sm font-medium text-emerald-100">
              <CheckCircle2 className="h-5 w-5 text-emerald-300" />
              You&apos;re subscribed! Watch your inbox for your first AI travel digest.
            </div>
          ) : (
            <form
              onSubmit={handleSubmit}
              className="mt-6 flex flex-col sm:flex-row gap-3 max-w-md mx-auto"
            >
              <Input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Enter your email address"
                className="bg-white text-[#0F172A] border-0 h-11"
              />
              <Button
                type="submit"
                variant="accent"
                size="lg"
                className="h-11 shrink-0"
              >
                Subscribe
              </Button>
            </form>
          )}
        </div>
      </div>
    </section>
  );
}
