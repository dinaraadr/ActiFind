# seed_data.py - generate initial_data/*.txt (25 Nusantara communities + demo accounts)
# and extract unique community banners from Katalog_25_Komunitas_Nusantara.docx (if present)
from datetime import date, timedelta
import io
import os
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile

from PIL import Image

import auth
import membership
import notifications
import owner
import storage

DATA_DIR = getattr(storage, "DATA_DIR", "data")
INITIAL_DIR = getattr(storage, "INITIAL_DIR", "initial_data")
BANNERS_DIR = "banners"
CATALOG_DOCX = "Katalog_25_Komunitas_Nusantara.docx"


def future_date(days_ahead):
    return (date.today() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")


# Extract the 25 unique banners from Katalog_25_Komunitas_Nusantara.docx -> banners/K000.png..K024.png
def extract_banners_from_docx():
    if not os.path.exists(CATALOG_DOCX):
        print(f"Info: '{CATALOG_DOCX}' not found in folder, skipping banner extraction.")
        return 0

    os.makedirs(BANNERS_DIR, exist_ok=True)
    extracted = 0
    try:
        with zipfile.ZipFile(CATALOG_DOCX, "r") as zf:
            rels_xml = ET.fromstring(zf.read("word/_rels/document.xml.rels"))
            rid_to_target = {}
            for rel in rels_xml:
                rid = rel.attrib.get("Id", "")
                target = rel.attrib.get("Target", "")
                if rid and target:
                    rid_to_target[rid] = "word/" + target.lstrip("/")

            doc_xml = ET.fromstring(zf.read("word/document.xml"))
            ns = {
                "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
                "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
                "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
            }

            for tbl in doc_xml.findall(".//w:tbl", ns):
                text = "".join(tbl.itertext())
                match = re.search(r"\b(K\d{3})\b", text)
                if not match:
                    continue
                code = match.group(1)
                blip = tbl.find(".//a:blip", ns)
                if blip is None:
                    continue
                rid = blip.attrib.get(f"{{{ns['r']}}}embed", "")
                target = rid_to_target.get(rid, "")
                if target and target in zf.namelist():
                    raw = zf.read(target)
                    img = Image.open(io.BytesIO(raw)).convert("RGB")
                    out_path = os.path.join(BANNERS_DIR, f"{code}.png")
                    img.save(out_path, format="PNG")
                    extracted += 1
    except Exception as exc:
        print(f"Warning: could not extract banners ({exc})")
    print(f"Banners extracted to '{BANNERS_DIR}/': {extracted}")
    return extracted


# Reset data/ and initial_data/ cleanly before seeding
def reset_folders():
    for folder in (DATA_DIR, INITIAL_DIR):
        if os.path.isdir(folder):
            shutil.rmtree(folder)
        os.makedirs(folder, exist_ok=True)
    storage.prepare_data()


# Promote a registered username to admin role inside accounts.txt
def promote_to_admin(username):
    acc_file = os.path.join(DATA_DIR, "accounts.txt")
    if not os.path.exists(acc_file):
        return
    with open(acc_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    updated = []
    for line in lines:
        parts = line.strip().split("|")
        if len(parts) >= 6 and parts[1] == username:
            parts[-1] = "admin"
            updated.append("|".join(parts) + "\n")
        else:
            updated.append(line)
    with open(acc_file, "w", encoding="utf-8") as f:
        f.writelines(updated)


# Accounts: Admin + Team Members + Demo User + Regional Organizers
ACCOUNTS = [
    # (full_name, username, year, month, day, password, is_admin)
    ("ActiFind Admin", "admin", "1998", "01", "10", "admin123", True),
    ("Dinara Adriana", "dinara", "2006", "04", "18", "actifind123", False),
    ("Narendra Surya", "naren", "2006", "08", "22", "actifind123", False),
    ("Fakhri Haekal", "haekal", "2006", "02", "14", "actifind123", False),
    ("Alya Putri", "demo", "2005", "07", "09", "demo123", False),
    ("Rizky Pratama", "rizky", "2002", "05", "12", "actifind123", False),
    ("Siti Rahma", "rahma", "2001", "11", "03", "actifind123", False),
    ("Budi Santoso", "budi", "2000", "09", "25", "actifind123", False),
    ("Dewi Lestari", "dewi", "2003", "03", "19", "actifind123", False),
    ("Farhan Akbar", "farhan", "2001", "06", "28", "actifind123", False),
]

# 25 Nusantara Communities (K000 - K024)
# (banner_key, owner_username, name, category, activity, description,
#  city, lat, lon, level, min_age, capacity, routine)
COMMUNITIES_25 = [
    ("K000", "rizky", "Aceh Heritage Walk", "Culture", "Historical walking tour",
     "Explore historic landmarks and learn about Acehnese heritage together through guided weekend walking tours.",
     "Banda Aceh", "5.5483", "95.3238", "Beginner", "15", "40", "Every Sunday, 07.00"),
    ("K001", "rahma", "Medan Culinary Explorer", "Culinary", "Local culinary tour",
     "Hunt for and celebrate iconic Medan dishes like Bika Ambon, Soto Medan, and traditional street food spots.",
     "Medan", "3.5899", "98.6681", "Beginner", "15", "35", "Every Saturday, 16.00"),
    ("K002", "budi", "Padang Nature Lovers", "Environment", "Nature exploration",
     "Discover the natural beauty of West Sumatra through scenic trail hikes and environmental education trips.",
     "Padang", "-0.9456", "100.3588", "Intermediate", "17", "30", "Every Sunday, 06.30"),
    ("K003", "dewi", "Palembang River Community", "Environment", "River conservation",
     "Join river cleanups and interactive workshops about preserving the Musi River ecosystem and water quality.",
     "Palembang", "-2.9954", "104.7537", "Beginner", "15", "45", "Every Saturday, 07.30"),
    ("K004", "farhan", "Lampung Underwater Photography", "Arts", "Nature photography",
     "Learn underwater and coastal photography techniques while exploring the stunning shorelines of Lampung.",
     "Bandar Lampung", "-5.4287", "105.2663", "Intermediate", "17", "25", "1st & 3rd Sunday, 07.00"),
    ("K005", "naren", "Jakarta Urban Sketchers", "Arts", "Urban sketching",
     "Sketch lively cityscapes and iconic historic buildings across Jakarta together with fellow drawing enthusiasts.",
     "Jakarta", "-6.2000", "106.8167", "Beginner", "13", "50", "Every Saturday, 08.00"),
    ("K006", "haekal", "Bandung Indie Music Club", "Music", "Indie music & jamming",
     "Share original songs, practice musical instruments, and host cozy acoustic and indie jamming sessions.",
     "Bandung", "-6.9201", "107.6008", "Beginner", "15", "40", "Every Friday, 18.30"),
    ("K007", "rahma", "Yogyakarta Culture Circle", "Culture", "Traditional Javanese arts",
     "Study Javanese heritage through cultural discussions, museum visits, and hands-on traditional art sessions.",
     "Yogyakarta", "-7.7898", "110.3785", "Beginner", "15", "40", "Every Sunday, 09.00"),
    ("K008", "budi", "Semarang History Hunters", "Culture", "Heritage walk",
     "Explore the Old Town (Kota Lama) district and document historic architecture and stories across Semarang.",
     "Semarang", "-6.9777", "110.4253", "Beginner", "15", "35", "Every Saturday, 07.30"),
    ("K009", "dinara", "Surabaya Tech Community", "Technology", "Coding & tech workshops",
     "Discuss modern software engineering, learn Python and web dev, and collaborate on local digital projects.",
     "Surabaya", "-7.2709", "112.7373", "Intermediate", "15", "50", "Every Saturday, 14.00"),
    ("K010", "farhan", "Bali Surf and Ocean Club", "Sports", "Surfing & beach care",
     "Learn ocean surfing techniques, water safety fundamentals, and take part in weekly coastal beach cleanups.",
     "Denpasar", "-8.6551", "115.2095", "Intermediate", "17", "30", "Every Sunday, 06.30"),
    ("K011", "dewi", "Lombok Traditional Crafts", "Crafts", "Traditional weaving",
     "Learn authentic Lombok handweaving and traditional handicrafts directly alongside local community artisans.",
     "Mataram", "-8.5833", "116.1391", "Beginner", "15", "30", "Every Saturday, 10.00"),
    ("K012", "rizky", "Kupang Coastal Care", "Environment", "Coastal conservation",
     "Take action to protect Kupang beaches through mangrove planting, coastal cleanups, and youth eco-education.",
     "Kupang", "-10.1679", "123.5836", "Beginner", "15", "40", "Every Sunday, 07.00"),
    ("K013", "rahma", "Pontianak Equator Explorers", "Education", "Geography field study",
     "Explore the equator phenomenon and study tropical geography through engaging outdoor field experiments.",
     "Pontianak", "-0.0280", "109.3315", "Beginner", "13", "35", "Every Saturday, 08.30"),
    ("K014", "budi", "Banjarmasin River Culture", "Culture", "River culture & floating market",
     "Experience riverfront community life and document South Kalimantan's iconic floating market traditions.",
     "Banjarmasin", "-3.3159", "114.5891", "Beginner", "15", "35", "Every Sunday, 06.00"),
    ("K015", "dewi", "Samarinda Green Community", "Environment", "Urban greening",
     "Learn practical urban gardening techniques and join neighborhood tree planting and park maintenance drives.",
     "Samarinda", "-0.4968", "117.1394", "Beginner", "15", "40", "Every Saturday, 07.00"),
    ("K016", "farhan", "Makassar Maritime Club", "Education", "Maritime history study",
     "Learn about South Sulawesi's coastal heritage, traditional Phinisi shipbuilding, and maritime exploration.",
     "Makassar", "-5.1354", "119.4238", "Beginner", "15", "40", "Every Sunday, 08.00"),
    ("K017", "rizky", "Manado Marine Lovers", "Environment", "Coral reef conservation",
     "Explore North Sulawesi's rich marine biodiversity and join workshops on coral reef conservation.",
     "Manado", "1.4829", "124.8383", "Intermediate", "17", "30", "2nd & 4th Saturday, 07.30"),
    ("K018", "rahma", "Palu Coffee Community", "Culinary", "Coffee brewing education",
     "Discover Central Sulawesi single-origin coffee beans and practice manual pour-over brewing techniques.",
     "Palu", "-0.8946", "119.8636", "Beginner", "17", "35", "Every Friday, 19.00"),
    ("K019", "budi", "Toraja Cultural Society", "Culture", "Traditional Toraja studies",
     "Study Tongkonan architecture, traditional woodcarving crafts, and cultural heritage of the Toraja people.",
     "Makale", "-3.0968", "119.8531", "Beginner", "15", "30", "Every Saturday, 09.00"),
    ("K020", "dewi", "Ambon Music Circle", "Music", "Traditional Maluku music",
     "Practice vocal harmonies and learn traditional Maluku instruments in a welcoming community music circle.",
     "Ambon", "-3.6957", "128.1625", "Beginner", "13", "45", "Every Thursday, 17.00"),
    ("K021", "farhan", "Ternate Spice Heritage", "Culture", "Spice trade history",
     "Explore the rich history of the Maluku spice trade, colonial forts, and North Maluku cultural heritage.",
     "Ternate", "0.7930", "127.3630", "Beginner", "15", "30", "Every Sunday, 08.00"),
    ("K022", "rizky", "Jayapura Digital Creators", "Technology", "Digital content creation",
     "Learn photography, graphic design, and digital storytelling to showcase Papua's culture and innovation.",
     "Jayapura", "-2.6544", "140.7680", "Beginner", "15", "40", "Every Saturday, 15.00"),
    ("K023", "rahma", "Biak Ocean Education", "Education", "Marine literacy",
     "Study marine ecosystems, coastal biodiversity, and sustainable ocean habits through hands-on workshops.",
     "Biak", "-1.1760", "136.0820", "Beginner", "15", "35", "Every Saturday, 08.00"),
    ("K024", "budi", "Merauke Wildlife Awareness", "Environment", "Biodiversity education",
     "Learn about South Papua's unique flora and fauna and promote wildlife habitat awareness in the community.",
     "Merauke", "-8.4932", "140.4018", "Beginner", "15", "35", "Every Sunday, 07.30"),
]


def seed_all():
    extract_banners_from_docx()
    reset_folders()

    # 1. Register accounts
    users = {}
    for (full_name, uname, y, m, d, pwd, is_adm) in ACCOUNTS:
        ok, msg = auth.register_account(full_name, uname, y, m, d, pwd, pwd)
        if not ok:
            raise RuntimeError(f"Failed to register {uname}: {msg}")
        if is_adm:
            promote_to_admin(uname)
        acc = auth.sign_in(uname, pwd)
        if acc is None:
            raise RuntimeError(f"Failed to sign in {uname}")
        users[uname] = acc
    print(f"Accounts created: {len(users)}")

    # 2. Populate profiles (city + bio + social + interests for recommendations)
    auth.update_profile(
        users["dinara"].id,
        "Data Science student who loves Python, weekend walks, and coffee meetups.",
        "Surabaya", "@dinara.adriana", "github.com/dinara",
        ["Technology", "Culture", "Culinary"],
    )
    auth.update_profile(
        users["naren"].id,
        "Urban sketching, UI design, and exploring creative communities across Indonesia.",
        "Surabaya", "@narendra.sp", "github.com/Narendra-SP",
        ["Arts", "Technology", "Music"],
    )
    auth.update_profile(
        users["haekal"].id,
        "Indie guitar player and backend enthusiast building apps with friends.",
        "Surabaya", "@mfakhrihaekal", "github.com/mfakhrihaekal",
        ["Music", "Sports", "Technology"],
    )
    auth.update_profile(
        users["demo"].id,
        "New to Surabaya and excited to meet friends in tech, arts, and outdoor clubs!",
        "Surabaya", "@alya.explores", "-",
        ["Technology", "Arts", "Environment"],
    )

    # 3. Create 25 approved Nusantara communities
    comm_by_key = {}
    for row in COMMUNITIES_25:
        (bkey, owner_uname, name, cat, act, desc,
         city, lat, lon, lvl, age, cap, routine) = row
        ok, msg = owner.create_community(
            users[owner_uname], name, cat, act, desc,
            city, lvl, age, cap, routine, bkey,
            custom_lat=lat, custom_lon=lon,
            initial_event=None, is_admin=True,
        )
        if not ok:
            raise RuntimeError(f"Failed to create {name}: {msg}")

    for c in storage.read_communities():
        comm_by_key[c.banner_key] = c
    print(f"Approved communities created: {len(comm_by_key)}")

    # 4. Create 2 extra pending communities so Admin Panel is ready for live review
    owner.create_community(
        users["demo"], "Surabaya Morning Runners", "Sports", "5K casual running",
        "Friendly morning jogs around Bungkul Park and Tunjungan Street open to beginner runners every weekend.",
        "Surabaya", "Beginner", "15", "30", "Every Sunday, 06.00", "",
        custom_lat="-7.2892", custom_lon="112.7344", is_admin=False,
    )
    owner.create_community(
        users["demo"], "Malang Board Game Lounge", "Arts", "Tabletop & strategy games",
        "Meet every weekend in Malang to play modern strategy board games, learn new tabletop rules, and socialize.",
        "Malang", "Beginner", "13", "25", "Every Saturday, 15.00", "",
        custom_lat="-7.9797", custom_lon="112.6304", is_admin=False,
    )

    # 5. Add upcoming schedules for featured communities
    sby_tech = comm_by_key["K009"]
    jkt_sketch = comm_by_key["K005"]
    bdg_music = comm_by_key["K006"]
    bali_surf = comm_by_key["K010"]
    yogya_cult = comm_by_key["K007"]
    aceh_walk = comm_by_key["K000"]

    schedule_items = [
        (sby_tech.id, future_date(4), "14.00", "Python & Data Visualization Jam", "Koridor Coworking Space, Surabaya"),
        (sby_tech.id, future_date(11), "13.30", "Build Your First Desktop App", "Perpustakaan Daerah Surabaya"),
        (jkt_sketch.id, future_date(5), "08.00", "Kota Tua Architecture Sketchwalk", "Fatahillah Square, Jakarta"),
        (bdg_music.id, future_date(6), "18.30", "Acoustic Night & Open Mic", "Cihampelas Creative Space, Bandung"),
        (bali_surf.id, future_date(7), "06.30", "Beginner Surf & Beach Cleanup", "Kuta Beach Gate 3, Denpasar"),
        (yogya_cult.id, future_date(8), "09.00", "Batik Motif Discussion & Walk", "Taman Sari, Yogyakarta"),
        (aceh_walk.id, future_date(9), "07.00", "Baiturrahman Heritage Morning Walk", "Taman Sari Banda Aceh"),
    ]
    for (cid, d, t, title, place) in schedule_items:
        owner.add_schedule(cid, d, t, title, place)

    # 6. Member codes & active memberships (so Member Card & Chat work immediately)
    for target_comm, joiners in [
        (sby_tech, ["naren", "haekal", "demo"]),
        (jkt_sketch, ["dinara", "haekal"]),
        (bdg_music, ["dinara", "naren"]),
        (bali_surf, ["demo"]),
    ]:
        for uname in joiners:
            code = membership.create_code(target_comm)
            membership.join_with_code(users[uname], target_comm, code)
        # Keep one extra unused code available for testing "I already have a member code"
        membership.create_code(target_comm)

    # 7. Pending join requests (visible in Owner Dashboard & Alerts)
    membership.submit_request(
        users["demo"], jkt_sketch,
        "I love sketching urban buildings on weekends and want to learn ink shading!",
    )
    membership.submit_request(
        users["demo"], bdg_music,
        "Playing acoustic guitar for 2 years and looking forward to jamming together.",
    )
    membership.submit_request(
        users["rizky"], sby_tech,
        "Interested in Python automation and joining Surabaya tech meetups.",
    )

    # 8. Announcements
    owner.add_announcement(
        sby_tech,
        "Welcome to this month's Python Jam! Bring your laptop and charger—beginner mentors will be ready at 14.00.",
    )
    owner.add_announcement(
        jkt_sketch,
        "This Saturday's sketchwalk meets at the main fountain in Kota Tua at 08.00 sharp. Don't forget water!",
    )
    owner.add_announcement(
        bdg_music,
        "Open mic slots for Friday acoustic night are now open—drop your song title in the member chat!",
    )

    # 9. Community Photo Gallery highlights
    for comm, title, caption in [
        (sby_tech, "Weekend Python Hackathon", "30 members collaborated on local civic data dashboards."),
        (sby_tech, "UI/UX Sharing Session", "Hands-on prototyping session at Koridor Surabaya."),
        (jkt_sketch, "Sunday Sketchwalk Collage", "Watercolors and fineliner sketches from Central Jakarta."),
        (bdg_music, "Friday Indie Jam Session", "Acoustic guitars, cajon, and original indie tracks."),
    ]:
        img_path = os.path.join(BANNERS_DIR, f"{comm.banner_key}.png")
        owner.add_photo(comm.id, title, caption, img_path if os.path.exists(img_path) else "-")

    # 10. Members-only Chat messages
    membership.send_chat_message(
        users["dinara"], sby_tech,
        "Hey everyone! Super excited for Saturday's Python workshop. Anyone bringing a dataset to explore?",
    )
    membership.send_chat_message(
        users["naren"], sby_tech,
        "I am! Bringing a clean CSV of Surabaya public parks to test some map charts.",
    )
    membership.send_chat_message(
        users["haekal"], sby_tech,
        "Count me in—I'll arrive 15 minutes early to help set up the projector.",
    )
    membership.send_chat_message(
        users["haekal"], bdg_music,
        "Drop your acoustic setlist ideas here before Friday evening!",
    )

    # 11. Wishlist & Schedule Reminders for quick demo
    for uname, keys in [
        ("dinara", ["K007", "K010", "K018"]),
        ("naren", ["K009", "K011"]),
        ("haekal", ["K009", "K020"]),
        ("demo", ["K005", "K006", "K010"]),
    ]:
        for bkey in keys:
            storage.add_wishlist(users[uname].id, comm_by_key[bkey].id)

    sby_scheds = storage.read_schedules(sby_tech.id)
    if len(sby_scheds) > 0:
        notifications.toggle_reminder(users["dinara"].id, sby_scheds[0]["id"], sby_tech.id)
        notifications.toggle_reminder(users["demo"].id, sby_scheds[0]["id"], sby_tech.id)

    # 12. Copy all generated .txt files from data/ -> initial_data/
    copied = 0
    for fname in sorted(os.listdir(DATA_DIR)):
        if fname.endswith(".txt"):
            shutil.copy2(os.path.join(DATA_DIR, fname), os.path.join(INITIAL_DIR, fname))
            copied += 1

    print(f"Copied {copied} data files to '{INITIAL_DIR}/'")
    print("Seeding complete! You can now run: python main.py")


if __name__ == "__main__":
    seed_all()