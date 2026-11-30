export interface DestinationPreview {
  slug: string;
  name: string;
  city: string;
  country: string;
  category: string;
  tag: "Featured" | "Popular" | "Trending" | "Recommended" | "Budget";
  rating: number;
  estimatedBudgetInr: number;
  bestTime: string;
  imageUrl: string;
  shortDescription: string;
}

export const TRAVEL_CATEGORIES = [
  { name: "Beaches", icon: "Waves", count: 14 },
  { name: "Mountains", icon: "Mountain", count: 18 },
  { name: "Adventure", icon: "Compass", count: 12 },
  { name: "Historical Places", icon: "Landmark", count: 16 },
  { name: "Nature", icon: "Trees", count: 15 },
  { name: "Cultural Destinations", icon: "Globe", count: 19 },
  { name: "Religious Tourism", icon: "Sparkles", count: 22 },
  { name: "Wildlife", icon: "Binoculars", count: 9 },
  { name: "Luxury Travel", icon: "Gem", count: 11 },
  { name: "Budget Travel", icon: "Wallet", count: 24 },
];

export const HOMEPAGE_DESTINATIONS: DestinationPreview[] = [
  {
    slug: "kedarnath-dham",
    name: "Kedarnath Dham & Jyotirlinga",
    city: "Kedarnath, Uttarakhand",
    country: "India",
    category: "Religious Tourism",
    tag: "Featured",
    rating: 4.9,
    estimatedBudgetInr: 18500,
    bestTime: "May - Jun, Sep - Oct",
    imageUrl: "/images/Kedarnath Dham & Jyotirlinga.jpg",
    shortDescription:
      "High-altitude Himalayan Jyotirlinga and sacred pillar of the Uttarakhand Char Dham Yatra.",
  },
  {
    slug: "kashi-vishwanath-varanasi",
    name: "Kashi Vishwanath & Varanasi",
    city: "Varanasi, Uttar Pradesh",
    country: "India",
    category: "Religious Tourism",
    tag: "Popular",
    rating: 4.9,
    estimatedBudgetInr: 7500,
    bestTime: "Oct - Mar",
    imageUrl: "/images/Kashi Vishwanath & Varanasi.jpg",
    shortDescription:
      "Eternal city of Ganga Aarti, sacred ghats, and the golden Kashi Vishwanath Jyotirlinga.",
  },
  {
    slug: "leh-ladakh",
    name: "Leh-Ladakh",
    city: "Leh, Ladakh",
    country: "India",
    category: "Adventure",
    tag: "Trending",
    rating: 4.9,
    estimatedBudgetInr: 55000,
    bestTime: "May - Sep",
    imageUrl:
      "https://images.unsplash.com/photo-1581793745862-99fde7fa73d2?auto=format&fit=crop&w=1000&q=80",
    shortDescription:
      "Turquoise Pangong Lake, Khardung La Pass, Nubra Valley dunes, and Tibetan monasteries.",
  },
  {
    slug: "mahakaleshwar-ujjain",
    name: "Mahakaleshwar Jyotirlinga",
    city: "Ujjain, Madhya Pradesh",
    country: "India",
    category: "Religious Tourism",
    tag: "Budget",
    rating: 4.9,
    estimatedBudgetInr: 6500,
    bestTime: "Oct - Mar",
    imageUrl: "/images/Mahakaleshwar Jyotirlinga.jpg",
    shortDescription:
      "Sacred Dakshinamukhi Jyotirlinga renowned for pre-dawn Bhasma Aarti and Mahakal Lok.",
  },
  {
    slug: "agra-taj-mahal",
    name: "Agra & Taj Mahal",
    city: "Agra, Uttar Pradesh",
    country: "India",
    category: "Historical Places",
    tag: "Budget",
    rating: 4.9,
    estimatedBudgetInr: 8500,
    bestTime: "Oct - Mar",
    imageUrl:
      "https://images.unsplash.com/photo-1564507592333-c60657eea523?auto=format&fit=crop&w=1000&q=80",
    shortDescription:
      "Sunrise views of the Taj Mahal, Agra Fort, and Fatehpur Sikri Mughal heritage.",
  },
  {
    slug: "kerala-munnar-alleppey",
    name: "Kerala Backwaters & Munnar",
    city: "Alleppey & Munnar, Kerala",
    country: "India",
    category: "Nature",
    tag: "Recommended",
    rating: 4.9,
    estimatedBudgetInr: 36000,
    bestTime: "Sep - Mar",
    imageUrl:
      "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=1000&q=80",
    shortDescription:
      "Emerald Munnar tea hills paired with tranquil Alleppey houseboat cruises.",
  },
];
