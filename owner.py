# owner.py - community owner tools: CRUD, schedules, announcements, photos, and stats
import auth
import locations
import logic
import membership
import storage
from models import Community

CATEGORIES = [
    "Sports", "Technology", "Arts", "Music", "Culture",
    "Culinary", "Environment", "Education", "Crafts",
]
LEVELS = ["Beginner", "Intermediate"]
AGE_OPTIONS = ["13", "15", "17", "18", "21"]
CAPACITY_OPTIONS = ["10", "20", "30", "50", "100"]

MAX_COMMUNITIES = 3
MIN_OWNER_AGE = 18
MIN_NAME = 5
MAX_NAME = 40
MIN_DESCRIPTION = 30
MIN_TITLE = 3
MIN_ANNOUNCEMENT = 5


# Communities owned by one account
def owned_communities(account_id):
    result = []
    for community in storage.read_communities():
        if community.owner_id == account_id:
            result.append(community)
    return result


# Communities joined or requested by one account.
# Returns list of (community, status) with status: "member", "pending", or "rejected".
def joined_communities(account_id):
    result = []
    for community in storage.read_communities():
        if community.owner_id != account_id and community.status == "approved":
            status = membership.user_status(account_id, community.id)
            if status != "none":
                result.append((community, status))
    return result


# Resolve (lat, lon) from city dropdown or manual coordinates; return None if invalid
def resolve_coordinates(city, custom_lat="", custom_lon=""):
    city = city.strip()
    if city == "":
        return None
    point = locations.coordinates(city)
    if point is not None and custom_lat.strip() == "" and custom_lon.strip() == "":
        return point
    if custom_lat.strip() != "" or custom_lon.strip() != "":
        try:
            lat = float(custom_lat.strip())
            lon = float(custom_lon.strip())
        except ValueError:
            return None
        if lat < -90 or lat > 90 or lon < -180 or lon > 180:
            return None
        return (lat, lon)
    return point


# Validate community form inputs from top to bottom. Return "" if valid.
def validate_community(name, activity, description, city, capacity_text="30",
                       routine_schedule="-", custom_lat="", custom_lon="", exclude_id=""):
    name = name.strip()
    activity = activity.strip()
    description = description.strip()
    city = city.strip()
    routine_schedule = routine_schedule.strip()

    if name == "":
        return "Community name cannot be empty"
    if len(name) < MIN_NAME:
        return f"Community name must be at least {MIN_NAME} characters (currently {len(name)})"
    if len(name) > MAX_NAME:
        return f"Community name must be at most {MAX_NAME} characters (currently {len(name)})"
    if "|" in name:
        return "Community name cannot contain the | character"
    for other in storage.read_communities():
        if other.id != exclude_id and other.name.strip().lower() == name.lower():
            return "Community name is already taken"

    if activity == "":
        return "Activity type cannot be empty"
    if "|" in activity:
        return "Activity type cannot contain the | character"

    if description == "":
        return "Description cannot be empty"
    if len(description) < MIN_DESCRIPTION:
        return f"Description must be at least {MIN_DESCRIPTION} characters (currently {len(description)})"
    if "|" in description:
        return "Description cannot contain the | character"

    if "|" in city:
        return "City name cannot contain the | character"
    if resolve_coordinates(city, custom_lat, custom_lon) is None:
        return "Please choose a city or enter valid latitude & longitude"

    try:
        cap = int(str(capacity_text).strip())
    except ValueError:
        return "Member capacity must be a number"
    if cap < 2 or cap > 500:
        return "Member capacity must be between 2 and 500"

    if "|" in routine_schedule:
        return "Routine schedule cannot contain the | character"
    return ""


# Check whether an account is allowed to create a new community
def can_create_community(owner):
    age = auth.account_age(owner)
    if age is None or age < MIN_OWNER_AGE:
        return f"Owner must be at least {MIN_OWNER_AGE} years old to create a community"
    active_count = 0
    for community in owned_communities(owner.id):
        if community.status != "rejected":
            active_count += 1
    if active_count >= MAX_COMMUNITIES:
        return f"One account can own at most {MAX_COMMUNITIES} communities"
    return ""


# Validate YYYY-MM-DD schedule date
def validate_schedule_date(text):
    parts = text.strip().split("-")
    if len(parts) != 3 or len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return "Date format must be YYYY-MM-DD, e.g. 2026-12-20"
    if not (parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit()):
        return "Date must contain numbers only, e.g. 2026-12-20"
    return auth.validate_date(parts[0], parts[1], parts[2])


# Validate HH.MM schedule time
def validate_schedule_time(text):
    cleaned = text.strip().replace(":", ".")
    parts = cleaned.split(".")
    if len(parts) != 2 or len(parts[0]) != 2 or len(parts[1]) != 2:
        return "Time format must be HH.MM, e.g. 07.30"
    if not (parts[0].isdigit() and parts[1].isdigit()):
        return "Time must contain numbers only, e.g. 07.30"
    if int(parts[0]) > 23 or int(parts[1]) > 59:
        return "Invalid time. Hours 00-23 and minutes 00-59"
    return ""


# Validate all fields for a schedule event
def validate_schedule_fields(date_text, time_text, title, place):
    error = validate_schedule_date(date_text)
    if error != "":
        return error
    error = validate_schedule_time(time_text)
    if error != "":
        return error
    title = title.strip()
    place = place.strip()
    if len(title) < MIN_TITLE:
        return f"Event title must be at least {MIN_TITLE} characters (currently {len(title)})"
    if "|" in title:
        return "Event title cannot contain the | character"
    if place == "":
        return "Event location cannot be empty"
    if "|" in place:
        return "Event location cannot contain the | character"
    return ""


# Create a new community (optional initial_event = (date, time, title, place)).
# Return (success, message).
def create_community(owner, name, category, activity, description, city, level,
                     min_age_text, capacity_text="30", routine_schedule="-",
                     banner_key="", custom_lat="", custom_lon="",
                     initial_event=None, is_admin=False):
    if not is_admin:
        error = can_create_community(owner)
        if error != "":
            return False, error

    error = validate_community(
        name, activity, description, city, capacity_text,
        routine_schedule, custom_lat, custom_lon,
    )
    if error != "":
        return False, error

    has_event = False
    if initial_event is not None:
        e_date, e_time, e_title, e_place = initial_event
        if any(s.strip() != "" for s in (e_date, e_time, e_title, e_place)):
            ev_err = validate_schedule_fields(e_date, e_time, e_title, e_place)
            if ev_err != "":
                return False, "First event error: " + ev_err
            has_event = True

    point = resolve_coordinates(city, custom_lat, custom_lon)
    status = "approved" if is_admin else "pending"
    new_id = storage.next_id("communities.txt", "K")
    routine = routine_schedule.strip() if routine_schedule.strip() != "" else "-"
    banner = banner_key.strip() if banner_key.strip() != "" else new_id

    item = Community(
        new_id, name.strip(), category, activity.strip(), description.strip(),
        city.strip(), point[0], point[1], level, int(min_age_text),
        owner.id, status, int(capacity_text), routine, banner,
    )
    if storage.append_line("communities.txt", item.to_line()):
        if has_event:
            e_date, e_time, e_title, e_place = initial_event
            storage.add_schedule(
                new_id, e_date.strip(), e_time.strip().replace(":", "."),
                e_title.strip(), e_place.strip(),
            )
        if is_admin:
            return True, "Community added and automatically approved."
        return True, "Community submitted! An admin will review it shortly."
    return False, "Could not save community. Please try again"


# Update an existing community. Status only changes if status != "" (admin).
def update_community(community_id, name, category, activity, description, city,
                     level, min_age_text, capacity_text="30", routine_schedule="-",
                     banner_key="", status="", custom_lat="", custom_lon=""):
    error = validate_community(
        name, activity, description, city, capacity_text,
        routine_schedule, custom_lat, custom_lon, exclude_id=community_id,
    )
    if error != "":
        return False, error

    all_items = storage.read_communities()
    for community in all_items:
        if community.id == community_id:
            point = resolve_coordinates(city, custom_lat, custom_lon)
            community.name = name.strip()
            community.category = category
            community.activity = activity.strip()
            community.description = description.strip()
            community.city = city.strip()
            community.lat = point[0]
            community.lon = point[1]
            community.level = level
            community.min_age = int(min_age_text)
            community.max_members = int(capacity_text)
            community.routine_schedule = routine_schedule.strip() if routine_schedule.strip() != "" else "-"
            if banner_key.strip() != "":
                community.banner_key = banner_key.strip()
            if status != "":
                community.status = status
            storage.save_communities(all_items)
            return True, "Changes saved successfully!"
    return False, "Community not found"


# Delete a community and all its related records
def delete_community(community_id):
    remaining = []
    for community in storage.read_communities():
        if community.id != community_id:
            remaining.append(community)
    storage.save_communities(remaining)

    linked_files = [
        "members.txt", "requests.txt", "schedules.txt", "announcements.txt",
        "wishlist.txt", "photos.txt", "messages.txt", "reminders.txt",
    ]
    for filename in linked_files:
        kept = []
        for record in storage.read_table(filename):
            if record["community_id"] != community_id:
                kept.append(record)
        storage.save_table(filename, kept)


# Pending join requests for one community: list of (request_dict, applicant_account)
def pending_requests(community_id):
    result = []
    for req in storage.read_requests():
        if req["community_id"] == community_id and req["status"] == "pending":
            applicant = storage.find_account_by_id(req["account_id"])
            if applicant is not None:
                result.append((req, applicant))
    return result


# Member codes for one community: list of (code, user_full_name_or_empty)
def code_list(community_id):
    result = []
    for item in storage.read_members(community_id):
        used_by_name = ""
        if item["used_by"] != "-":
            user = storage.find_account_by_id(item["used_by"])
            if user is not None:
                used_by_name = user.full_name
        result.append((item["code"], used_by_name))
    return result


# Validate and add one schedule event
def add_schedule(community_id, date_text, time_text, title, place):
    error = validate_schedule_fields(date_text, time_text, title, place)
    if error != "":
        return False, error
    clean_time = time_text.strip().replace(":", ".")
    if storage.add_schedule(community_id, date_text.strip(), clean_time,
                            title.strip(), place.strip()):
        return True, "Event added to schedule!"
    return False, "Could not save schedule. Please try again"


# Post an announcement and notify all verified members
def add_announcement(community, content):
    content = content.strip()
    if content == "":
        return False, "Announcement cannot be empty"
    if "|" in content:
        return False, "Announcement cannot contain the | character"
    if len(content) < MIN_ANNOUNCEMENT:
        return False, f"Announcement must be at least {MIN_ANNOUNCEMENT} characters (currently {len(content)})"
    if not storage.add_announcement(community.id, content):
        return False, "Could not save announcement. Please try again"
    for item in storage.read_members(community.id):
        if item["used_by"] != "-":
            storage.add_notification(
                item["used_by"], "announcement",
                community.name + ": " + content, community.id,
            )
    return True, "Announcement posted to all members!"


# Add a photo entry to community gallery
def add_photo(community_id, title, caption, image_path="-"):
    title = title.strip()
    caption = caption.strip()
    image_path = image_path.strip()
    if len(title) < MIN_TITLE:
        return False, f"Photo title must be at least {MIN_TITLE} characters"
    if "|" in title or "|" in caption or "|" in image_path:
        return False, "Photo fields cannot contain the | character"
    if storage.add_photo(community_id, title, caption, image_path):
        return True, "Photo added to gallery!"
    return False, "Could not save photo"


# Statistics summary for Owner Dashboard Stats tab
def community_stats(community):
    codes = storage.read_members(community.id)
    used = 0
    for item in codes:
        if item["used_by"] != "-":
            used += 1
    total_codes = len(codes)
    max_m = community.max_members if community.max_members > 0 else 1
    fill_ratio = used / max_m
    if fill_ratio > 1.0:
        fill_ratio = 1.0
    code_ratio = used / total_codes if total_codes > 0 else 0.0

    return {
        "members": used,
        "max_members": community.max_members,
        "fill_ratio": fill_ratio,
        "codes_total": total_codes,
        "codes_used": used,
        "codes_unused": total_codes - used,
        "code_ratio": code_ratio,
        "pending_requests": len(pending_requests(community.id)),
        "upcoming_schedules": len(logic.upcoming_schedules(community.id)),
        "announcements": len(storage.read_announcements(community.id)),
        "photos": len(storage.read_photos(community.id)),
        "messages": len(storage.read_messages(community.id)),
    }