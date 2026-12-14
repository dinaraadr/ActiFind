# models.py - data classes for ActiFind


# Remove "|" and line breaks so .txt files never break
def clean_text(text):
    return str(text).replace("|", " ").replace("\r", " ").replace("\n", " ").strip()


# Data model for one community
class Community:
    def __init__(self, id, name, category, activity, description,
                 city, lat, lon, level, min_age, owner_id, status,
                 max_members=30, routine_schedule="-", banner_key=""):
        self.id = id
        self.name = name
        self.category = category
        self.activity = activity
        self.description = description
        self.city = city
        self.lat = lat
        self.lon = lon
        self.level = level
        self.min_age = min_age
        self.owner_id = owner_id
        self.status = status
        self.max_members = max_members
        self.routine_schedule = routine_schedule if routine_schedule != "" else "-"
        self.banner_key = banner_key if banner_key != "" else id

    # Convert object into one pipe-separated line for communities.txt
    def to_line(self):
        parts = [
            self.id, self.name, self.category, self.activity,
            self.description, self.city, self.lat, self.lon,
            self.level, self.min_age, self.owner_id, self.status,
            self.max_members, self.routine_schedule, self.banner_key,
        ]
        result = []
        for part in parts:
            result.append(clean_text(part))
        return "|".join(result)


# Data model for one user account
class Account:
    def __init__(self, id, username, password_hash, full_name, birth_date, role):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.full_name = full_name
        self.birth_date = birth_date
        self.role = role

    # Convert object into one pipe-separated line for accounts.txt
    def to_line(self):
        parts = [
            self.id, self.username, self.password_hash,
            self.full_name, self.birth_date, self.role,
        ]
        result = []
        for part in parts:
            result.append(clean_text(part))
        return "|".join(result)


# Parse one line from communities.txt; return None if the line is broken
def community_from_line(line):
    parts = line.strip().split("|")
    if len(parts) not in (12, 15):
        return None
    try:
        lat = float(parts[6])
        lon = float(parts[7])
        min_age = int(parts[9])
        if len(parts) == 15:
            max_members = int(parts[12])
            routine_schedule = parts[13]
            banner_key = parts[14]
        else:
            max_members = 30
            routine_schedule = "-"
            banner_key = parts[0]
    except ValueError:
        return None
    return Community(
        parts[0], parts[1], parts[2], parts[3], parts[4],
        parts[5], lat, lon, parts[8], min_age,
        parts[10], parts[11], max_members, routine_schedule, banner_key,
    )


# Parse one line from accounts.txt; return None if the line is broken
def account_from_line(line):
    parts = line.strip().split("|")
    if len(parts) != 6:
        return None
    return Account(
        parts[0], parts[1], parts[2],
        parts[3], parts[4], parts[5],
    )