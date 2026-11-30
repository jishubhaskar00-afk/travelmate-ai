from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.entities import (
    Attraction,
    Destination,
    DestinationCategory,
    Hotel,
    User,
    UserProfile,
)
from app.models.enums import UserRole

CATEGORIES = [
    ("Beaches", "beaches", "Sun-kissed coastlines, islands, and coastal retreats.", "Waves"),
    ("Mountains", "mountains", "Himalayan peaks, hill stations, and alpine valleys.", "Mountain"),
    ("Adventure", "adventure", "Trekking, rafting, paragliding, and high-altitude expeditions.", "Compass"),
    ("Historical Places", "historical-places", "UNESCO monuments, forts, palaces, and ancient ruins.", "Landmark"),
    ("Nature", "nature", "Tea gardens, backwaters, waterfalls, and serene forests.", "Trees"),
    ("Cultural Destinations", "cultural-destinations", "Heritage cities, classical arts, and vibrant local traditions.", "Globe"),
    ("Religious Tourism", "religious-tourism", "12 Jyotirlingas, Uttarakhand Char Dham, and sacred pilgrimage circuits.", "Sparkles"),
    ("Wildlife", "wildlife", "National parks, tiger reserves, and biodiversity sanctuaries.", "Binoculars"),
    ("Luxury Travel", "luxury-travel", "Palace stays, private resorts, and curated premium experiences.", "Gem"),
    ("Budget Travel", "budget-travel", "High-value trips starting from ₹5,000 with affordable stays.", "Wallet"),
]


def _dest(
    slug: str,
    name: str,
    city: str,
    state: str,
    country: str,
    category: str,
    budget_inr: int,
    best_time: str,
    weather: str,
    weather_pref: str,
    lat: float,
    lng: float,
    image_url: str,
    short_desc: str,
    desc: str,
    activities: list[str],
    transport: str,
    circuit_tag: str | None = None,
    rating: float = 4.8,
    popularity: int = 90,
    featured: bool = False,
) -> dict:
    tier = (
        "Budget (₹5k–₹15k)"
        if budget_inr <= 15000
        else "Economy (₹15k–₹35k)"
        if budget_inr <= 35000
        else "Balanced (₹35k–₹75k)"
        if budget_inr <= 75000
        else "Comfort (₹75k–₹1.5L)"
        if budget_inr <= 150000
        else "Luxury (₹1.5L–₹5L)"
    )
    return {
        "slug": slug,
        "name": name,
        "city": city,
        "state_or_region": state,
        "country": country,
        "category_slug": category,
        "circuit_tag": circuit_tag,
        "short_description": short_desc,
        "description": desc,
        "image_url": image_url,
        "gallery_urls": [image_url],
        "estimated_budget_inr": budget_inr,
        "budget_tier": tier,
        "best_time_to_visit": best_time,
        "weather_summary": weather,
        "weather_preference": weather_pref,
        "local_transport": transport,
        "popular_activities": activities,
        "latitude": lat,
        "longitude": lng,
        "rating": rating,
        "popularity_score": popularity,
        "is_featured": featured,
    }


IMG_TEMPLE = "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=80"
IMG_HIMALAYA = "https://images.unsplash.com/photo-1589182373726-e4f658ab50f0?auto=format&fit=crop&w=1000&q=80"
IMG_VARANASI = "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=80"
IMG_TAJ = "https://images.unsplash.com/photo-1564507592333-c60657eea523?auto=format&fit=crop&w=1000&q=80"
IMG_JAIPUR = "https://images.unsplash.com/photo-1477587458883-47145ed94245?auto=format&fit=crop&w=1000&q=80"
IMG_GOA = "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1000&q=80"
IMG_KERALA = "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=1000&q=80"
IMG_LADAKH = "https://images.unsplash.com/photo-1581793745862-99fde7fa73d2?auto=format&fit=crop&w=1000&q=80"
IMG_DARJEELING = "https://images.unsplash.com/photo-1544735716-392fe2489ffa?auto=format&fit=crop&w=1000&q=80"
IMG_RISHIKESH = "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=1000&q=80"
IMG_UDAIPUR = "https://images.unsplash.com/photo-1595658658481-d53d3f999875?auto=format&fit=crop&w=1000&q=80"
IMG_HAMPI = "https://images.unsplash.com/photo-1600100397608-f010f423b971?auto=format&fit=crop&w=1000&q=80"
IMG_AMRITSAR = "https://images.unsplash.com/photo-1514222134-b57cbb8ce073?auto=format&fit=crop&w=1000&q=80"
IMG_ANDAMAN = "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=80"

DESTINATIONS_DATA = [
    # === 12 JYOTIRLINGAS ===
    _dest(
        "somnath-jyotirlinga", "Somnath Jyotirlinga", "Veraval", "Gujarat", "India",
        "religious-tourism", 9500, "Oct - Mar", "24°C - 32°C Coastal Breeze", "Pleasant",
        20.8880, 70.4012, IMG_TEMPLE,
        "The first of the 12 Jyotirlingas, standing majestically on the Arabian Sea coast.",
        "Somnath Temple in Prabhas Patan is revered as the eternal shrine of Lord Shiva overlooking the Arabian Sea, famous for its Chalukya architecture and evening light-and-sound show.",
        ["Somnath Temple Darshan", "Triveni Sangam", "Bhalka Tirth", "Evening Aarti & Light Show"],
        "Veraval Railway Station (7 km), Diu Airport (85 km), state buses & local autos.",
        circuit_tag="12-jyotirlinga", rating=4.9, popularity=96, featured=True,
    ),
    _dest(
        "mallikarjuna-srisailam", "Mallikarjuna Jyotirlinga", "Srisailam", "Andhra Pradesh", "India",
        "religious-tourism", 11000, "Sep - Mar", "22°C - 30°C Forest Hills", "Pleasant",
        16.0735, 78.8687, IMG_HIMALAYA,
        "Sacred Jyotirlinga and Shakti Peetha nestled in the Nallamala Hills along the Krishna River.",
        "Sri Bhramaramba Mallikarjuna Swamy Temple is one of India's rare shrines combining both a Jyotirlinga and a Shakti Peetha amidst scenic forest ghats.",
        ["Mallikarjuna Temple Darshan", "Patala Ganga Ropeway", "Srisailam Dam", "Akkamahadevi Caves"],
        "Markapur Road Railway Station (85 km), Hyderabad Airport (215 km), APSRTC buses.",
        circuit_tag="12-jyotirlinga", rating=4.8, popularity=89,
    ),
    _dest(
        "mahakaleshwar-ujjain", "Mahakaleshwar Jyotirlinga", "Ujjain", "Madhya Pradesh", "India",
        "religious-tourism", 6500, "Oct - Mar", "18°C - 30°C Dry Pleasant", "Pleasant",
        23.1828, 75.7682, IMG_TEMPLE,
        "Home to the iconic Bhasma Aarti and the grand Mahakal Lok Corridor on the Shipra River.",
        "Mahakaleshwar is the only south-facing (Dakshinamukhi) Jyotirlinga, renowned for its pre-dawn Bhasma Aarti and the sprawling Mahakal Lok cultural corridor.",
        ["Bhasma Aarti", "Mahakal Lok Corridor", "Ram Ghat Shipra Aarti", "Kal Bhairav Temple"],
        "Ujjain Junction (2 km), Indore Airport (55 km), e-rickshaws & city buses.",
        circuit_tag="12-jyotirlinga", rating=4.9, popularity=98, featured=True,
    ),
    _dest(
        "omkareshwar-jyotirlinga", "Omkareshwar Jyotirlinga", "Mandhata", "Madhya Pradesh", "India",
        "religious-tourism", 7000, "Oct - Mar", "20°C - 31°C Riverfront", "Pleasant",
        22.2455, 76.1510, IMG_RISHIKESH,
        "Sacred Narmada river island naturally shaped like the holy 'Om' symbol.",
        "Located on Mandhata Island in the Narmada River, Omkareshwar offers serene ghats, suspension bridges, and ancient Shiva shrines.",
        ["Omkareshwar & Mamleshwar Darshan", "Narmada Parikrama", "Boat Ride", "Ahilya Ghat"],
        "Omkareshwar Road Station (12 km), Indore Airport (77 km), shared cabs & buses.",
        circuit_tag="12-jyotirlinga", rating=4.8, popularity=88,
    ),
    _dest(
        "kedarnath-dham", "Kedarnath Dham & Jyotirlinga", "Kedarnath", "Uttarakhand", "India",
        "religious-tourism", 18500, "May - Jun, Sep - Oct", "4°C - 16°C Crisp Alpine", "Cold",
        30.7346, 79.0669, IMG_HIMALAYA,
        "High-altitude Himalayan Jyotirlinga and part of Uttarakhand's sacred Char Dham.",
        "Situated at 3,583 m near the Mandakini River, Kedarnath is both one of the 12 Jyotirlingas and a centerpiece of the Uttarakhand Char Dham yatra.",
        ["Kedarnath Temple Darshan", "16 km Gaurikund Trek", "Bhairavnath Temple", "Vasuki Tal"],
        "Rishikesh/Haridwar to Sonprayag by road, shuttle to Gaurikund, 16 km trek/pony/heli.",
        circuit_tag="char-dham,12-jyotirlinga", rating=4.9, popularity=99, featured=True,
    ),
    _dest(
        "bhimashankar-jyotirlinga", "Bhimashankar Jyotirlinga", "Khed", "Maharashtra", "India",
        "religious-tourism", 6000, "Jul - Feb", "16°C - 26°C Misty Sahyadri", "Cool",
        19.0720, 73.5356, IMG_DARJEELING,
        "Sahyadri mountain Jyotirlinga surrounded by lush wildlife sanctuary forests.",
        "Set at the source of the Bhima River in the Western Ghats, Bhimashankar combines Hemadpanthi temple architecture with misty rainforest trails.",
        ["Bhimashankar Temple", "Bhimashankar Wildlife Sanctuary", "Hanuman Lake", "Gupt Bhimashankar"],
        "Pune (110 km) and Mumbai (215 km) via MSRTC buses or private taxis.",
        circuit_tag="12-jyotirlinga", rating=4.7, popularity=86,
    ),
    _dest(
        "kashi-vishwanath-varanasi", "Kashi Vishwanath & Varanasi", "Varanasi", "Uttar Pradesh", "India",
        "religious-tourism", 7500, "Oct - Mar", "14°C - 28°C Winter Sun", "Pleasant",
        25.3109, 83.0107, IMG_VARANASI,
        "Eternal city of ghats, Ganga Aarti, and the golden Kashi Vishwanath Dham.",
        "One of the world's oldest living cities, Varanasi hosts the revered Kashi Vishwanath Jyotirlinga and mesmerizing evening Ganga Aarti at Dashashwamedh Ghat.",
        ["Kashi Vishwanath Corridor", "Dashashwamedh Ganga Aarti", "Sunrise Boat Ride", "Sarnath"],
        "Varanasi Junction (4 km), Lal Bahadur Shastri Airport (25 km), auto-rickshaws.",
        circuit_tag="12-jyotirlinga", rating=4.9, popularity=98, featured=True,
    ),
    _dest(
        "trimbakeshwar-jyotirlinga", "Trimbakeshwar Jyotirlinga", "Trimbak", "Maharashtra", "India",
        "religious-tourism", 6500, "Jul - Feb", "18°C - 28°C Hills", "Pleasant",
        19.9322, 73.5307, IMG_TEMPLE,
        "Origin of the sacred Godavari River at the foothills of Brahmagiri.",
        "Known for its unique three-faced lingam symbolizing Brahma, Vishnu, and Mahesh, Trimbakeshwar sits beside scenic Sahyadri hills near Nashik.",
        ["Trimbakeshwar Temple", "Kushavarta Kund", "Brahmagiri Hill Trek", "Anjaneri Fort"],
        "Nashik Road Railway Station (38 km), frequent city buses & cabs.",
        circuit_tag="12-jyotirlinga", rating=4.8, popularity=90,
    ),
    _dest(
        "vaidyanath-deoghar", "Baidyanath (Vaidyanath) Jyotirlinga", "Deoghar", "Jharkhand", "India",
        "religious-tourism", 5500, "Oct - Mar", "16°C - 29°C Mild", "Pleasant",
        24.4925, 86.7000, IMG_TEMPLE,
        "Revered Baba Baidyanath Dham famous for Shravan Kanwar pilgrimage.",
        "Deoghar's Baba Baidyanath Temple complex houses 22 temples and is one of eastern India's most important spiritual hubs.",
        ["Baba Baidyanath Darshan", "Trikut Parvat Ropeway", "Nandan Pahar", "Tapovan Caves"],
        "Jasidih Junction (7 km), Deoghar Airport (10 km), e-rickshaws.",
        circuit_tag="12-jyotirlinga", rating=4.7, popularity=87,
    ),
    _dest(
        "nageshwar-dwarka", "Nageshwar Jyotirlinga & Dwarka", "Dwarka", "Gujarat", "India",
        "religious-tourism", 10500, "Oct - Mar", "22°C - 32°C Coastal", "Pleasant",
        22.3358, 69.0867, IMG_GOA,
        "Coastal Jyotirlinga near the sacred kingdom of Dwarkadhish.",
        "Nageshwar Jyotirlinga stands between Dwarka and Bet Dwarka, celebrated for its towering Shiva statue and serene Arabian Sea coastline.",
        ["Nageshwar Temple", "Dwarkadhish Temple", "Bet Dwarka Ferry", "Rukmini Devi Temple"],
        "Dwarka Railway Station (16 km), Jamnagar Airport (137 km), local autos & taxis.",
        circuit_tag="12-jyotirlinga", rating=4.8, popularity=89,
    ),
    _dest(
        "rameshwaram-jyotirlinga", "Ramanathaswamy Jyotirlinga", "Rameswaram", "Tamil Nadu", "India",
        "religious-tourism", 12500, "Oct - Apr", "25°C - 33°C Island Breeze", "Warm",
        9.2881, 79.3174, IMG_ANDAMAN,
        "Southernmost Jyotirlinga famous for the world's longest temple corridor and Pamban Bridge.",
        "Located on Pamban Island, Ramanathaswamy Temple features 22 sacred theerthams, monumental Dravidian corridors, and proximity to Dhanushkodi.",
        ["22 Theertham Snan", "Dhanushkodi Ghost Town", "Pamban Bridge View", "APJ Abdul Kalam Memorial"],
        "Rameswaram Railway Station (2 km), Madurai Airport (175 km), autos & buses.",
        circuit_tag="12-jyotirlinga", rating=4.9, popularity=94,
    ),
    _dest(
        "grishneshwar-ellora", "Grishneshwar Jyotirlinga & Ellora", "Verul", "Maharashtra", "India",
        "religious-tourism", 7500, "Oct - Mar", "18°C - 30°C Heritage", "Pleasant",
        20.0249, 75.1695, IMG_HAMPI,
        "The 12th Jyotirlinga steps away from the UNESCO World Heritage Ellora Caves.",
        "Built in red basalt rock, Grishneshwar is the smallest yet richly carved Jyotirlinga, paired seamlessly with Kailasa Temple at Ellora.",
        ["Grishneshwar Darshan", "Ellora Caves & Kailasa Temple", "Daulatabad Fort", "Bibi Ka Maqbara"],
        "Chhatrapati Sambhajinagar (Aurangabad) Railway Station & Airport (30 km).",
        circuit_tag="12-jyotirlinga", rating=4.8, popularity=88,
    ),

    # === UTTARAKHAND CHAR DHAM (Badrinath, Gangotri, Yamunotri + Kedarnath above) ===
    _dest(
        "badrinath-dham", "Badrinath Dham", "Badrinath", "Uttarakhand", "India",
        "religious-tourism", 16000, "May - Jun, Sep - Oct", "5°C - 17°C Himalayan", "Cold",
        30.7433, 79.4938, IMG_HIMALAYA,
        "Sacred Vishnu shrine of the Uttarakhand Char Dham framed by Neelkanth Peak.",
        "Sitting along the Alaknanda River at 3,133 m, Badrinath Dham is the pinnacle of the Char Dham pilgrimage, paired with Mana—India's first village.",
        ["Badrinath Temple Darshan", "Tapt Kund Hot Spring", "Mana Village & Vasudhara Falls", "Vyas Gufa"],
        "Haridwar/Rishikesh (295 km) via NH-7 scenic mountain highway.",
        circuit_tag="char-dham", rating=4.9, popularity=97, featured=True,
    ),
    _dest(
        "gangotri-dham", "Gangotri Dham", "Gangotri", "Uttarakhand", "India",
        "religious-tourism", 14500, "May - Jun, Sep - Oct", "6°C - 18°C Alpine", "Cold",
        30.9947, 78.9398, IMG_HIMALAYA,
        "Origin seat of Goddess Ganga amidst towering Garhwal deodar forests.",
        "At 3,100 m on the banks of the Bhagirathi River, Gangotri marks the spiritual source of the Ganges and gateway to the Gaumukh glacier trek.",
        ["Gangotri Temple", "Bhagirathi River Aarti", "Surya Kund", "Gaumukh Trek Base"],
        "Rishikesh (265 km) via Uttarkashi and Harsil Valley.",
        circuit_tag="char-dham", rating=4.8, popularity=91,
    ),
    _dest(
        "yamunotri-dham", "Yamunotri Dham", "Yamunotri", "Uttarakhand", "India",
        "religious-tourism", 14000, "May - Jun, Sep - Oct", "6°C - 18°C Mountain", "Cold",
        31.0140, 78.4600, IMG_HIMALAYA,
        "First stop of the Uttarakhand Char Dham, home to thermal springs and Yamuna's source.",
        "Reached via a scenic 6 km trek from Janki Chatti, Yamunotri Temple honors Goddess Yamuna amidst snow-dusted Bandarpunch peaks.",
        ["Yamunotri Temple", "Surya Kund Thermal Spring", "Janki Chatti Trek", "Divya Shila"],
        "Dehradun/Rishikesh to Janki Chatti by road, followed by 6 km trek or palki.",
        circuit_tag="char-dham", rating=4.8, popularity=90,
    ),

    # === ALL-INDIA FAMOUS TOURIST LOCATIONS ===
    _dest(
        "agra-taj-mahal", "Agra & Taj Mahal", "Agra", "Uttar Pradesh", "India",
        "historical-places", 8500, "Oct - Mar", "12°C - 28°C Pleasant", "Pleasant",
        27.1751, 78.0421, IMG_TAJ,
        "Home to the iconic Taj Mahal, Agra Fort, and Mughal architectural wonders.",
        "One of the New Seven Wonders of the World, Agra offers unforgettable sunrise views of the Taj Mahal, red sandstone Agra Fort, and Fatehpur Sikri.",
        ["Taj Mahal Sunrise", "Agra Fort", "Mehtab Bagh", "Fatehpur Sikri"],
        "Gatimaan/Vande Bharat Express from Delhi (1 hr 40 min), Agra Cantt Station.",
        circuit_tag="india-iconic", rating=4.9, popularity=98, featured=True,
    ),
    _dest(
        "jaipur-pink-city", "Jaipur — The Pink City", "Jaipur", "Rajasthan", "India",
        "historical-places", 18000, "Oct - Mar", "14°C - 28°C Royal Winter", "Pleasant",
        26.9124, 75.7873, IMG_JAIPUR,
        "Royal palaces, Amber Fort, Hawa Mahal, and vibrant Rajasthani bazaars.",
        "Rajasthan's capital blends hilltop Rajput forts, astronomical observatories, and heritage havelis with rich handicrafts and cuisine.",
        ["Amber Fort", "Hawa Mahal", "City Palace & Jantar Mantar", "Nahargarh Sunset"],
        "Jaipur International Airport, Jaipur Junction, Jaipur Metro & e-rickshaws.",
        circuit_tag="india-iconic", rating=4.8, popularity=95,
    ),
    _dest(
        "udaipur-city-of-lakes", "Udaipur — City of Lakes", "Udaipur", "Rajasthan", "India",
        "luxury-travel", 45000, "Sep - Mar", "15°C - 29°C Lake Breeze", "Pleasant",
        24.5854, 73.7125, IMG_UDAIPUR,
        "Romantic lakefront palaces, sunset boat rides on Lake Pichola, and Aravalli hills.",
        "Often called the Venice of the East, Udaipur is famous for City Palace, Jag Mandir, Sajjangarh Monsoon Palace, and luxury heritage stays.",
        ["Lake Pichola Boat Ride", "City Palace Museum", "Sajjangarh Fort", "Bagore Ki Haveli"],
        "Maharana Pratap Airport (22 km), Udaipur City Station, auto-rickshaws & cabs.",
        circuit_tag="india-iconic", rating=4.9, popularity=94,
    ),
    _dest(
        "goa-beaches", "Goa Beaches & Heritage", "Panaji", "Goa", "India",
        "beaches", 24000, "Nov - Feb", "24°C - 32°C Tropical Sun", "Warm",
        15.2993, 74.1240, IMG_GOA,
        "Golden beaches, Portuguese churches, water sports, and vibrant coastal nightlife.",
        "From serene Palolem and Agonda in South Goa to lively Baga, Chapora Fort, and UNESCO churches of Old Goa.",
        ["Baga & Palolem Beaches", "Old Goa Basilica", "Dudhsagar Falls", "Water Sports"],
        "Dabolim & Mopa Airports, Madgaon Junction, rented scooters & cabs.",
        circuit_tag="india-iconic", rating=4.8, popularity=97,
    ),
    _dest(
        "kerala-munnar-alleppey", "Kerala Backwaters & Munnar", "Alleppey & Munnar", "Kerala", "India",
        "nature", 36000, "Sep - Mar", "18°C - 30°C Lush Tropical", "Pleasant",
        9.4981, 76.3388, IMG_KERALA,
        "Misty tea plantations in Munnar paired with serene Alleppey houseboat cruises.",
        "God's Own Country combines emerald Western Ghat tea hills, Eravikulam National Park, and tranquil palm-fringed backwaters.",
        ["Alleppey Houseboat Stay", "Munnar Tea Gardens", "Eravikulam National Park", "Kathakali Show"],
        "Kochi International Airport, Ernakulam Junction, KSRTC buses & cabs.",
        circuit_tag="india-iconic", rating=4.9, popularity=96,
    ),
    _dest(
        "leh-ladakh", "Leh-Ladakh", "Leh", "Ladakh", "India",
        "adventure", 55000, "May - Sep", "5°C - 22°C High Altitude", "Cold",
        34.1526, 77.5771, IMG_LADAKH,
        "Turquoise Pangong Lake, Khardung La Pass, and ancient Tibetan monasteries.",
        "A bucket-list Himalayan expedition featuring dramatic moonscapes, Nubra Valley dunes, Magnetic Hill, and centuries-old gompas.",
        ["Pangong Tso Lake", "Nubra Valley & Hunder Dunes", "Khardung La Pass", "Thiksey Monastery"],
        "Kushok Bakula Rimpochee Airport (Leh), Manali-Leh & Srinagar-Leh highways.",
        circuit_tag="india-iconic", rating=4.9, popularity=97, featured=True,
    ),
    _dest(
        "rishikesh-uttarakhand", "Rishikesh — Yoga & Rafting", "Rishikesh", "Uttarakhand", "India",
        "adventure", 8000, "Sep - Jun", "15°C - 32°C River Valley", "Pleasant",
        30.0869, 78.2676, IMG_RISHIKESH,
        "White-water Ganga rafting, Triveni Ghat Aarti, and Himalayan yoga retreats.",
        "The Yoga Capital of the World offers both serene spiritual ashrams and thrilling river rafting, bungee jumping, and Beatles Ashram exploration.",
        ["Ganga River Rafting", "Triveni Ghat Evening Aarti", "Laxman Jhula", "Beatles Ashram"],
        "Jolly Grant Airport Dehradun (20 km), Yog Nagari Rishikesh Station.",
        circuit_tag="india-iconic", rating=4.8, popularity=93,
    ),
    _dest(
        "darjeeling-west-bengal", "Darjeeling", "Darjeeling", "West Bengal", "India",
        "mountains", 22000, "Mar - May, Oct - Dec", "8°C - 20°C Misty Hills", "Cool",
        27.0410, 88.2663, IMG_DARJEELING,
        "Kanchenjunga sunrises, UNESCO Toy Train, and world-famous tea estates.",
        "Queen of the Hills in the Eastern Himalayas offering Tiger Hill sunrises, Batasia Loop, Happy Valley Tea Estate, and vibrant Mall Road.",
        ["Tiger Hill Sunrise", "Darjeeling Himalayan Railway", "Batasia Loop", "Happy Valley Tea Estate"],
        "New Jalpaiguri (NJP) & Bagdogra Airport (70 km), shared jeeps & cabs.",
        circuit_tag="india-iconic", rating=4.8, popularity=92,
    ),
    _dest(
        "andaman-islands", "Andaman & Nicobar Islands", "Port Blair & Havelock", "Andaman & Nicobar", "India",
        "beaches", 68000, "Oct - May", "24°C - 31°C Island Tropical", "Warm",
        11.6234, 92.7265, IMG_ANDAMAN,
        "Radhanagar Beach, coral reefs, scuba diving, and Cellular Jail history.",
        "Crystal-clear turquoise waters, Neil Island natural bridge, Havelock Island scuba diving, and historic Cellular Jail light show.",
        ["Radhanagar Beach", "Scuba Diving at Havelock", "Cellular Jail Light Show", "Ross Island"],
        "Veer Savarkar International Airport (Port Blair), Makruzz high-speed ferries.",
        circuit_tag="india-iconic", rating=4.9, popularity=94,
    ),
    _dest(
        "hampi-karnataka", "Hampi Heritage Ruins", "Hampi", "Karnataka", "India",
        "historical-places", 9000, "Oct - Feb", "18°C - 30°C Boulder Valley", "Pleasant",
        15.3350, 76.4600, IMG_HAMPI,
        "UNESCO Vijayanagara Empire stone chariots, boulder landscapes, and Tungabhadra river.",
        "A surreal open-air museum of 14th-century temples, Vittala Stone Chariot, Virupaksha Temple, and golden sunsets from Matanga Hill.",
        ["Vittala Temple & Stone Chariot", "Virupaksha Temple", "Matanga Hill Sunset", "Coracle Ride"],
        "Hosapete Junction (13 km), Hubballi Airport (160 km), autos & rented cycles.",
        circuit_tag="india-iconic", rating=4.8, popularity=89,
    ),
    _dest(
        "amritsar-golden-temple", "Amritsar — Golden Temple", "Amritsar", "Punjab", "India",
        "cultural-destinations", 7000, "Oct - Mar", "10°C - 26°C Crisp", "Pleasant",
        31.6200, 74.8765, IMG_AMRITSAR,
        "Harmandir Sahib (Golden Temple), Jallianwala Bagh, and Wagah Border ceremony.",
        "Amritsar offers profound spiritual serenity at the Golden Temple, the world's largest community kitchen (Langar), and rich Punjabi culinary heritage.",
        ["Golden Temple Darshan", "Wagah Border Retreat", "Jallianwala Bagh", "Partition Museum"],
        "Sri Guru Ram Dass Jee Airport (11 km), Amritsar Junction, e-rickshaws.",
        circuit_tag="india-iconic", rating=4.9, popularity=95,
    ),
]

LOCAL_IMAGE_MAP: dict[str, str] = {
    "badrinath-dham": "/images/Badrinath Dham.jpg",
    "vaidyanath-deoghar": "/images/Baidyanath (Vaidyanath) Jyotirlinga.webp",
    "bhimashankar-jyotirlinga": "/images/Bhimashankar Jyotirlinga.jpg",
    "darjeeling-west-bengal": "/images/Darjeeling.jpg",
    "gangotri-dham": "/images/Gangotri Dham.webp",
    "grishneshwar-ellora": "/images/Grishneshwar Jyotirlinga & Ellora.jpg",
    "kashi-vishwanath-varanasi": "/images/Kashi Vishwanath & Varanasi.jpg",
    "kedarnath-dham": "/images/Kedarnath Dham & Jyotirlinga.jpg",
    "mahakaleshwar-ujjain": "/images/Mahakaleshwar Jyotirlinga.jpg",
    "mallikarjuna-srisailam": "/images/Mallikarjuna Jyotirlinga.jpg",
    "nageshwar-dwarka": "/images/Nageshwar Jyotirlinga & Dwarka.jpg",
    "omkareshwar-jyotirlinga": "/images/Omkareshwar Jyotirlinga.jpg",
    "rameshwaram-jyotirlinga": "/images/Ramanathaswamy Jyotirlinga.jpg",
    "rishikesh-uttarakhand": "/images/Rishikesh — Yoga & Rafting.jpg",
    "somnath-jyotirlinga": "/images/Somnath Jyotirlinga.jpg",
    "trimbakeshwar-jyotirlinga": "/images/Trimbakeshwar Jyotirlinga.jpg",
    "udaipur-city-of-lakes": "/images/Udaipur — City of Lakes.jpg",
    "yamunotri-dham": "/images/Yamunotri Dham.webp",
}


def seed_database(db: Session) -> None:
    if db.query(DestinationCategory).count() == 0:
        for name, slug, desc, icon in CATEGORIES:
            db.add(
                DestinationCategory(
                    name=name,
                    slug=slug,
                    description=desc,
                    icon=icon,
                )
            )
        db.commit()

    cat_map = {
        c.slug: c.id for c in db.query(DestinationCategory).all()
    }

    if db.query(Destination).count() == 0:
        for item in DESTINATIONS_DATA:
            data = dict(item)
            cat_slug = data.pop("category_slug")
            data["category_id"] = cat_map.get(cat_slug, next(iter(cat_map.values())))
            if data["slug"] in LOCAL_IMAGE_MAP:
                local_img = LOCAL_IMAGE_MAP[data["slug"]]
                data["image_url"] = local_img
                data["gallery_urls"] = [local_img]
            dest = Destination(**data)
            db.add(dest)
            db.flush()

            # Add sample attractions & hotels for each destination
            for idx, act in enumerate(dest.popular_activities[:3]):
                db.add(
                    Attraction(
                        destination_id=dest.id,
                        name=act,
                        category="Highlight",
                        description=f"Popular experience in {dest.name}: {act}.",
                        entry_fee_inr=0 if "Temple" in act or "Beach" in act else 250 * (idx + 1),
                        latitude=dest.latitude + (0.01 * (idx + 1)),
                        longitude=dest.longitude + (0.01 * (idx + 1)),
                    )
                )

            db.add(
                Hotel(
                    destination_id=dest.id,
                    name=f"{dest.name} Heritage & Comfort Stay",
                    description=f"Well-rated stay option near central {dest.city} with easy transit access.",
                    price_band="₹2,500 – ₹6,500 / night (Est.)",
                    rating=4.5,
                    amenities=["Free Wi-Fi", "Breakfast", "24x7 Desk", "Travel Assistance"],
                    contact_info=f"reservations@{dest.slug.replace('-', '')}.example.in",
                    external_url=f"https://www.google.com/travel/hotels/{dest.city}",
                    image_url=dest.image_url,
                    latitude=dest.latitude + 0.005,
                    longitude=dest.longitude - 0.005,
                )
            )
        db.commit()
    else:
        for slug, local_img in LOCAL_IMAGE_MAP.items():
            dest = db.query(Destination).filter(Destination.slug == slug).first()
            if dest and dest.image_url != local_img:
                dest.image_url = local_img
                dest.gallery_urls = [local_img]
                for hotel in dest.hotels:
                    hotel.image_url = local_img
        db.commit()

    # Create default demo accounts if none exist
    if db.query(User).count() == 0:
        demo_users = [
            ("traveler@travelmate.ai", "Aarav Sharma", "Traveler@123", UserRole.TRAVELER),
            ("organizer@travelmate.ai", "Priya Nair", "Organizer@123", UserRole.TRIP_ORGANIZER),
            ("admin@travelmate.ai", "TravelMate Admin", "Admin@123", UserRole.ADMIN),
        ]
        for email, full_name, pwd, role in demo_users:
            u = User(
                email=email,
                full_name=full_name,
                hashed_password=hash_password(pwd),
                role=role,
                is_verified=True,
            )
            db.add(u)
            db.flush()
            db.add(
                UserProfile(
                    user_id=u.id,
                    preferred_currency="INR",
                    preferred_travel_style="Balanced",
                    travel_interests=["Mountains", "Religious Tourism", "Cultural Destinations"],
                )
            )
        db.commit()
