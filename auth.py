# auth.py - sign up, sign in, account validation, and user profile helpers
import hashlib
from datetime import date

import locations
import storage
from models import Account

MIN_AGE = 13
MIN_PASSWORD = 6
MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


# Hash password with SHA-256 (64-character hex string)
def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# True if leap year (February has 29 days)
def is_leap_year(year):
    if year % 400 == 0:
        return True
    if year % 100 == 0:
        return False
    return year % 4 == 0


# Number of days in a month for a given year
def days_in_month(year, month):
    if month == 2:
        if is_leap_year(year):
            return 29
        return 28
    if month in (4, 6, 9, 11):
        return 30
    return 31


# Validate year, month, and day. Return error message, or "" if valid.
def validate_date(year, month, day):
    try:
        y = int(year)
        m = int(month)
        d = int(day)
    except (ValueError, TypeError):
        return "Birth date is incomplete. Select year, month, and day"
    if m < 1 or m > 12:
        return "Birth month is invalid"
    max_day = days_in_month(y, m)
    if d < 1 or d > max_day:
        if m == 2 and max_day == 28:
            return f"February {y} only has 28 days (not a leap year)"
        return f"{MONTH_NAMES[m - 1]} {y} only has {max_day} days"
    return ""


# Build YYYY-MM-DD date string, or None if invalid
def build_date(year, month, day):
    try:
        born = date(int(year), int(month), int(day))
    except (ValueError, TypeError):
        return None
    return f"{born.year:04d}-{born.month:02d}-{born.day:02d}"


# Calculate age from YYYY-MM-DD, or None if format is invalid
def calculate_age(birth_date):
    try:
        year, month, day = birth_date.split("-")
        born = date(int(year), int(month), int(day))
    except ValueError:
        return None
    today = date.today()
    age = today.year - born.year
    if today.month < born.month:
        age -= 1
    elif today.month == born.month and today.day < born.day:
        age -= 1
    return age


# Age of one Account object
def account_age(account):
    return calculate_age(account.birth_date)


# Validate Sign Up form fields from top to bottom. Return "" if all valid.
def validate_register(full_name, username, year, month, day, password, confirm_password):
    full_name = full_name.strip()
    username = username.strip()

    if full_name == "":
        return "Full name cannot be empty"
    if "|" in full_name:
        return "Full name cannot contain the | character"
    if username == "":
        return "Username cannot be empty"
    if " " in username:
        return "Username cannot contain spaces"
    if "|" in username:
        return "Username cannot contain the | character"
    if storage.find_account_by_username(username) is not None:
        return "Username is already taken"

    date_error = validate_date(year, month, day)
    if date_error != "":
        return date_error
    age = calculate_age(build_date(year, month, day))
    if age < 0:
        return "Birth date cannot be in the future"
    if age < MIN_AGE:
        return f"Minimum age is {MIN_AGE} years old (you are {age})"

    if password == "":
        return "Password cannot be empty"
    if len(password) < MIN_PASSWORD:
        return f"Password must be at least {MIN_PASSWORD} characters (currently {len(password)})"
    if confirm_password == "":
        return "Please repeat your password"
    if password != confirm_password:
        return "Passwords do not match"
    return ""


# Create a new account and its default profile. Return (success, message).
def register_account(full_name, username, year, month, day, password, confirm_password):
    error = validate_register(
        full_name, username, year, month, day, password, confirm_password
    )
    if error != "":
        return False, error

    new_id = storage.next_id("accounts.txt", "U")
    account = Account(
        new_id,
        username.strip(),
        hash_password(password),
        full_name.strip(),
        build_date(year, month, day),
        "user",
    )
    if storage.append_line("accounts.txt", account.to_line()):
        storage.save_profile(new_id, "-", locations.DEFAULT_CITY, "-", "-", "-")
        return True, "Account created successfully!"
    return False, "Could not save account. Please try again"


# Verify login. Return Account object if valid, or None if invalid.
def sign_in(username, password):
    account = storage.find_account_by_username(username.strip())
    if account is not None and account.password_hash == hash_password(password):
        return account
    return None


# True if this account has the admin role
def is_admin(account):
    return account is not None and account.role == "admin"


# Split stored interests text like "Technology,Sports" into a list
def parse_interests(interests_text):
    if interests_text == "" or interests_text == "-":
        return []
    result = []
    for item in interests_text.split(","):
        cleaned = item.strip()
        if cleaned != "" and cleaned not in result:
            result.append(cleaned)
    return result


# Update user profile data (bio, city, social links, interest categories).
# Return (success, message).
def update_profile(account_id, bio, city, instagram, social_other, interests_list):
    bio = bio.strip()
    instagram = instagram.strip()
    social_other = social_other.strip()

    if "|" in bio or "|" in instagram or "|" in social_other:
        return False, "Profile fields cannot contain the | character"
    if len(bio) > 160:
        return False, "Bio must be at most 160 characters"
    if locations.coordinates(city) is None:
        return False, "Please select a valid city"

    clean_interests = []
    for item in interests_list:
        tag = item.strip()
        if tag != "" and tag not in clean_interests:
            clean_interests.append(tag)
    interests_text = ",".join(clean_interests) if len(clean_interests) > 0 else "-"

    saved = storage.save_profile(
        account_id, bio, city, instagram, social_other, interests_text
    )
    if saved:
        return True, "Profile updated successfully!"
    return False, "Could not save profile changes"