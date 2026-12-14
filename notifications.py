# notifications.py - notifications, join request actions, and schedule reminders
from datetime import date, datetime

import membership
import storage


# Format timestamp "2026-12-15 07:06" as relative text like "5m ago"
def relative_time(timestamp_text):
    try:
        dt = datetime.strptime(timestamp_text, "%Y-%m-%d %H:%M")
    except ValueError:
        return timestamp_text
    diff = datetime.now() - dt
    minutes = int(diff.total_seconds() // 60)
    if minutes < 1:
        return "Just now"
    if minutes < 60:
        return f"{minutes}m ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h ago"
    days = hours // 24
    if days == 1:
        return "Yesterday"
    if days < 7:
        return f"{days}d ago"
    return timestamp_text[:10]


# Two uppercase initials from a full name, e.g. "Dinara Adriana" -> "DA"
def initials(name):
    result = ""
    for word in name.split():
        if len(result) < 2 and word[0].isalnum():
            result += word[0].upper()
    if result == "":
        return "?"
    return result


# Filter notifications for one account (newest first).
# filter_kind: "all", "unread", or "request".
def filter_notifications(account_id, filter_kind="all"):
    result = []
    for notif in storage.read_notifications(account_id):
        show = True
        if filter_kind == "unread" and notif["is_read"] != "0":
            show = False
        if filter_kind == "request" and notif["kind"] != "request":
            show = False
        if show:
            result.append(notif)
    return result


# Create a join request notification for the community owner
def notify_owner(applicant_id, community_id):
    applicant = storage.find_account_by_id(applicant_id)
    community = storage.find_community_by_id(community_id)
    if applicant is None or community is None:
        return False
    return membership.notify_owner_request(applicant, community)


# Find the matching pending join request for a "request" notification
def find_matching_request(notif):
    if notif["kind"] != "request":
        return None
    for req in storage.read_requests():
        if req["community_id"] == notif["community_id"] and req["status"] == "pending":
            applicant = storage.find_account_by_id(req["account_id"])
            if applicant is not None and notif["message"].startswith(applicant.full_name):
                return req
    return None


# Approve or reject one join request and notify the applicant. Return (success, message).
def handle_request(request_id, approve):
    target = None
    for item in storage.read_requests():
        if item["id"] == request_id:
            target = item
    if target is None:
        return False, "Request not found"

    community = storage.find_community_by_id(target["community_id"])
    if community is None:
        return False, "Community not found"

    if approve:
        if membership.is_full(community):
            return False, f"{community.name} has reached its member capacity"
        status = "approved"
        code = membership.assign_member_code(community, target["account_id"])
        msg = f"Your request to join {community.name} was approved! Member code: {code}"
        reply = f"Request approved. Code {code} sent to member."
    else:
        status = "rejected"
        msg = f"Your request to join {community.name} was declined."
        reply = "Request declined."

    storage.update_request_status(request_id, status)
    storage.add_notification(target["account_id"], "result", msg, community.id)
    return True, reply


# Save or remove a schedule reminder. Return (is_saved_now, message).
def toggle_reminder(account_id, schedule_id, community_id):
    if storage.has_reminder(account_id, schedule_id):
        storage.remove_reminder(account_id, schedule_id)
        return False, "Schedule reminder removed."

    sched = storage.find_schedule_by_id(schedule_id)
    storage.add_reminder(account_id, schedule_id, community_id)
    if sched is not None:
        return True, f'Reminder saved for "{sched["title"]}" on {sched["date"]} at {sched["time"]}.'
    return True, "Schedule reminder saved!"


def _reminder_sort_key(item):
    return item["date"] + " " + item["time"]


# Upcoming saved reminders for one account, enriched with schedule & community info
def upcoming_reminders(account_id):
    today = date.today().isoformat()
    result = []
    for rem in storage.read_reminders(account_id):
        sched = storage.find_schedule_by_id(rem["schedule_id"])
        community = storage.find_community_by_id(rem["community_id"])
        if sched is not None and community is not None and sched["date"] >= today:
            result.append({
                "schedule_id": sched["id"],
                "community_id": community.id,
                "community_name": community.name,
                "date": sched["date"],
                "time": sched["time"],
                "title": sched["title"],
                "place": sched["place"],
            })
    result.sort(key=_reminder_sort_key)
    return result


# Testing helper: insert sample notifications for one account
def add_sample_notifications(account_id):
    owned = []
    for community in storage.read_communities():
        if community.owner_id == account_id and community.status == "approved":
            owned.append(community)
    if len(owned) > 0:
        applicant = "U001" if account_id != "U001" else "U002"
        storage.add_request(applicant, owned[0].id, "new",
                            "Excited to join weekly meetups!", "pending")
        notify_owner(applicant, owned[0].id)
    storage.add_notification(account_id, "announcement",
                             "Tomorrow 07.00: Morning meetup at Taman Bungkul")
    storage.add_notification(account_id, "result",
                             "Your request to join Surabaya Tech Community was approved!")
    storage.add_notification(account_id, "status",
                             "New communities near Surabaya match your interests")