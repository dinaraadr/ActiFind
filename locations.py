# locations.py - list of Indonesian cities with coordinates (latitude, longitude)

DEFAULT_CITY = "Surabaya"

CITIES = {
    "Ambon": (-3.6957, 128.1625),
    "Balikpapan": (-1.2654, 116.8312),
    "Banda Aceh": (5.5483, 95.3238),
    "Bandar Lampung": (-5.4287, 105.2663),
    "Bandung": (-6.9201, 107.6008),
    "Banjarmasin": (-3.3159, 114.5891),
    "Banyuwangi": (-8.2192, 114.3691),
    "Batam": (1.0456, 104.0305),
    "Bekasi": (-6.2383, 106.9756),
    "Bengkulu": (-3.8004, 102.2655),
    "Biak": (-1.1760, 136.0820),
    "Blitar": (-8.0983, 112.1681),
    "Bogor": (-6.5971, 106.8060),
    "Cirebon": (-6.7320, 108.5523),
    "Denpasar": (-8.6551, 115.2095),
    "Depok": (-6.4025, 106.7942),
    "Gorontalo": (0.5435, 123.0568),
    "Gresik": (-7.1539, 112.6561),
    "Jakarta": (-6.2000, 106.8167),
    "Jambi": (-1.6101, 103.6131),
    "Jayapura": (-2.6544, 140.7680),
    "Jember": (-8.1845, 113.6681),
    "Kediri": (-7.8480, 112.0178),
    "Kendari": (-3.9985, 122.5129),
    "Kupang": (-10.1679, 123.5836),
    "Madiun": (-7.6298, 111.5239),
    "Magelang": (-7.4797, 110.2177),
    "Makale": (-3.0968, 119.8531),
    "Makassar": (-5.1354, 119.4238),
    "Malang": (-7.9666, 112.6326),
    "Manado": (1.4829, 124.8383),
    "Manokwari": (-0.8615, 134.0620),
    "Mataram": (-8.5833, 116.1391),
    "Medan": (3.5899, 98.6681),
    "Merauke": (-8.4932, 140.4018),
    "Mojokerto": (-7.4705, 112.4338),
    "Padang": (-0.9456, 100.3588),
    "Palangka Raya": (-2.2161, 113.9135),
    "Palembang": (-2.9954, 104.7537),
    "Palu": (-0.8946, 119.8636),
    "Pangkal Pinang": (-2.1316, 106.1169),
    "Pasuruan": (-7.6453, 112.9075),
    "Pekalongan": (-6.8886, 109.6753),
    "Pekanbaru": (0.5071, 101.4478),
    "Pontianak": (-0.0280, 109.3315),
    "Probolinggo": (-7.7543, 113.2159),
    "Samarinda": (-0.4968, 117.1394),
    "Semarang": (-6.9777, 110.4253),
    "Serang": (-6.1104, 106.1640),
    "Sidoarjo": (-7.4478, 112.7183),
    "Sorong": (-0.8762, 131.2558),
    "Surabaya": (-7.2709, 112.7373),
    "Surakarta": (-7.5755, 110.8243),
    "Tangerang": (-6.1783, 106.6319),
    "Tasikmalaya": (-7.3274, 108.2207),
    "Tegal": (-6.8694, 109.1402),
    "Ternate": (0.7930, 127.3630),
    "Yogyakarta": (-7.7898, 110.3785),
}


# All city names sorted alphabetically (for dropdown menus)
def city_list():
    return sorted(CITIES.keys())


# Coordinates of one city as (lat, lon), or None if not found
def coordinates(city_name):
    return CITIES.get(city_name)