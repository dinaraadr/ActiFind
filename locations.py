"""
locations.py
Indonesian provinces, cities, default GPS coordinates, and distance helpers.
"""

import math

PROVINCE_CITIES = {
    "Aceh": ["Banda Aceh", "Sabang", "Lhokseumawe", "Langsa"],
    "Sumatera Utara": ["Medan", "Binjai", "Pematangsiantar", "Deli Serdang"],
    "Sumatera Barat": ["Padang", "Bukittinggi", "Payakumbuh", "Pariaman"],
    "Riau": ["Pekanbaru", "Dumai", "Siak"],
    "Kepulauan Riau": ["Batam", "Tanjungpinang"],
    "Jambi": ["Jambi", "Sungai Penuh"],
    "Sumatera Selatan": ["Palembang", "Prabumulih", "Lubuklinggau"],
    "Bangka Belitung": ["Pangkalpinang", "Tanjung Pandan"],
    "Bengkulu": ["Bengkulu", "Curup"],
    "Lampung": ["Bandar Lampung", "Metro", "Pringsewu"],
    "DKI Jakarta": [
        "Jakarta",
        "Jakarta Pusat",
        "Jakarta Selatan",
        "Jakarta Barat",
        "Jakarta Timur",
        "Jakarta Utara",
    ],
    "Jawa Barat": ["Bandung", "Bogor", "Bekasi", "Depok", "Cimahi", "Cirebon"],
    "Banten": ["Serang", "Tangerang", "Tangerang Selatan", "Cilegon"],
    "Jawa Tengah": ["Semarang", "Surakarta", "Magelang", "Pekalongan", "Purwokerto"],
    "DI Yogyakarta": ["Yogyakarta", "Sleman", "Bantul"],
    "Jawa Timur": ["Surabaya", "Malang", "Sidoarjo", "Gresik", "Batu", "Kediri"],
    "Bali": ["Denpasar", "Badung", "Gianyar", "Tabanan"],
    "Nusa Tenggara Barat": ["Mataram", "Bima", "Lombok Barat"],
    "Nusa Tenggara Timur": ["Kupang", "Labuan Bajo", "Ende"],
    "Kalimantan Barat": ["Pontianak", "Singkawang"],
    "Kalimantan Tengah": ["Palangka Raya", "Sampit"],
    "Kalimantan Selatan": ["Banjarmasin", "Banjarbaru"],
    "Kalimantan Timur": ["Samarinda", "Balikpapan", "Bontang", "Nusantara"],
    "Kalimantan Utara": ["Tarakan", "Tanjung Selor"],
    "Sulawesi Utara": ["Manado", "Bitung", "Tomohon"],
    "Gorontalo": ["Gorontalo", "Limboto"],
    "Sulawesi Tengah": ["Palu", "Luwuk"],
    "Sulawesi Barat": ["Mamuju", "Majene"],
    "Sulawesi Selatan": ["Makassar", "Makale", "Parepare", "Palopo"],
    "Sulawesi Tenggara": ["Kendari", "Baubau"],
    "Maluku": ["Ambon", "Tual"],
    "Maluku Utara": ["Ternate", "Tidore Kepulauan"],
    "Papua": ["Jayapura", "Biak", "Sentani"],
    "Papua Barat": ["Manokwari", "Fakfak"],
    "Papua Barat Daya": ["Sorong", "Raja Ampat"],
    "Papua Tengah": ["Nabire", "Timika"],
    "Papua Pegunungan": ["Wamena"],
    "Papua Selatan": ["Merauke"],
}

CITY_COORDINATES = {
    "Banda Aceh": (5.5483, 95.3238),
    "Medan": (3.5899, 98.6681),
    "Padang": (-0.9456, 100.3588),
    "Pekanbaru": (0.5071, 101.4478),
    "Batam": (1.0456, 104.0305),
    "Jambi": (-1.6101, 103.6131),
    "Palembang": (-2.9954, 104.7537),
    "Pangkalpinang": (-2.1316, 106.1169),
    "Bengkulu": (-3.7928, 102.2608),
    "Bandar Lampung": (-5.4287, 105.2663),
    "Jakarta": (-6.2000, 106.8167),
    "Jakarta Pusat": (-6.1862, 106.8341),
    "Jakarta Selatan": (-6.2615, 106.8106),
    "Jakarta Barat": (-6.1674, 106.7637),
    "Jakarta Timur": (-6.2250, 106.9004),
    "Jakarta Utara": (-6.1384, 106.8639),
    "Bandung": (-6.9201, 107.6008),
    "Bogor": (-6.5971, 106.8060),
    "Bekasi": (-6.2383, 106.9756),
    "Depok": (-6.4025, 106.7942),
    "Serang": (-6.1104, 106.1640),
    "Tangerang": (-6.1702, 106.6403),
    "Semarang": (-6.9777, 110.4253),
    "Surakarta": (-7.5755, 110.8243),
    "Yogyakarta": (-7.7898, 110.3785),
    "Sleman": (-7.7156, 110.3556),
    "Surabaya": (-7.2709, 112.7373),
    "Malang": (-7.9666, 112.6326),
    "Sidoarjo": (-7.4478, 112.7183),
    "Denpasar": (-8.6551, 115.2095),
    "Mataram": (-8.5833, 116.1391),
    "Kupang": (-10.1679, 123.5836),
    "Pontianak": (-0.0280, 109.3315),
    "Palangka Raya": (-2.2136, 113.9108),
    "Banjarmasin": (-3.3159, 114.5891),
    "Samarinda": (-0.4968, 117.1394),
    "Balikpapan": (-1.2379, 116.8529),
    "Tarakan": (3.3274, 117.5785),
    "Manado": (1.4829, 124.8383),
    "Gorontalo": (0.5435, 123.0568),
    "Palu": (-0.8946, 119.8636),
    "Mamuju": (-2.6748, 118.8885),
    "Makassar": (-5.1354, 119.4238),
    "Makale": (-3.0968, 119.8531),
    "Kendari": (-3.9985, 122.5129),
    "Ambon": (-3.6957, 128.1625),
    "Ternate": (0.7930, 127.3630),
    "Jayapura": (-2.6544, 140.7680),
    "Biak": (-1.1760, 136.0820),
    "Manokwari": (-0.8615, 134.0620),
    "Sorong": (-0.8762, 131.2558),
    "Nabire": (-3.3633, 135.5015),
    "Wamena": (-4.0987, 138.9462),
    "Merauke": (-8.4932, 140.4018),
}

CATEGORIES = [
    "Technology",
    "Culture",
    "Culinary",
    "Environment",
    "Arts",
    "Music",
    "Sports",
    "Crafts",
    "Education",
]

SKILL_LEVELS = ["Beginner", "Intermediate", "Advanced"]


def get_provinces():
    """Return a sorted list of all provinces."""
    return sorted(list(PROVINCE_CITIES.keys()))


def get_cities(province):
    """Return cities for a given province, or all cities if 'All' or empty."""
    if not province or province == "All":
        return get_all_cities()
    return list(PROVINCE_CITIES.get(province, []))


def get_all_cities():
    """Return a sorted list of all unique cities."""
    cities = []
    for city_list in PROVINCE_CITIES.values():
        for city in city_list:
            if city not in cities:
                cities.append(city)
    cities.sort()
    return cities


def get_province_by_city(city):
    """Find which province a given city belongs to."""
    target = city.strip().lower()
    for province, cities in PROVINCE_CITIES.items():
        for item in cities:
            if item.lower() == target:
                return province
    return "Other"


def get_city_coordinates(city):
    """Return (latitude, longitude) tuple for a city, defaulting to Jakarta."""
    return CITY_COORDINATES.get(city, (-6.2000, 106.8167))


def calculate_distance_km(lat1, lon1, lat2, lon2):
    """Calculate distance in kilometers between two GPS points using Haversine formula."""
    earth_radius_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(earth_radius_km * c, 1)