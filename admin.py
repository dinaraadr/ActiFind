# admin.py - rules for Admin Panel: checks, approve, and reject communities
import auth
import storage
from models import Community

MIN_NAME = 5
MAX_NAME = 40
MIN_DESCRIPTION = 30
MIN_OWNER_AGE = 18


# All communities currently waiting for admin review
def pending_communities():
    result = []
    for community in storage.read_communities():
        if community.status == "pending":
            result.append(community)
    return result


# Four automatic checks. Each item is (label, passed).
def check_community(community):
    name = community.name.strip()

    name_taken = False
    for other in storage.read_communities():
        if other.id != community.id and other.name.strip().lower() == name.lower():
            name_taken = True

    owner = storage.find_account_by_id(community.owner_id)
    if owner is None:
        age_label = "Owner account not found"
        age_ok = False
    else:
        age_label = f"Owner is at least {MIN_OWNER_AGE} years old"
        age = auth.account_age(owner)
        age_ok = age is not None and age >= MIN_OWNER_AGE

    name_ok = len(name) >= MIN_NAME and len(name) <= MAX_NAME
    desc_ok = len(community.description.strip()) >= MIN_DESCRIPTION
    return [
        (f"Name is {MIN_NAME} to {MAX_NAME} characters", name_ok),
        ("Name is not used by another community", not name_taken),
        (f"Description is at least {MIN_DESCRIPTION} characters", desc_ok),
        (age_label, age_ok),
    ]


# Update status of one community and save. Return Community or None.
def update_status(community_id, new_status):
    all_items = storage.read_communities()
    for community in all_items:
        if community.id == community_id:
            community.status = new_status
            storage.save_communities(all_items)
            return community
    return None


# Approve a community and notify its owner. Return (success, message).
def approve(community_id):
    community = update_status(community_id, "approved")
    if community is None:
        return False, "Community not found"
    msg = f'Community "{community.name}" was approved and is now visible in Explore'
    storage.add_notification(community.owner_id, "status", msg, community.id)
    return True, "Community approved"


# Reject a community (reason is required) and notify its owner.
def reject(community_id, reason):
    reason = reason.strip()
    if reason == "":
        return False, "Rejection reason cannot be empty"
    community = update_status(community_id, "rejected")
    if community is None:
        return False, "Community not found"
    msg = f'Community "{community.name}" was rejected. Reason: {reason}'
    storage.add_notification(community.owner_id, "status", msg, community.id)
    return True, "Community rejected"


# Testing helper: add two pending communities (one valid, one invalid)
def add_sample_pending():
    samples = [
        ("Surabaya Reading Circle", "Education", "Surabaya", -7.2709, 112.7373,
         "Beginner", 15, "U009",
         "Weekly book sharing and quiet reading sessions in central Surabaya parks."),
        ("Abc", "Arts", "Surabaya", -7.2709, 112.7373,
         "Beginner", 15, "U999", "Too short"),
    ]
    for (name, category, city, lat, lon, level, min_age, owner_id, desc) in samples:
        new_id = storage.next_id("communities.txt", "K")
        item = Community(
            new_id, name, category, "Community meetup", desc,
            city, lat, lon, level, min_age, owner_id, "pending",
            30, "Every Saturday, 16.00", new_id,
        )
        storage.append_line("communities.txt", item.to_line())