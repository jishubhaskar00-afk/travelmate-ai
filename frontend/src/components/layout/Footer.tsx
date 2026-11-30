import Link from "next/link";
import { Compass, Globe, Mail, MapPin } from "lucide-react";

export function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-[#0F172A] text-slate-300">
      <div className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 gap-10 md:grid-cols-2 lg:grid-cols-4">
          {/* Brand */}
          <div className="space-y-4">
            <Link href="/" className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#3730A3] to-[#0EA5E9] text-white">
                <Compass className="h-5 w-5" />
              </div>
              <span className="text-lg font-bold text-white">
                TravelMate <span className="text-[#0EA5E9]">AI</span>
              </span>
            </Link>
            <p className="text-sm text-slate-400 leading-relaxed">
              Your intelligent travel companion for discovering destinations,
              building AI-powered itineraries, tracking budgets, and planning
              unforgettable group adventures.
            </p>
          </div>

          {/* Platform */}
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-white">
              Platform
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm">
              <li>
                <Link href="/explore" className="hover:text-white transition-colors">
                  Explore Destinations
                </Link>
              </li>
              <li>
                <Link href="/ai-planner" className="hover:text-white transition-colors">
                  AI Travel Planner
                </Link>
              </li>
              <li>
                <Link href="/trips" className="hover:text-white transition-colors">
                  My Trips & Budgets
                </Link>
              </li>
              <li>
                <Link href="/dashboard" className="hover:text-white transition-colors">
                  Traveler Dashboard
                </Link>
              </li>
            </ul>
          </div>

          {/* Categories */}
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-white">
              Travel Styles
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm">
              <li>
                <Link href="/explore?category=Beaches" className="hover:text-white transition-colors">
                  Beaches & Islands
                </Link>
              </li>
              <li>
                <Link href="/explore?category=Mountains" className="hover:text-white transition-colors">
                  Mountains & Trekking
                </Link>
              </li>
              <li>
                <Link href="/explore?category=Cultural+Destinations" className="hover:text-white transition-colors">
                  Cultural & Heritage
                </Link>
              </li>
              <li>
                <Link href="/explore?category=Budget+Travel" className="hover:text-white transition-colors">
                  Budget-Friendly Trips
                </Link>
              </li>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h3 className="text-sm font-semibold uppercase tracking-wider text-white">
              Connect
            </h3>
            <ul className="mt-4 space-y-3 text-sm text-slate-400">
              <li className="flex items-center gap-2">
                <Mail className="h-4 w-4 text-[#0EA5E9]" />
                <span>support@travelmate.ai</span>
              </li>
              <li className="flex items-center gap-2">
                <Globe className="h-4 w-4 text-[#10B981]" />
                <span>Available Worldwide</span>
              </li>
              <li className="flex items-center gap-2">
                <MapPin className="h-4 w-4 text-[#0EA5E9]" />
                <span>Powered by Google Gemini & Maps</span>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-12 border-t border-slate-800 pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <p>&copy; {new Date().getFullYear()} TravelMate AI. All rights reserved.</p>
          <div className="flex gap-6">
            <Link href="/#how-it-works" className="hover:text-slate-300">
              How It Works
            </Link>
            <Link href="/login" className="hover:text-slate-300">
              Sign In
            </Link>
            <Link href="/register" className="hover:text-slate-300">
              Create Account
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
