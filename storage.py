# storage.py - reading and writing .txt files for ActiFind
import os
from datetime import datetime

from models import clean_text, community_from_line, account_from_line

DATA_DIR = "data"
INITIAL_DIR = "initial_data"
BANNER_DIR = os.path.join("assets", "banners")

DATA_FILES = [
    "communities.txt",
    "accounts.txt",
    "wishlist.txt",
    "notifications.txt",
    "members.txt",
    "requests.txt",
    "schedules.txt",
    "announcements.txt",
    "profiles.txt",
    "photos.txt",
    "messages.txt",
    "reminders.txt",
]


# Join data folder with a filename
def file_path(filename):
    return os.path.join(DATA_DIR, filename)


# Find custom banner image in assets/banners/ or direct path, return None if missing
def find_banner_path(community_id, banner_key=""):
    candidates = []
    if banner_key != "" and banner_key != "-":
        if os.path.isfile(banner_key):
            return banner_key
        candidates.append(banner_key)
    if community_id not in candidates:
        candidates.append(community_id)

    extensions = [".png", ".jpg", ".jpeg", ".webp"]
    for name in candidates:
        direct = os.path.join(BANNER_DIR, name)
        if os.path.isfile(direct):
            return direct
        for ext in extensions:
            full = os.path.join(BANNER_DIR, name + ext)
            if os.path.isfile(full):
                return full
    return None


# Ensure data/ folder, banner folder, and all 12 .txt files exist.
# Missing files are copied from initial_data/ or created empty.
def prepare_data():
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(BANNER_DIR, exist_ok=True)
    except OSError:
        print("Warning: could not create data folders")
        return

    for name in DATA_FILES:
        if not os.path.exists(file_path(name)):
            content = ""
            source = os.path.join(INITIAL_DIR, name)
            if os.path.exists(source):
                try:
                    with open(source, "r", encoding="utf-8") as f:
                        content = f.read()
                except (OSError, UnicodeDecodeError):
                    content = ""
            try:
                with open(file_path(name), "w", encoding="utf-8") as f:
                    f.write(content)
            except OSError:
                print("Warning: could not create", name)


# Read non-empty stripped lines from a .txt file
def read_lines(filename):
    result = []
    try:
        with open(file_path(filename), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line != "":
                    result.append(line)
    except (OSError, UnicodeDecodeError):
        print("Warning: could not read", filename)
    return result


# Overwrite a .txt file with a list of lines; return True if successful
def write_lines(filename, lines):
    try:
        with open(file_path(filename), "w", encoding="utf-8") as f:
            for line in lines:
                f.write(line + "\n")
        return True
    except OSError:
        print("Warning: could not write", filename)
        return False


# Append one line to the end of a .txt file; return True if successful
def append_line(filename, line):
    try:
        with open(file_path(filename), "a", encoding="utf-8") as f:
            f.write(line + "\n")
        return True
    except OSError:
        print("Warning: could not append to", filename)
        return False


# Generate the next ID, e.g., K025 after K024
def next_id(filename, prefix):
    highest = -1
    for line in read_lines(filename):
        old_id = line.split("|")[0]
        if old_id.startswith(prefix):
            number = old_id[len(prefix):]
            if number.isdigit() and int(number) > highest:
                highest = int(number)
    return f"{prefix}{highest + 1:03d}"


# Current timestamp string, e.g., 2026-12-15 08:30
def current_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------- Communities ----------

def read_communities():
    result = []
    for line in read_lines("communities.txt"):
        community = community_from_line(line)
        if community is not None:
            result.append(community)
        else:
            print("Warning: skipped one broken line in communities.txt")
    return result


def save_communities(items):
    lines = []
    for community in items:
        lines.append(community.to_line())
    return write_lines("communities.txt", lines)


def find_community_by_id(community_id):
    for community in read_communities():
        if community.id == community_id:
            return community
    return None


# ---------- Accounts ----------

def read_accounts():
    result = []
    for line in read_lines("accounts.txt"):
        account = account_from_line(line)
        if account is not None:
            result.append(account)
        else:
            print("Warning: skipped one broken line in accounts.txt")
    return result


def save_accounts(items):
    lines = []
    for account in items:
        lines.append(account.to_line())
    return write_lines("accounts.txt", lines)


def find_account_by_id(account_id):
    for account in read_accounts():
        if account.id == account_id:
            return account
    return None


def find_account_by_username(username):
    for account in read_accounts():
        if account.username.lower() == username.lower():
            return account
    return None


# ---------- Tabular files ----------

COLUMNS = {
    "wishlist.txt": ["account_id", "community_id"],
    "notifications.txt": ["id", "account_id", "kind", "message",
                          "community_id", "created_at", "is_read"],
    "members.txt": ["code", "community_id", "used_by"],
    "requests.txt": ["id", "account_id", "community_id", "kind",
                     "reason", "status", "created_at"],
    "schedules.txt": ["id", "community_id", "date", "time", "title", "place"],
    "announcements.txt": ["id", "community_id", "created_at", "content"],
    "profiles.txt": ["account_id", "bio", "city", "instagram",
                     "social_other", "interests"],
    "photos.txt": ["id", "community_id", "title", "caption",
                   "image_path", "created_at"],
    "messages.txt": ["id", "community_id", "account_id", "sender_name",
                     "content", "created_at"],
    "reminders.txt": ["account_id", "schedule_id", "community_id", "created_at"],
}


def read_table(filename):
    cols = COLUMNS[filename]
    result = []
    for line in read_lines(filename):
        parts = line.split("|")
        if len(parts) == len(cols):
            record = {}
            for i in range(len(cols)):
                record[cols[i]] = parts[i]
            result.append(record)
        else:
            print("Warning: skipped one broken line in", filename)
    return result


def line_from_record(filename, record):
    parts = []
    for col in COLUMNS[filename]:
        value = clean_text(record.get(col, "-"))
        if value == "":
            value = "-"
        parts.append(value)
    return "|".join(parts)


def save_table(filename, records):
    lines = []
    for record in records:
        lines.append(line_from_record(filename, record))
    return write_lines(filename, lines)


def append_record(filename, record):
    return append_line(filename, line_from_record(filename, record))


# ---------- Wishlist ----------

def read_wishlist(account_id):
    result = []
    for item in read_table("wishlist.txt"):
        if item["account_id"] == account_id:
            result.append(item["community_id"])
    return result


def add_wishlist(account_id, community_id):
    if community_id in read_wishlist(account_id):
        return False
    return append_record("wishlist.txt", {
        "account_id": account_id,
        "community_id": community_id,
    })


def remove_wishlist(account_id, community_id):
    remaining = []
    for item in read_table("wishlist.txt"):
        if item["account_id"] != account_id or item["community_id"] != community_id:
            remaining.append(item)
    return save_table("wishlist.txt", remaining)


# ---------- Notifications ----------

# kind: request, result, announcement, status, or reminder. is_read: "0" or "1".
def add_notification(account_id, kind, message, community_id="-"):
    return append_record("notifications.txt", {
        "id": next_id("notifications.txt", "N"),
        "account_id": account_id,
        "kind": kind,
        "message": message,
        "community_id": community_id,
        "created_at": current_timestamp(),
        "is_read": "0",
    })


def read_notifications(account_id):
    result = []
    for item in read_table("notifications.txt"):
        if item["account_id"] == account_id:
            result.append(item)
    result.reverse()
    return result


def unread_count(account_id):
    total = 0
    for item in read_notifications(account_id):
        if item["is_read"] == "0":
            total += 1
    return total


def mark_all_read(account_id):
    all_items = read_table("notifications.txt")
    for item in all_items:
        if item["account_id"] == account_id:
            item["is_read"] = "1"
    return save_table("notifications.txt", all_items)


# ---------- Member codes ----------

def read_members(community_id):
    result = []
    for item in read_table("members.txt"):
        if item["community_id"] == community_id:
            result.append(item)
    return result


def find_code(code):
    for item in read_table("members.txt"):
        if item["code"] == code:
            return item
    return None


def add_code(code, community_id):
    return append_record("members.txt", {
        "code": code,
        "community_id": community_id,
        "used_by": "-",
    })


def use_code(code, account_id):
    all_items = read_table("members.txt")
    found = False
    for item in all_items:
        if item["code"] == code and item["used_by"] == "-":
            item["used_by"] = account_id
            found = True
    if found:
        return save_table("members.txt", all_items)
    return False


# ---------- Join requests ----------

def read_requests():
    return read_table("requests.txt")


# kind: code or new. status: pending, approved, or rejected.
def add_request(account_id, community_id, kind, reason, status):
    new_id = next_id("requests.txt", "P")
    saved = append_record("requests.txt", {
        "id": new_id,
        "account_id": account_id,
        "community_id": community_id,
        "kind": kind,
        "reason": reason,
        "status": status,
        "created_at": current_timestamp(),
    })
    if saved:
        return new_id
    return None


def update_request_status(request_id, new_status):
    all_items = read_table("requests.txt")
    for item in all_items:
        if item["id"] == request_id:
            item["status"] = new_status
    return save_table("requests.txt", all_items)


# ---------- Schedules ----------

def _schedule_sort_key(item):
    return item["date"] + " " + item["time"]


def read_schedules(community_id):
    result = []
    for item in read_table("schedules.txt"):
        if item["community_id"] == community_id:
            result.append(item)
    return sorted(result, key=_schedule_sort_key)


def find_schedule_by_id(schedule_id):
    for item in read_table("schedules.txt"):
        if item["id"] == schedule_id:
            return item
    return None


def add_schedule(community_id, date_text, time_text, title, place):
    return append_record("schedules.txt", {
        "id": next_id("schedules.txt", "J"),
        "community_id": community_id,
        "date": date_text,
        "time": time_text,
        "title": title,
        "place": place,
    })


def delete_schedule(schedule_id):
    remaining = []
    for item in read_table("schedules.txt"):
        if item["id"] != schedule_id:
            remaining.append(item)
    save_table("schedules.txt", remaining)
    # Also remove reminders linked to this deleted schedule
    rem_left = []
    for rem in read_table("reminders.txt"):
        if rem["schedule_id"] != schedule_id:
            rem_left.append(rem)
    return save_table("reminders.txt", rem_left)


# ---------- Announcements ----------

def read_announcements(community_id):
    result = []
    for item in read_table("announcements.txt"):
        if item["community_id"] == community_id:
            result.append(item)
    result.reverse()
    return result


def add_announcement(community_id, content):
    return append_record("announcements.txt", {
        "id": next_id("announcements.txt", "A"),
        "community_id": community_id,
        "created_at": current_timestamp(),
        "content": content,
    })


# ---------- Profiles ----------

def get_profile(account_id):
    for item in read_table("profiles.txt"):
        if item["account_id"] == account_id:
            return item
    return {
        "account_id": account_id,
        "bio": "-",
        "city": "Surabaya",
        "instagram": "-",
        "social_other": "-",
        "interests": "-",
    }


def save_profile(account_id, bio, city, instagram, social_other, interests):
    all_items = read_table("profiles.txt")
    updated = False
    record = {
        "account_id": account_id,
        "bio": bio if bio.strip() != "" else "-",
        "city": city if city.strip() != "" else "Surabaya",
        "instagram": instagram if instagram.strip() != "" else "-",
        "social_other": social_other if social_other.strip() != "" else "-",
        "interests": interests if interests.strip() != "" else "-",
    }
    for i in range(len(all_items)):
        if all_items[i]["account_id"] == account_id:
            all_items[i] = record
            updated = True
    if not updated:
        all_items.append(record)
    return save_table("profiles.txt", all_items)


# ---------- Photos (community gallery) ----------

def read_photos(community_id):
    result = []
    for item in read_table("photos.txt"):
        if item["community_id"] == community_id:
            result.append(item)
    result.reverse()
    return result


def add_photo(community_id, title, caption, image_path="-"):
    return append_record("photos.txt", {
        "id": next_id("photos.txt", "F"),
        "community_id": community_id,
        "title": title,
        "caption": caption if caption.strip() != "" else "-",
        "image_path": image_path if image_path.strip() != "" else "-",
        "created_at": current_timestamp(),
    })


def delete_photo(photo_id):
    remaining = []
    for item in read_table("photos.txt"):
        if item["id"] != photo_id:
            remaining.append(item)
    return save_table("photos.txt", remaining)


# ---------- Messages (member chat) ----------

def read_messages(community_id):
    result = []
    for item in read_table("messages.txt"):
        if item["community_id"] == community_id:
            result.append(item)
    return result


def add_message(community_id, account_id, sender_name, content):
    return append_record("messages.txt", {
        "id": next_id("messages.txt", "M"),
        "community_id": community_id,
        "account_id": account_id,
        "sender_name": sender_name,
        "content": content,
        "created_at": current_timestamp(),
    })


# ---------- Schedule reminders ----------

def read_reminders(account_id):
    result = []
    for item in read_table("reminders.txt"):
        if item["account_id"] == account_id:
            result.append(item)
    return result


def has_reminder(account_id, schedule_id):
    for item in read_reminders(account_id):
        if item["schedule_id"] == schedule_id:
            return True
    return False


def add_reminder(account_id, schedule_id, community_id):
    if has_reminder(account_id, schedule_id):
        return False
    return append_record("reminders.txt", {
        "account_id": account_id,
        "schedule_id": schedule_id,
        "community_id": community_id,
        "created_at": current_timestamp(),
    })


def remove_reminder(account_id, schedule_id):
    remaining = []
    for item in read_table("reminders.txt"):
        if item["account_id"] != account_id or item["schedule_id"] != schedule_id:
            remaining.append(item)
    return save_table("reminders.txt", remaining)