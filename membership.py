# membership.py - joining rules, member codes, user status, and member chat
import auth
import storage

MIN_REASON = 5
MAX_MESSAGE = 300


# Build code prefix from the first letter of each word, e.g. "Sidoarjo Cycling Club" -> "SCC"
def code_prefix(community_name):
    result = ""
    for word in community_name.split():
        if word[0].isalpha():
            result += word[0].upper()
    if result == "":
        return "COM"
    return result[:4]


# Generate a new unused member code for one community, e.g. "SCC-001"
def create_code(community):
    prefix = code_prefix(community.name)
    number = len(storage.read_members(community.id)) + 1
    code = f"{prefix}-{number:03d}"
    while storage.find_code(code) is not None:
        number += 1
        code = f"{prefix}-{number:03d}"
    storage.add_code(code, community.id)
    return code


# Generate a new code and assign it immediately to one account
def assign_member_code(community, account_id):
    code = create_code(community)
    storage.use_code(code, account_id)
    return code


# Member code owned by one account in a community, or "-" if none
def member_code(account_id, community_id):
    for item in storage.read_members(community_id):
        if item["used_by"] == account_id:
            return item["code"]
    return "-"


# Number of verified members (used codes) in one community
def member_count(community_id):
    total = 0
    for item in storage.read_members(community_id):
        if item["used_by"] != "-":
            total += 1
    return total


# True if community has reached its member capacity
def is_full(community):
    return member_count(community.id) >= community.max_members


# User status for one community: "member", "pending", "rejected", or "none"
def user_status(account_id, community_id):
    if member_code(account_id, community_id) != "-":
        return "member"
    status = "none"
    for req in storage.read_requests():
        if req["account_id"] == account_id and req["community_id"] == community_id:
            if req["status"] == "pending":
                return "pending"
            if req["status"] == "rejected":
                status = "rejected"
    return status


# True if the account is the owner or a verified member (allowed to join chat)
def is_member_or_owner(account_id, community):
    if community.owner_id == account_id:
        return True
    return user_status(account_id, community.id) == "member"


# Join date (YYYY-MM-DD) from an approved request, or "-" if not found
def join_date(account_id, community_id):
    result = "-"
    for req in storage.read_requests():
        if (req["account_id"] == account_id
                and req["community_id"] == community_id
                and req["status"] == "approved"):
            result = req["created_at"][:10]
    return result


# Check general joining rules. Return error message, or "" if allowed.
def can_join(user, community):
    if community.status != "approved":
        return "This community has not been approved by admin yet"
    if community.owner_id == user.id:
        return "You are the owner of this community"
    status = user_status(user.id, community.id)
    if status == "member":
        return "You are already a member of this community"
    if status == "pending":
        return "Your join request is still waiting for owner approval"
    if is_full(community):
        return f"This community is full ({community.max_members}/{community.max_members} members)"
    age = auth.account_age(user)
    if age is not None and age < community.min_age:
        return f"This community is for ages {community.min_age} and above"
    return ""


# Notify owner of a new join request. Keep sentence format for Notifications matching.
def notify_owner_request(user, community):
    msg = f"{user.full_name} wants to join {community.name}"
    return storage.add_notification(community.owner_id, "request", msg, community.id)


# Join immediately using an offline member code. Return (True, code) or (False, error).
def join_with_code(user, community, code):
    error = can_join(user, community)
    if error != "":
        return False, error
    code = code.strip().upper()
    if code == "":
        return False, "Please enter your member code"
    data = storage.find_code(code)
    if data is None:
        return False, "Member code not found"
    if data["community_id"] != community.id:
        return False, "This code belongs to another community"
    if data["used_by"] != "-":
        return False, "This code has already been used"
    storage.use_code(code, user.id)
    storage.add_request(user.id, community.id, "code", "-", "approved")
    msg = f"{user.full_name} joined {community.name} using member code {code}"
    storage.add_notification(community.owner_id, "status", msg, community.id)
    return True, code


# Submit a join request as a new member. Return (success, message).
def submit_request(user, community, reason):
    error = can_join(user, community)
    if error != "":
        return False, error
    reason = reason.strip()
    if reason == "":
        return False, "Please write your reason for joining"
    if "|" in reason:
        return False, "Reason cannot contain the | character"
    if len(reason) < MIN_REASON:
        return False, f"Reason must be at least {MIN_REASON} characters (currently {len(reason)})"
    req_id = storage.add_request(user.id, community.id, "new", reason, "pending")
    if req_id is None:
        return False, "Could not save request. Please try again"
    notify_owner_request(user, community)
    return True, "Request sent! Wait for approval from the community owner."


# Send a chat message inside a community (members and owner only).
def send_chat_message(user, community, content):
    if not is_member_or_owner(user.id, community):
        return False, "Join this community first to participate in the chat"
    content = content.strip()
    if content == "":
        return False, "Message cannot be empty"
    if "|" in content:
        return False, "Message cannot contain the | character"
    if len(content) > MAX_MESSAGE:
        return False, f"Message is too long (max {MAX_MESSAGE} characters)"
    saved = storage.add_message(community.id, user.id, user.full_name, content)
    if saved:
        return True, "Message sent"
    return False, "Could not send message"