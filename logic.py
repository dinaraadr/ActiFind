# logic.py - discovery, search, filters, Haversine distance, and recommendations
import math
from datetime import date

import auth
import locations
import membership
import storage

DISTANCE_LIMITS = [1, 2, 5, 10, 25]   # distance radius options on Nearby page (km)
EARTH_RADIUS_KM = 6371
DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# Haversine distance between two points on Earth in km
def calculate_distance(lat1, lon1, lat2, lon2):
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
         * math.sin(d_lon / 2) ** 2)
    angle = 2 * math.asin(math.sqrt(a))
    return EARTH_RADIUS_KM * angle


# Format distance cleanly, e.g. 2.1 -> "2.1 km"
def format_distance(km):
    return f"{km:.1f} km"


# All communities approved by admin
def approved_communities():
    result = []
    for community in storage.read_communities():
        if community.status == "approved":
            result.append(community)
    return result


# Sorted unique categories present in approved communities
def category_list():
    result = []
    for community in approved_communities():
        if community.category not in result:
            result.append(community.category)
    result.sort()
    return result


# Member count helper (delegated to membership.py)
def member_count(community_id):
    return membership.member_count(community_id)


# Sort keys for Explore page
def _key_popular(community):
    return (-member_count(community.id), community.name.lower())


def _key_alpha(community):
    return community.name.lower()


def _key_open_spots(community):
    spots = community.max_members - member_count(community.id)
    if spots < 0:
        spots = 0
    return (-spots, community.name.lower())


# Filter communities by category, level, and sort order
def filter_communities(items, category=None, level=None, sort_by="popular"):
    result = []
    for community in items:
        ok = True
        if category is not None and category != "All" and community.category != category:
            ok = False
        if level is not None and level != "All Levels" and community.level != level:
            ok = False
        if ok:
            result.append(community)

    if sort_by == "az":
        result.sort(key=_key_alpha)
    elif sort_by == "spots":
        result.sort(key=_key_open_spots)
    else:
        result.sort(key=_key_popular)
    return result


# Count how many search keywords appear in community fields
def match_score(community, keywords):
    text = (community.name + " " + community.category + " "
            + community.activity + " " + community.city + " "
            + community.description).lower()
    score = 0
    for word in keywords:
        if word in text:
            score += 1
    return score


def _key_search(pair):
    score, community = pair
    return (-score, community.name.lower())


# Multi-word search ranked by match score then alphabetically
def search(query):
    keywords = query.lower().split()
    if len(keywords) == 0:
        return []
    pairs = []
    for community in approved_communities():
        score = match_score(community, keywords)
        if score > 0:
            pairs.append((score, community))
    pairs.sort(key=_key_search)
    result = []
    for (score, community) in pairs:
        result.append(community)
    return result


def _key_distance(pair):
    return pair[0]


# Approved communities within max_km of a city, sorted closest first.
# Returns list of (distance_km, community).
def nearby(city_name, max_km):
    point = locations.coordinates(city_name)
    if point is None:
        return []
    pairs = []
    for community in approved_communities():
        dist = calculate_distance(point[0], point[1], community.lat, community.lon)
        if dist <= max_km:
            pairs.append((dist, community))
    pairs.sort(key=_key_distance)
    return pairs


# Distance from one city to a community, or None if city is unknown
def distance_to(city_name, community):
    point = locations.coordinates(city_name)
    if point is None:
        return None
    return calculate_distance(point[0], point[1], community.lat, community.lon)


# Short weekday name from YYYY-MM-DD, e.g. "2026-12-20" -> "Sun"
def short_day(date_text):
    try:
        d = date.fromisoformat(date_text)
    except ValueError:
        return "-"
    return DAY_NAMES[d.weekday()]


# Day number from YYYY-MM-DD, e.g. "2026-12-07" -> 7
def day_number(date_text):
    parts = date_text.split("-")
    if len(parts) != 3 or not parts[2].isdigit():
        return 0
    return int(parts[2])


# Upcoming schedules (today or later) for one community
def upcoming_schedules(community_id):
    today = date.today().isoformat()
    result = []
    for sched in storage.read_schedules(community_id):
        if sched["date"] >= today:
            result.append(sched)
    return result


# Top communities with the most verified members
def popular(limit=5):
    items = approved_communities()
    items.sort(key=_key_popular)
    return items[:limit]


# Active city from user profile (fallback to Surabaya)
def user_city(account_id):
    profile = storage.get_profile(account_id)
    city = profile.get("city", locations.DEFAULT_CITY)
    if locations.coordinates(city) is None:
        return locations.DEFAULT_CITY
    return city


def _key_recommend(pair):
    score, community = pair
    return (-score, community.name.lower())


# Recommend communities based on profile interests, saved wishlist categories, and city distance
def recommended_for(account_id, limit=4):
    profile = storage.get_profile(account_id)
    interests = auth.parse_interests(profile.get("interests", "-"))
    city = user_city(account_id)

    wishlist_ids = storage.read_wishlist(account_id)
    wishlist_cats = []
    for cid in wishlist_ids:
        c = storage.find_community_by_id(cid)
        if c is not None and c.category not in wishlist_cats:
            wishlist_cats.append(c.category)

    pairs = []
    for community in approved_communities():
        if community.owner_id == account_id:
            continue
        score = 0.0
        if community.category in interests:
            score += 4.0
        if community.category in wishlist_cats:
            score += 2.0
        dist = distance_to(city, community)
        if dist is not None:
            if dist <= 10:
                score += 3.0
            elif dist <= 30:
                score += 1.5
            elif dist <= 100:
                score += 0.5
        if membership.user_status(account_id, community.id) == "none":
            score += 1.0
        members = member_count(community.id)
        score += min(members, 10) * 0.1
        pairs.append((score, community))

    pairs.sort(key=_key_recommend)
    result = []
    for (score, community) in pairs[:limit]:
        result.append(community)
    return result