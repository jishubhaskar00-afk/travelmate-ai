"use client";

import React from "react";
import { ExternalLink, MapPin } from "lucide-react";

interface MapPinItem {
  label: string;
  lat?: number | null;
  lng?: number | null;
}

export function InteractiveMap({
  title,
  query,
  lat,
  lng,
  pins = [],
}: {
  title: string;
  query: string;
  lat?: number;
  lng?: number;
  pins?: MapPinItem[];
}) {
  const gmapsKey = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY;
  const hasCoords = typeof lat === "number" && typeof lng === "number";

  const embedUrl = gmapsKey
    ? `https://www.google.com/maps/embed/v1/place?key=${gmapsKey}&q=${encodeURIComponent(
        hasCoords ? `${lat},${lng}` : query
      )}`
    : hasCoords
    ? `https://www.openstreetmap.org/export/embed.html?bbox=${lng - 0.08}%2C${
        lat - 0.08
      }%2C${lng + 0.08}%2C${lat + 0.08}&layer=mapnik&marker=${lat}%2C${lng}`
    : `https://www.openstreetmap.org/export/embed.html?bbox=68.0%2C8.0%2C97.0%2C35.5&layer=mapnik`;

  const externalMapsUrl = hasCoords
    ? `https://www.google.com/maps/search/?api=1&query=${lat},${lng}`
    : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`;

  return (
    <div className="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-sm">
      <div className="flex items-center justify-between px-4 py-3 border-b border-slate-100 bg-slate-50/70">
        <div className="flex items-center gap-2">
          <MapPin className="h-4 w-4 text-[#3730A3]" />
          <span className="text-sm font-semibold text-[#0F172A]">{title}</span>
        </div>
        <a
          href={externalMapsUrl}
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1 text-xs font-semibold text-[#3730A3] hover:underline"
        >
          Open in Google Maps <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </div>

      <div className="relative h-72 w-full bg-slate-100">
        <iframe
          title={title}
          src={embedUrl}
          className="h-full w-full border-0"
          loading="lazy"
          referrerPolicy="no-referrer-when-downgrade"
        />
      </div>

      {pins.length > 0 && (
        <div className="p-3.5 bg-slate-50 border-t border-slate-100 flex flex-wrap gap-2">
          {pins.map((p, idx) => (
            <a
              key={`${p.label}-${idx}`}
              href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
                p.label
              )}`}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 rounded-full bg-white border border-slate-200 px-3 py-1 text-xs font-medium text-slate-700 hover:border-[#3730A3] hover:text-[#3730A3]"
            >
              <span className="flex h-4 w-4 items-center justify-center rounded-full bg-[#3730A3] text-[10px] font-bold text-white">
                {idx + 1}
              </span>
              {p.label}
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
