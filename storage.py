"""
storage.py
Plain-text (.txt) file persistence layer with automatic initial seed loading
and exception handling.
"""

import os
from models import (
    parse_account,
    parse_community,
    parse_member,
    parse_schedule,
    parse_announcement,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INITIAL_DIR = os.path.join(BASE_DIR, "initial_data")
DATA_DIR = os.path.join(BASE_DIR, "data")

DATA_FILES = [
    "accounts.txt",
    "communities.txt",
    "members.txt",
    "schedules.txt",
    "announcements.txt",
]


def ensure_data_files():
    """Ensure the runtime data/ folder exists and seed missing files from initial_data/."""
    try:
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
    except OSError as err:
        print(f"[Storage Warning] Could not create data directory: {err}")
        return

    for filename in DATA_FILES:
        target_path = os.path.join(DATA_DIR, filename)
        source_path = os.path.join(INITIAL_DIR, filename)
        if not os.path.exists(target_path):
            seed_lines = _read_raw_file(source_path)
            _write_raw_file(target_path, seed_lines)


def reset_demo_data():
    """Overwrite runtime data/ files with fresh copies from initial_data/."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    for filename in DATA_FILES:
        source_path = os.path.join(INITIAL_DIR, filename)
        target_path = os.path.join(DATA_DIR, filename)
        seed_lines = _read_raw_file(source_path)
        _write_raw_file(target_path, seed_lines)


def _read_raw_file(filepath):
    """Read non-empty lines from a text file safely."""
    lines = []
    try:
        with open(filepath, "r", encoding="utf-8") as file_obj:
            for raw_line in file_obj:
                stripped = raw_line.strip()
                if stripped:
                    lines.append(stripped)
    except FileNotFoundError:
        print(f"[Storage Info] File not found: {filepath}")
    except OSError as err:
        print(f"[Storage Error] Failed reading {filepath}: {err}")
    return lines


def _write_raw_file(filepath, lines):
    """Write a list of string lines to a text file safely."""
    try:
        with open(filepath, "w", encoding="utf-8") as file_obj:
            for line in lines:
                file_obj.write(line.strip() + "\n")
        return True
    except OSError as err:
        print(f"[Storage Error] Failed writing {filepath}: {err}")
        return False


def generate_next_id(existing_ids, prefix, width=3):
    """Generate the next sequential ID (e.g., U010, K030, J009, A004)."""
    max_num = 0
    for item_id in existing_ids:
        if item_id.startswith(prefix):
            suffix = item_id[len(prefix):]
            if suffix.isdigit():
                num = int(suffix)
                if num > max_num:
                    max_num = num
    next_num = max_num + 1
    return f"{prefix}{next_num:0{width}d}"


# --- Load Functions ---

def load_accounts():
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "accounts.txt")
    accounts = []
    for line in _read_raw_file(filepath):
        acc = parse_account(line)
        if acc is not None:
            accounts.append(acc)
    return accounts


def load_communities():
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "communities.txt")
    communities = []
    for line in _read_raw_file(filepath):
        comm = parse_community(line)
        if comm is not None:
            communities.append(comm)
    return communities


def load_members():
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "members.txt")
    members = []
    for line in _read_raw_file(filepath):
        mem = parse_member(line)
        if mem is not None:
            members.append(mem)
    return members


def load_schedules():
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "schedules.txt")
    schedules = []
    for line in _read_raw_file(filepath):
        sched = parse_schedule(line)
        if sched is not None:
            schedules.append(sched)
    return schedules


def load_announcements():
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "announcements.txt")
    announcements = []
    for line in _read_raw_file(filepath):
        ann = parse_announcement(line)
        if ann is not None:
            announcements.append(ann)
    return announcements


# --- Save Functions ---

def save_accounts(accounts):
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "accounts.txt")
    lines = [acc.to_line() for acc in accounts]
    return _write_raw_file(filepath, lines)


def save_communities(communities):
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "communities.txt")
    lines = [comm.to_line() for comm in communities]
    return _write_raw_file(filepath, lines)


def save_members(members):
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "members.txt")
    lines = [mem.to_line() for mem in members]
    return _write_raw_file(filepath, lines)


def save_schedules(schedules):
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "schedules.txt")
    lines = [sched.to_line() for sched in schedules]
    return _write_raw_file(filepath, lines)


def save_announcements(announcements):
    ensure_data_files()
    filepath = os.path.join(DATA_DIR, "announcements.txt")
    lines = [ann.to_line() for ann in announcements]
    return _write_raw_file(filepath, lines)


if __name__ == "__main__":
    # Quick verification test for Step 1
    accs = load_accounts()
    comms = load_communities()
    mems = load_members()
    scheds = load_schedules()
    anns = load_announcements()

    print("=== STEP 1 STORAGE VERIFICATION ===")
    print(f"Accounts loaded     : {len(accs)} -> Sample: {accs[0]}")
    print(f"Communities loaded  : {len(comms)} -> Sample: {comms[9]}")
    print(f"Members loaded      : {len(mems)} -> Sample: {mems[0]}")
    print(f"Schedules loaded    : {len(scheds)} -> Sample: {scheds[0]}")
    print(f"Announcements loaded: {len(anns)} -> Sample: {anns[0]}")