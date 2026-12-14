"""
models.py
Object-Oriented data models for accounts, communities, members, schedules,
and announcements.
"""

from datetime import date


def clean_field(text):
    """Sanitize text so pipe delimiter '|' and newlines do not corrupt .txt rows."""
    cleaned = str(text).replace("|", "/").replace("\n", " ").replace("\r", " ")
    return cleaned.strip()


class BaseModel:
    """Base class for all persistent records."""

    def __init__(self, record_id):
        self.record_id = record_id

    def to_line(self):
        return str(self.record_id)

    def __str__(self):
        return f"<{self.__class__.__name__} {self.record_id}>"


class Account(BaseModel):
    """Represents a user account (user or admin) with birth_date and hashed password."""

    def __init__(
        self,
        user_id,
        username,
        password_hash,
        full_name,
        birth_date="2000-01-01",
        role="user",
    ):
        super().__init__(user_id)
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.full_name = full_name
        self.birth_date = birth_date
        self.role = "admin" if role.lower() == "admin" else "user"

    def get_age(self):
        """Calculate current age in years from YYYY-MM-DD birth_date."""
        try:
            parts = self.birth_date.split("-")
            b_year = int(parts[0])
            b_month = int(parts[1])
            b_day = int(parts[2])
            today = date.today()
            age = today.year - b_year
            if (today.month, today.day) < (b_month, b_day):
                age -= 1
            return age
        except (ValueError, IndexError):
            return 0

    def to_line(self):
        parts = [
            clean_field(self.user_id),
            clean_field(self.username),
            clean_field(self.password_hash),
            clean_field(self.full_name),
            clean_field(self.birth_date),
            clean_field(self.role),
        ]
        return "|".join(parts)

    def __str__(self):
        return f"{self.full_name} (@{self.username}) [{self.role}, {self.get_age()} yrs]"


class Community(BaseModel):
    """Represents a community with category, activity, coordinates, skill level, and min_age."""

    def __init__(
        self,
        community_id,
        name,
        category,
        activity,
        description,
        city,
        latitude=0.0,
        longitude=0.0,
        skill_level="Beginner",
        min_age=13,
        owner_id="",
        status="approved",
    ):
        super().__init__(community_id)
        self.community_id = community_id
        self.name = name
        self.category = category
        self.activity = activity
        self.description = description
        self.city = city
        self.latitude = float(latitude)
        self.longitude = float(longitude)
        self.skill_level = skill_level
        self.min_age = int(min_age)
        self.owner_id = owner_id
        self.status = self._normalize_status(status)

    def _normalize_status(self, raw_status):
        val = str(raw_status).strip().lower()
        if val in ("approved", "disetujui", "active"):
            return "approved"
        if val in ("rejected", "ditolak"):
            return "rejected"
        return "pending"

    def get_prefix(self):
        """Generate a 3-letter uppercase prefix from the community name."""
        words = self.name.upper().split()
        letters = ""
        for word in words:
            for ch in word:
                if ch.isalpha():
                    letters += ch
                    break
            if len(letters) == 3:
                break
        if len(letters) < 3:
            for ch in self.name.upper():
                if ch.isalpha() and len(letters) < 3:
                    letters += ch
        while len(letters) < 3:
            letters += "X"
        return letters

    def to_line(self):
        parts = [
            clean_field(self.community_id),
            clean_field(self.name),
            clean_field(self.category),
            clean_field(self.activity),
            clean_field(self.description),
            clean_field(self.city),
            f"{self.latitude:.4f}",
            f"{self.longitude:.4f}",
            clean_field(self.skill_level),
            str(self.min_age),
            clean_field(self.owner_id),
            clean_field(self.status),
        ]
        return "|".join(parts)

    def __str__(self):
        return f"[{self.community_id}] {self.name} - {self.city} ({self.skill_level}, {self.min_age}+)"


class Member(BaseModel):
    """Represents a membership record linking a member code to a community."""

    def __init__(self, member_code, community_id, user_id="-"):
        super().__init__(member_code)
        self.member_code = member_code
        self.community_id = community_id
        self.user_id = user_id if user_id else "-"

    def to_line(self):
        parts = [
            clean_field(self.member_code),
            clean_field(self.community_id),
            clean_field(self.user_id),
        ]
        return "|".join(parts)

    def __str__(self):
        return f"{self.member_code} -> {self.community_id} (User: {self.user_id})"


class Schedule(BaseModel):
    """Represents an upcoming event or meetup schedule for a community."""

    def __init__(self, schedule_id, community_id, date_str, time_str, title, location):
        super().__init__(schedule_id)
        self.schedule_id = schedule_id
        self.community_id = community_id
        self.date = date_str
        self.time = time_str
        self.title = title
        self.location = location

    def to_line(self):
        parts = [
            clean_field(self.schedule_id),
            clean_field(self.community_id),
            clean_field(self.date),
            clean_field(self.time),
            clean_field(self.title),
            clean_field(self.location),
        ]
        return "|".join(parts)

    def __str__(self):
        return f"[{self.date} {self.time}] {self.title} @ {self.location}"


class Announcement(BaseModel):
    """Represents an announcement posted by a community owner."""

    def __init__(self, announcement_id, community_id, created_at, message):
        super().__init__(announcement_id)
        self.announcement_id = announcement_id
        self.community_id = community_id
        self.created_at = created_at
        self.message = message

    def to_line(self):
        parts = [
            clean_field(self.announcement_id),
            clean_field(self.community_id),
            clean_field(self.created_at),
            clean_field(self.message),
        ]
        return "|".join(parts)

    def __str__(self):
        return f"[{self.created_at}] ({self.community_id}) {self.message}"


# --- Line Parser Helpers ---

def parse_account(line):
    parts = line.strip().split("|")
    if len(parts) < 6:
        return None
    return Account(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5])


def parse_community(line):
    parts = line.strip().split("|")
    if len(parts) < 12:
        return None
    try:
        lat = float(parts[6])
        lon = float(parts[7])
        min_age = int(parts[9])
    except ValueError:
        lat, lon, min_age = 0.0, 0.0, 13
    return Community(
        parts[0],
        parts[1],
        parts[2],
        parts[3],
        parts[4],
        parts[5],
        lat,
        lon,
        parts[8],
        min_age,
        parts[10],
        parts[11],
    )


def parse_member(line):
    parts = line.strip().split("|")
    if len(parts) < 2:
        return None
    user_id = parts[2] if len(parts) > 2 else "-"
    return Member(parts[0], parts[1], user_id)


def parse_schedule(line):
    parts = line.strip().split("|")
    if len(parts) < 6:
        return None
    return Schedule(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5])


def parse_announcement(line):
    parts = line.strip().split("|")
    if len(parts) < 4:
        return None
    return Announcement(parts[0], parts[1], parts[2], parts[3])