import Image from "next/image";
import Link from "next/link";
import { Calendar, MapPin, Star } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { DestinationPreview } from "@/data/destinations";
import { formatCurrency } from "@/lib/utils";

export function DestinationCard({
  destination,
}: {
  destination: DestinationPreview;
}) {
  return (
    <Link href={`/destinations/${destination.slug}`} className="group block">
      <Card className="overflow-hidden h-full hover:-translate-y-1 hover:shadow-lg transition-all duration-300">
        <div className="relative h-56 w-full overflow-hidden bg-slate-200">
          <Image
            src={destination.imageUrl}
            alt={`${destination.name}, ${destination.country}`}
            fill
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
            className="object-cover group-hover:scale-105 transition-transform duration-500"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 via-transparent to-transparent" />
          <div className="absolute top-3 left-3">
            <Badge
              variant={
                destination.tag === "Budget"
                  ? "emerald"
                  : destination.tag === "Trending"
                  ? "sky"
                  : "indigo"
              }
              className="backdrop-blur-md bg-white/90"
            >
              {destination.tag}
            </Badge>
          </div>
          <div className="absolute top-3 right-3 flex items-center gap-1 rounded-full bg-white/95 px-2.5 py-1 text-xs font-semibold text-[#0F172A] shadow-sm">
            <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
            {destination.rating.toFixed(1)}
          </div>
          <div className="absolute bottom-3 left-3 right-3 text-white">
            <p className="text-lg font-bold leading-tight">{destination.name}</p>
            <p className="flex items-center gap-1 text-xs text-slate-200">
              <MapPin className="h-3 w-3" />
              {destination.city}, {destination.country}
            </p>
          </div>
        </div>

        <div className="p-4 space-y-3">
          <p className="text-sm text-slate-600 line-clamp-2">
            {destination.shortDescription}
          </p>
          <div className="flex items-center justify-between pt-2 border-t border-slate-100 text-xs text-slate-500">
            <span className="flex items-center gap-1">
              <Calendar className="h-3.5 w-3.5 text-[#0EA5E9]" />
              {destination.bestTime}
            </span>
            <span className="font-semibold text-[#3730A3]">
              Est. {formatCurrency(destination.estimatedBudgetInr)}
            </span>
          </div>
        </div>
      </Card>
    </Link>
  );
}
