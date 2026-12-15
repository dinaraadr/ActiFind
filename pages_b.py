# pages_b.py - Naren's pages: Home, Explore, Search, Nearby, Detail, and Wishlist
import math
import os
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont

import auth
import cards
import components as k
import illustrations
import locations
import logic
import membership
import notifications
import storage
from navigation import BottomNavBar


# Blend a circular icon button directly onto the exact crop of the banner image
# so corners match the banner artwork 100% seamlessly (no solid box behind circle)
def make_blended_banner_button(parent, banner_rgba, x, y, kind, command, size=40):
    patch = banner_rgba.crop((x, y, x + size, y + size)).convert("RGBA")
    composited = _composite_round_icon(patch, kind, size=size)
    photo = ctk.CTkImage(light_image=composited, dark_image=composited, size=(size, size))
    lbl = ctk.CTkLabel(
        parent, image=photo, text="", width=size, height=size, cursor="hand2",
    )
    lbl._photo_ref = photo
    lbl._bg_patch = patch
    lbl.bind("<Button-1>", lambda _e: command())
    return lbl


def _composite_round_icon(bg_patch, kind, size=40):
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Soft drop shadow inside the circular footprint
    d.ellipse([2, 3, size - 2, size - 1], fill=(15, 23, 42, 48))
    # Crisp white circle
    d.ellipse([2, 1, size - 2, size - 3], fill=(255, 255, 255, 252))

    # Extract center icon from illustrations.make_round_button
    raw = illustrations.make_round_button(kind).convert("RGBA")
    rw, rh = raw.size
    margin = max(4, rw // 5)
    inner = raw.crop((margin, margin, rw - margin, rh - margin))
    target_sz = size - 16
    inner = inner.resize((target_sz, target_sz), Image.LANCZOS)
    px = inner.load()
    for yy in range(target_sz):
        for xx in range(target_sz):
            r, g, b, a = px[xx, yy]
            if r > 240 and g > 240 and b > 240:
                px[xx, yy] = (r, g, b, 0)
    layer.alpha_composite(inner, (8, 7))

    return Image.alpha_composite(bg_patch, layer)


def _load_pil_font(size, bold=False):
    candidates = (
        ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
        if bold else
        ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


# Reusable chip that passes its own label back to a callback
class ChoiceChip(k.Chip):
    def __init__(self, parent, label, on_pick, active=False, width=None):
        self.label = label
        self.on_pick = on_pick
        super().__init__(parent, label, self._clicked, active=active, width=width)

    def _clicked(self):
        self.on_pick(self.label)


class LevelChip(ctk.CTkButton):
    def __init__(self, parent, label, on_pick, active=False, width=76):
        self.label = label
        self.on_pick = on_pick
        self.mint_fg = "#10B981"
        self.mint_dark = "#059669"
        self.mint_soft = "#E6F8F3"
        super().__init__(
            parent, text=label, command=self._clicked, width=width, height=30,
            corner_radius=14, font=k.make_font(11, True),
        )
        self.set_active(active)

    def set_active(self, active):
        if active:
            self.configure(
                fg_color=self.mint_fg, hover_color=self.mint_dark,
                text_color=k.WHITE,
            )
        else:
            self.configure(
                fg_color=self.mint_soft, hover_color=k.BORDER,
                text_color=self.mint_dark,
            )

    def _clicked(self):
        self.on_pick(self.label)


# ---------- Home Page ----------

class CategoryShortcut(ctk.CTkFrame):
    def __init__(self, parent, category, on_click):
        super().__init__(parent, fg_color="transparent", width=76, height=76)
        self.pack_propagate(False)
        self.category = category
        self.on_click = on_click

        tile = illustrations.make_category_tile(category, 46)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile, size=(46, 46))
        ctk.CTkButton(
            self, image=self._tile_ref, text="", command=self._pressed,
            width=50, height=50, corner_radius=14, border_spacing=0,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
        ).pack()
        ctk.CTkLabel(
            self, text=cards.truncate(category, 11), font=k.make_font(11, True),
            text_color=k.TEXT, height=16,
        ).pack(pady=(2, 0))

    def _pressed(self):
        self.on_click(self.category)


class HomePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.slide_index = 0
        self.user_city = (logic.user_city(app.active_account.id)
                          if app.active_account is not None else locations.DEFAULT_CITY)

        illustrations.attach_page_bg(self, variant="home")

        # Scrollable body above bottom navbar
        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=618, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=0)

        # Top greeting row
        top_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        top_row.pack(fill="x", padx=(16, 10), pady=(16, 8))

        first_name = "Explorer"
        if app.active_account is not None:
            first_name = app.active_account.full_name.split()[0]

        left_top = ctk.CTkFrame(top_row, fg_color="transparent")
        left_top.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            left_top, text=f"Hi, {first_name}!", font=k.make_font(21, True),
            text_color=k.TEXT, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            left_top, text=f"Exploring around {self.user_city}",
            font=k.make_font(12), text_color=k.GRAY, anchor="w",
        ).pack(anchor="w")

        # Saved Wishlist shortcut button on top right
        wish_img = illustrations.make_nav_icon("wishlist", active=True)
        self._wish_ref = ctk.CTkImage(light_image=wish_img, dark_image=wish_img,
                                      size=(20, 20))
        ctk.CTkButton(
            top_row, image=self._wish_ref, text="", command=self.open_wishlist,
            width=40, height=40, corner_radius=20, fg_color=k.BLUE_SOFT,
            hover_color=k.BORDER,
        ).pack(side="right")

        # Search bar
        search_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        search_row.pack(fill="x", padx=(16, 10), pady=(4, 12))
        self.search_entry = ctk.CTkEntry(
            search_row, height=40, corner_radius=16, border_width=2,
            border_color=k.BORDER, fg_color=k.SURFACE, text_color=k.TEXT,
            placeholder_text="Search communities, hobbies, cities...",
            placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(13),
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_entry.bind("<Return>", self.on_search_enter)

        ctk.CTkButton(
            search_row, text="Search", command=self.do_search, width=68,
            height=40, corner_radius=16, fg_color=k.BLUE,
            hover_color=k.BLUE_DARK, text_color=k.WHITE,
            font=k.make_font(12, True),
        ).pack(side="right")

        # Interactive 3-slide banner
        self.banner_box = ctk.CTkFrame(self.scroll, fg_color="transparent",
                                       width=342, height=122)
        self.banner_box.pack(padx=(14, 8), pady=(0, 6))
        self.banner_box.pack_propagate(False)

        self.banner_lbl = ctk.CTkLabel(
            self.banner_box, text="", width=342, height=122, cursor="hand2",
        )
        self.banner_lbl.place(x=0, y=0)
        self.banner_lbl.bind("<Button-1>", lambda _e: self.on_banner_click())

        # Slide controls (prev, dots, next)
        ctrl_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        ctrl_row.pack(pady=(0, 12))
        ctk.CTkButton(
            ctrl_row, text="‹", command=self.prev_slide, width=26, height=22,
            corner_radius=11, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(14, True),
        ).pack(side="left", padx=4)

        self.dots = []
        for idx in range(3):
            dot = ctk.CTkButton(
                ctrl_row, text="", width=10, height=8, corner_radius=4,
                fg_color=k.BORDER, hover_color=k.BLUE_LIGHT,
                command=lambda i=idx: self.set_slide(i),
            )
            dot.pack(side="left", padx=3)
            self.dots.append(dot)

        ctk.CTkButton(
            ctrl_row, text="›", command=self.next_slide, width=26, height=22,
            corner_radius=11, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(14, True),
        ).pack(side="left", padx=4)
        self.update_banner()

        # Categories row
        self.add_section_header("Categories", "See all", self.open_explore)
        cat_scroll = ctk.CTkScrollableFrame(
            self.scroll, width=342, height=82, orientation="horizontal",
            fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        cat_scroll.pack(fill="x", padx=(14, 8), pady=(2, 10))
        for cat in logic.category_list():
            CategoryShortcut(cat_scroll, cat, self.open_category).pack(
                side="left", padx=(0, 4)
            )

        # Recommended for You
        if app.active_account is not None:
            recs = logic.recommended_for(app.active_account.id, limit=3)
            if len(recs) > 0:
                profile = storage.get_profile(app.active_account.id)
                interests = auth.parse_interests(profile.get("interests", "-"))
                self.add_section_header("Recommended for You", "Edit interests",
                                        self.open_edit_profile)
                for comm in recs:
                    badge = "Popular"
                    if comm.category in interests:
                        badge = f"Matches {comm.category}"
                    else:
                        dist = logic.distance_to(self.user_city, comm)
                        if dist is not None and dist <= 25:
                            badge = logic.format_distance(dist) + " away"
                    cards.RecommendedCard(
                        self.scroll, comm, app, reason_badge=badge
                    ).pack(fill="x", padx=(14, 8), pady=(0, 8))

        # Near You section
        self.add_section_header(f"Near {self.user_city}", "Radar", self.open_nearby)
        nearby_pairs = logic.nearby(self.user_city, 25)[:4]
        if len(nearby_pairs) > 0:
            for (dist, comm) in nearby_pairs:
                cards.CommunityCard(
                    self.scroll, comm, app,
                    extra_text=logic.format_distance(dist),
                ).pack(fill="x", padx=(14, 8), pady=(0, 8))
        else:
            ctk.CTkLabel(
                self.scroll,
                text=f"No communities within 25 km of {self.user_city} yet.\n"
                     "Here are popular communities across Indonesia:",
                font=k.make_font(12), text_color=k.GRAY, justify="left", anchor="w",
            ).pack(anchor="w", padx=(16, 10), pady=(0, 8))
            for comm in logic.popular(4):
                cards.CommunityCard(self.scroll, comm, app).pack(
                    fill="x", padx=(14, 8), pady=(0, 8)
                )

        ctk.CTkFrame(self.scroll, fg_color="transparent", height=12).pack()
        BottomNavBar(self, app, "home").place(x=0, y=618)

    def add_section_header(self, title, action_text, action_cmd):
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", padx=(16, 10), pady=(6, 6))
        ctk.CTkLabel(
            row, text=title, font=k.make_font(15, True), text_color=k.TEXT,
        ).pack(side="left")
        ctk.CTkButton(
            row, text=action_text, command=action_cmd, width=60, height=24,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).pack(side="right")

    def update_banner(self):
        img = illustrations.make_home_banner(self.slide_index, self.user_city)
        self._banner_ref = ctk.CTkImage(light_image=img, dark_image=img,
                                        size=(342, 122))
        self.banner_lbl.configure(image=self._banner_ref)
        for i in range(len(self.dots)):
            if i == self.slide_index:
                self.dots[i].configure(width=22, fg_color=k.BLUE)
            else:
                self.dots[i].configure(width=8, fg_color=k.BORDER)

    def set_slide(self, index):
        self.slide_index = index % 3
        self.update_banner()

    def next_slide(self):
        self.set_slide(self.slide_index + 1)

    def prev_slide(self):
        self.set_slide(self.slide_index - 1)

    def on_banner_click(self):
        if self.slide_index == 0:
            self.app.open_page("explore")
        elif self.slide_index == 1:
            self.app.open_page("nearby")
        else:
            self.app.open_page("create")

    def on_search_enter(self, event):
        self.do_search()

    def do_search(self):
        q = self.search_entry.get().strip()
        if q != "":
            self.app.open_page("search", query=q)

    def open_explore(self):
        self.app.open_page("explore")

    def open_category(self, category):
        self.app.open_page("explore", category=category)

    def open_nearby(self):
        self.app.open_page("nearby")

    def open_wishlist(self):
        self.app.open_page("wishlist")

    def open_edit_profile(self):
        self.app.open_page("edit_profile")


# ---------- Explore Page ----------

class ExplorePage(ctk.CTkFrame):
    def __init__(self, master, app, category="All"):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.selected_category = category if category else "All"
        self.selected_level = "All Levels"
        self.selected_sort = "popular"

        illustrations.attach_page_bg(self, variant="explore")

        # Soft tinted top header block
        header = ctk.CTkFrame(
            self, width=380, height=114, fg_color=k.SURFACE, corner_radius=0
        )
        header.place(x=0, y=0)
        header.pack_propagate(False)

        ctk.CTkLabel(
            header, text="DISCOVER COMMUNITIES", height=16,
            font=k.make_font(10, True), text_color=k.BLUE,
        ).place(x=18, y=10)

        ctk.CTkLabel(
            header, text="Explore", height=30,
            font=k.make_font(22, semi=True), text_color=k.TEXT,
        ).place(x=18, y=28)

        self.count_pill = ctk.CTkLabel(
            header, text="", height=24, corner_radius=12, fg_color=k.BLUE_SOFT,
            text_color=k.BLUE, font=k.make_font(11, True), padx=10,
        )
        self.count_pill.place(x=362, y=42, anchor="e")

        # Search bar inside header
        self.search_entry = ctk.CTkEntry(
            header, width=272, height=38, corner_radius=15, border_width=2,
            border_color=k.BORDER, fg_color=k.WHITE, text_color=k.TEXT,
            placeholder_text="Search name, city, or activity...",
            placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(13),
        )
        self.search_entry.place(x=18, y=66)
        self.search_entry.bind("<Return>", self.on_search_enter)
        ctk.CTkButton(
            header, text="Go", command=self.do_search, width=64, height=38,
            corner_radius=15, fg_color=k.BLUE, hover_color=k.BLUE_DARK,
            text_color=k.WHITE, font=k.make_font(13, True),
        ).place(x=298, y=66)

        ctk.CTkFrame(
            self, width=380, height=1, fg_color=k.DIVIDER, corner_radius=0
        ).place(x=0, y=114)

        # Horizontal scrollable category chips
        cat_scroll = ctk.CTkScrollableFrame(
            self, width=364, height=36, orientation="horizontal",
            fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        cat_scroll.place(x=8, y=118)

        self.cat_chips = {}
        cats = ["All"] + logic.category_list()
        for idx, cat in enumerate(cats):
            display_lbl = "All Topics" if cat == "All" else cat
            chip_w = max(54, len(display_lbl) * 7 + 22)
            chip = ChoiceChip(
                cat_scroll, display_lbl,
                lambda _lbl, raw=cat: self.pick_category(raw),
                active=(cat == self.selected_category),
                width=chip_w,
            )
            chip.pack(side="left", padx=(6 if idx == 0 else 0, 6))
            self.cat_chips[cat] = chip

        # Level filter + Sort dropdown
        filter_row = ctk.CTkFrame(self, fg_color="transparent", width=352, height=34)
        filter_row.place(x=14, y=176)
        filter_row.pack_propagate(False)

        self.level_chips = {}
        level_specs = [
            ("All Levels", "All", 46, 4),
            ("Beginner", "Beginner", 66, 4),
            ("Intermediate", "Intermediate", 84, 6),
        ]
        for (full_lvl, short_lbl, chip_w, gap_r) in level_specs:
            chip = LevelChip(
                filter_row, short_lbl,
                lambda _lbl, full=full_lvl: self.pick_level(full),
                active=(full_lvl == self.selected_level),
                width=chip_w,
            )
            chip.pack(side="left", padx=(0, gap_r))
            self.level_chips[full_lvl] = chip

        self.sort_menu = ctk.CTkOptionMenu(
            filter_row, values=["Popular", "A–Z", "Open Spots"],
            command=self.pick_sort, width=142, height=30, corner_radius=12,
            fg_color=k.BLUE_SOFT, button_color=k.BLUE,
            button_hover_color=k.BLUE_DARK, text_color=k.TEXT,
            dropdown_fg_color=k.WHITE, dropdown_text_color=k.TEXT,
            dropdown_hover_color=k.BLUE_SOFT, font=k.make_font(11, True),
            dropdown_font=k.make_font(12),
        )
        self.sort_menu.set("Popular")
        self.sort_menu.pack(side="right")

        # Results list
        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=398, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=216)
        self.load_list()

        BottomNavBar(self, app, "explore").place(x=0, y=618)

    def load_list(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        items = logic.filter_communities(
            logic.approved_communities(),
            category=self.selected_category,
            level=self.selected_level,
            sort_by=self.selected_sort,
        )
        self.count_pill.configure(text=f"{len(items)} found")

        if len(items) == 0:
            ctk.CTkLabel(
                self.scroll,
                text="No communities match these filters.\nTry switching category or level!",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(90, 0))
            return

        for comm in items:
            cards.CommunityCard(self.scroll, comm, self.app).pack(
                fill="x", padx=(14, 6), pady=(0, 8)
            )

    def pick_category(self, category):
        self.selected_category = category
        for (name, chip) in self.cat_chips.items():
            chip.set_active(name == category)
        self.load_list()

    def pick_level(self, level):
        self.selected_level = level
        for (name, chip) in self.level_chips.items():
            chip.set_active(name == level)
        self.load_list()

    def pick_sort(self, choice):
        mapping = {"Popular": "popular", "A–Z": "az", "Open Spots": "spots"}
        self.selected_sort = mapping.get(choice, "popular")
        self.load_list()

    def on_search_enter(self, event):
        self.do_search()

    def do_search(self):
        q = self.search_entry.get().strip()
        if q != "":
            self.app.open_page("search", query=q)


# ---------- Search Page ----------

class SearchPage(ctk.CTkFrame):
    def __init__(self, master, app, query=""):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app

        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=72, height=32,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=22)

        ctk.CTkLabel(
            self, text="Search Results", font=k.make_font(19, True),
            text_color=k.TEXT,
        ).place(x=100, y=24)

        self.search_entry = ctk.CTkEntry(
            self, width=274, height=38, corner_radius=15, border_width=2,
            border_color=k.BORDER, fg_color=k.SURFACE, text_color=k.TEXT,
            placeholder_text="Type keyword, city, or tag...",
            placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(13),
        )
        self.search_entry.place(x=16, y=66)
        if query:
            self.search_entry.insert(0, query)
        self.search_entry.bind("<Return>", lambda _e: self.run_search())

        ctk.CTkButton(
            self, text="Go", command=self.run_search, width=64, height=38,
            corner_radius=15, fg_color=k.BLUE, hover_color=k.BLUE_DARK,
            text_color=k.WHITE, font=k.make_font(13, True),
        ).place(x=298, y=66)

        self.status_lbl = ctk.CTkLabel(
            self, text="", font=k.make_font(12), text_color=k.GRAY,
        )
        self.status_lbl.place(x=18, y=112)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=474, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=138)
        self.run_search()

        BottomNavBar(self, app, "explore").place(x=0, y=618)

    def run_search(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        q = self.search_entry.get().strip()
        if q == "":
            results = logic.approved_communities()
            self.status_lbl.configure(text=f"Showing all {len(results)} communities")
        else:
            results = logic.search(q)
            self.status_lbl.configure(
                text=f"{len(results)} result(s) for \"{cards.truncate(q, 26)}\""
            )

        if len(results) == 0:
            ctk.CTkLabel(
                self.scroll,
                text="No matching communities found.\nTry another keyword or browse Explore.",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(95, 14))
            ctk.CTkButton(
                self.scroll, text="Open Explore",
                command=lambda: self.app.open_page("explore"),
                width=140, height=36, corner_radius=16, fg_color=k.BLUE,
                hover_color=k.BLUE_DARK, text_color=k.WHITE,
                font=k.make_font(12, True),
            ).pack()
            return

        for comm in results:
            cards.CommunityCard(self.scroll, comm, self.app).pack(
                fill="x", padx=(14, 6), pady=(0, 8)
            )


# ---------- Nearby Radar Page ----------

class NearbyPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.radius_km = 10
        self.selected_category = "All"
        self.home_city = (logic.user_city(app.active_account.id)
                          if app.active_account is not None
                          else locations.DEFAULT_CITY)
        self.selected_city = self.home_city

        illustrations.attach_page_bg(self, variant="nearby")

        # 1. Dynamic Radar Banner (380 x 154)
        self.header_lbl = ctk.CTkLabel(self, text="", width=380, height=154)
        self.header_lbl.place(x=0, y=0)

        # Rounded white sheet overlapping bottom of radar banner
        sheet_bg = ctk.CTkFrame(
            self, width=380, height=484, fg_color=k.WHITE, corner_radius=20
        )
        sheet_bg.place(x=0, y=134)

        # 2. Row 1: City Selector + Home/Reset Button + In-Range Pill
        city_row = ctk.CTkFrame(self, fg_color=k.WHITE, width=352, height=32)
        city_row.place(x=14, y=144)
        city_row.pack_propagate(False)

        ctk.CTkLabel(
            city_row, text="City:", font=k.make_font(12, True), text_color=k.TEXT,
        ).pack(side="left", padx=(2, 6))

        city_names = locations.city_list()
        if self.selected_city not in city_names:
            city_names = [self.selected_city] + city_names

        self.city_menu = ctk.CTkOptionMenu(
            city_row, values=city_names, command=self.pick_city,
            width=144, height=30, corner_radius=14, fg_color=k.BLUE_SOFT,
            button_color=k.BLUE, button_hover_color=k.BLUE_DARK,
            text_color=k.TEXT, dropdown_fg_color=k.WHITE,
            dropdown_text_color=k.TEXT, dropdown_hover_color=k.BLUE_SOFT,
            font=k.make_font(12, True), dropdown_font=k.make_font(12),
        )
        self.city_menu.set(self.selected_city)
        self.city_menu.pack(side="left")

        self.home_btn = ctk.CTkButton(
            city_row, text="My City", command=self.reset_to_home_city,
            width=62, height=28, corner_radius=14, border_spacing=0,
            fg_color=k.SURFACE, hover_color=k.BLUE_SOFT,
            text_color=k.BLUE, font=k.make_font(11, True),
        )
        self.home_btn.pack(side="left", padx=(6, 0))

        self.count_pill = ctk.CTkLabel(
            city_row, text="0 found", height=26, corner_radius=13,
            fg_color=k.BLUE_SOFT, text_color=k.BLUE,
            font=k.make_font(11, True), padx=10,
        )
        self.count_pill.pack(side="right")

        # 3. Row 2: 5 Radius Buttons (border_spacing=0 so "25 km" never clips)
        radius_row = ctk.CTkFrame(self, fg_color=k.WHITE, width=352, height=32)
        radius_row.place(x=14, y=182)
        radius_row.pack_propagate(False)

        self.radius_chips = {}
        radius_options = [1, 2, 5, 10, 25]
        for idx, km in enumerate(radius_options):
            btn = ctk.CTkButton(
                radius_row, text=f"{km} km",
                width=65, height=30, corner_radius=14, border_spacing=0,
                font=k.make_font(11, True),
                command=lambda val=km: self.pick_radius(val),
            )
            pad_right = 6 if idx < len(radius_options) - 1 else 0
            btn.pack(side="left", padx=(0, pad_right))
            self.radius_chips[km] = btn

        # 4. Row 3: Quick Category Filter Chips
        cat_bar = ctk.CTkScrollableFrame(
            self, width=352, height=30, orientation="horizontal",
            fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        cat_bar.place(x=14, y=218)

        self.cat_buttons = {}
        cats = ["All"] + logic.category_list()
        for idx, cat in enumerate(cats):
            lbl = "All Topics" if cat == "All" else cat
            w = max(56, len(lbl) * 7 + 16)
            cbtn = ctk.CTkButton(
                cat_bar, text=lbl, width=w, height=24, corner_radius=12,
                border_spacing=0, font=k.make_font(10, True),
                command=lambda raw=cat: self.pick_category(raw),
            )
            cbtn.pack(side="left", padx=(0, 5))
            self.cat_buttons[cat] = cbtn

        # 5. Scrollable Feed
        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=358, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=258)

        self._refresh_controls()
        self.update_header()
        self.load_nearby()

        BottomNavBar(self, app, "nearby").place(x=0, y=618)

    def _make_radar_banner(self):
        w, h = 380, 154
        img = Image.new("RGBA", (w, h), (37, 99, 235, 255))
        d = ImageDraw.Draw(img)

        # Layered atmospheric blue bands
        d.ellipse([-60, -70, 250, 190], fill=(29, 78, 216, 170))
        d.ellipse([160, -55, 430, 215], fill=(59, 130, 246, 140))

        # Radar center on right
        cx, cy = 304, 68
        # Radar sweep sector
        d.pieslice([cx - 64, cy - 64, cx + 64, cy + 64], start=210, end=285,
                   fill=(16, 185, 129, 75))
        # Concentric radar rings
        for r, alpha in [(22, 110), (42, 85), (62, 65)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r],
                      outline=(255, 255, 255, alpha), width=1)
        # Crosshair lines
        d.line([cx - 64, cy, cx + 64, cy], fill=(255, 255, 255, 45), width=1)
        d.line([cx, cy - 64, cx, cy + 64], fill=(255, 255, 255, 45), width=1)

        # Plot real community distance blips onto the radar
        all_comms = logic.approved_communities()
        for idx, comm in enumerate(all_comms[:10]):
            dist = logic.distance_to(self.selected_city, comm)
            if dist is None:
                continue
            angle = (idx * 1.25) + 0.4
            if dist <= self.radius_km:
                norm = 10 + (dist / max(1.0, float(self.radius_km))) * 22
                dot_color = (52, 211, 153, 255)
            else:
                norm = min(56.0, 36.0 + (dist / 40.0))
                dot_color = (251, 191, 36, 235)
            bx = int(cx + math.cos(angle) * norm)
            by = int(cy + math.sin(angle) * norm)
            d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 255, 255, 130))
            d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=dot_color)

        # Center location pin
        d.polygon([(cx, cy + 12), (cx - 11, cy - 4), (cx + 11, cy - 4)],
                  fill=(249, 115, 22, 255))
        d.ellipse([cx - 12, cy - 17, cx + 12, cy + 5], fill=(251, 146, 60, 255),
                  outline=(255, 255, 255, 240), width=2)
        d.ellipse([cx - 4, cy - 10, cx + 4, cy - 2], fill=(255, 255, 255, 255))

        # Typography
        f_tag = _load_pil_font(10, bold=True)
        f_title = _load_pil_font(22, bold=True)
        f_sub = _load_pil_font(11, bold=False)

        d.text((18, 16), "ACTIFIND RADAR", font=f_tag, fill=(191, 219, 254, 255))
        d.text((18, 34), "Nearby", font=f_title, fill=(255, 255, 255, 255))
        sub_txt = f"Scanning {self.radius_km} km around {self.selected_city}"
        d.text((18, 66), cards.truncate(sub_txt, 34), font=f_sub,
               fill=(219, 234, 254, 255))

        # Mini legend pill on bottom-left of banner
        d.rounded_rectangle([18, 90, 212, 112], radius=11, fill=(30, 64, 175, 190))
        d.ellipse([27, 98, 33, 104], fill=(52, 211, 153, 255))
        d.text((38, 95), "In range", font=f_tag, fill=(255, 255, 255, 240))
        d.ellipse([98, 98, 104, 104], fill=(251, 191, 36, 255))
        d.text((109, 95), "Neighboring city", font=f_tag, fill=(219, 234, 254, 240))

        return img

    def update_header(self):
        img = self._make_radar_banner()
        self._header_ref = ctk.CTkImage(light_image=img, dark_image=img,
                                        size=(380, 154))
        self.header_lbl.configure(image=self._header_ref)

    def _refresh_controls(self):
        for (val, btn) in self.radius_chips.items():
            if val == self.radius_km:
                btn.configure(fg_color=k.BLUE, hover_color=k.BLUE_DARK,
                              text_color=k.WHITE)
            else:
                btn.configure(fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
                              text_color=k.BLUE)

        for (cat, btn) in self.cat_buttons.items():
            if cat == self.selected_category:
                btn.configure(fg_color="#10B981", hover_color="#059669",
                              text_color=k.WHITE)
            else:
                btn.configure(fg_color="#E6F8F3", hover_color=k.BORDER,
                              text_color="#059669")

        if self.selected_city == self.home_city:
            self.home_btn.configure(
                text="Home ✓", fg_color="#E6F8F3", text_color="#059669",
                hover_color="#E6F8F3",
            )
        else:
            self.home_btn.configure(
                text="Reset", fg_color=k.BLUE_SOFT, text_color=k.BLUE,
                hover_color=k.BORDER,
            )

    def pick_city(self, city):
        self.selected_city = city
        self._refresh_controls()
        self.update_header()
        self.load_nearby()

    def reset_to_home_city(self):
        if self.selected_city != self.home_city:
            self.city_menu.set(self.home_city)
            self.pick_city(self.home_city)

    def pick_radius(self, km):
        self.radius_km = km
        self._refresh_controls()
        self.update_header()
        self.load_nearby()

    def pick_category(self, category):
        self.selected_category = category
        self._refresh_controls()
        self.load_nearby()

    def expand_to_25(self):
        self.pick_radius(25)

    def _matches_category(self, comm):
        return self.selected_category == "All" or comm.category == self.selected_category

    def load_nearby(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        raw_pairs = logic.nearby(self.selected_city, self.radius_km)
        pairs = [(d, c) for (d, c) in raw_pairs if self._matches_category(c)]
        self.count_pill.configure(text=f"{len(pairs)} in range")

        inside_ids = [c.id for (_d, c) in pairs]

        # Compute outside communities sorted by distance
        outside_pairs = []
        for comm in logic.approved_communities():
            if comm.id in inside_ids or not self._matches_category(comm):
                continue
            dist = logic.distance_to(self.selected_city, comm)
            if dist is not None:
                outside_pairs.append((dist, comm.name, comm))
        outside_pairs.sort()

        # 1. Radar Summary Card (3 mini stats)
        nearest_txt = "-"
        if len(pairs) > 0:
            nearest_txt = logic.format_distance(pairs[0][0])
        elif len(outside_pairs) > 0:
            nearest_txt = logic.format_distance(outside_pairs[0][0])

        open_spots = 0
        for (_d, c) in pairs:
            open_spots += max(0, c.max_members - logic.member_count(c.id))

        stats_card = ctk.CTkFrame(
            self.scroll, fg_color=k.SURFACE, corner_radius=16,
            border_width=1, border_color=k.BORDER,
        )
        stats_card.pack(fill="x", padx=(14, 6), pady=(2, 10))

        stat_specs = [
            ("IN RANGE", f"{len(pairs)} Club(s)", k.BLUE),
            ("NEAREST", nearest_txt, "#059669"),
            ("OPEN SPOTS", f"{open_spots} Slots", k.TEXT),
        ]
        for idx, (s_lbl, s_val, s_col) in enumerate(stat_specs):
            col = ctk.CTkFrame(stats_card, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True, pady=8)
            ctk.CTkLabel(
                col, text=s_lbl, font=k.make_font(9, True), text_color=k.GRAY,
            ).pack()
            ctk.CTkLabel(
                col, text=s_val, font=k.make_font(12, True), text_color=s_col,
            ).pack()
            if idx < 2:
                ctk.CTkFrame(
                    stats_card, width=1, height=26, fg_color=k.DIVIDER
                ).pack(side="left")

        # 2. Within Radius Section
        if len(pairs) > 0:
            ctk.CTkLabel(
                self.scroll,
                text=f"Within {self.radius_km} km of {self.selected_city}",
                font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
            ).pack(anchor="w", padx=(16, 8), pady=(0, 6))

            for (dist, comm) in pairs:
                cards.CommunityCard(
                    self.scroll, comm, self.app,
                    extra_text=logic.format_distance(dist),
                ).pack(fill="x", padx=(14, 6), pady=(0, 8))
        else:
            empty_box = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            empty_box.pack(fill="x", padx=(14, 6), pady=(0, 10))

            cat_note = (f" ({self.selected_category})"
                        if self.selected_category != "All" else "")
            ctk.CTkLabel(
                empty_box,
                text=f"No communities{cat_note} within {self.radius_km} km of {self.selected_city}.",
                font=k.make_font(12, True), text_color=k.TEXT,
                wraplength=310, justify="center",
            ).pack(padx=14, pady=(12, 2))
            ctk.CTkLabel(
                empty_box,
                text="Expand the radar range, jump to a neighboring city, or start a new club!",
                font=k.make_font(11), text_color=k.GRAY,
                wraplength=310, justify="center",
            ).pack(padx=14, pady=(0, 10))

            btn_row = ctk.CTkFrame(empty_box, fg_color="transparent")
            btn_row.pack(pady=(0, 12))
            if self.radius_km < 25:
                ctk.CTkButton(
                    btn_row, text="Expand to 25 km",
                    command=self.expand_to_25,
                    width=136, height=32, corner_radius=14, fg_color=k.BLUE,
                    hover_color=k.BLUE_DARK, text_color=k.WHITE,
                    font=k.make_font(11, True),
                ).pack(side="left", padx=4)
            ctk.CTkButton(
                btn_row, text="+ Start Community",
                command=lambda: self.app.open_page("create"),
                width=136, height=32, corner_radius=14, fg_color="#10B981",
                hover_color="#059669", text_color=k.WHITE,
                font=k.make_font(11, True),
            ).pack(side="left", padx=4)

        # 3. Neighboring City Quick-Jump Hubs
        city_hubs = {}
        for comm in logic.approved_communities():
            if comm.city == self.selected_city:
                continue
            dist = logic.distance_to(self.selected_city, comm)
            if dist is None:
                continue
            if comm.city not in city_hubs:
                city_hubs[comm.city] = [dist, 0]
            city_hubs[comm.city][1] += 1

        sorted_hubs = sorted(
            [(info[0], cname, info[1]) for (cname, info) in city_hubs.items()]
        )
        if len(sorted_hubs) > 0:
            ctk.CTkLabel(
                self.scroll,
                text="Jump to Neighboring Cities",
                font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
            ).pack(anchor="w", padx=(16, 8), pady=(4, 2))
            ctk.CTkLabel(
                self.scroll,
                text="Tap a city to center the radar there",
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
            ).pack(anchor="w", padx=(16, 8), pady=(0, 6))

            hub_scroll = ctk.CTkScrollableFrame(
                self.scroll, width=342, height=64, orientation="horizontal",
                fg_color=k.WHITE, corner_radius=0,
                scrollbar_button_color=k.BORDER,
                scrollbar_button_hover_color=k.BLUE_LIGHT,
            )
            hub_scroll.pack(fill="x", padx=(14, 6), pady=(0, 8))

            for (cdist, cname, cnt) in sorted_hubs[:6]:
                hub_btn = ctk.CTkButton(
                    hub_scroll,
                    text=f"{cname}\n{logic.format_distance(cdist)} • {cnt} club",
                    width=126, height=52, corner_radius=14,
                    fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
                    text_color=k.TEXT, font=k.make_font(11, True),
                    command=lambda target=cname: self._jump_city(target),
                )
                hub_btn.pack(side="left", padx=(0, 6))

        # 4. Nearest Communities Outside Radius
        if len(outside_pairs) > 0:
            ctk.CTkLabel(
                self.scroll,
                text=f"Nearest Outside {self.radius_km} km",
                font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
            ).pack(anchor="w", padx=(16, 8), pady=(4, 1))
            ctk.CTkLabel(
                self.scroll,
                text="Active communities in neighboring cities",
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
            ).pack(anchor="w", padx=(16, 8), pady=(0, 6))

            for (dist, _name, comm) in outside_pairs[:5]:
                cards.CommunityCard(
                    self.scroll, comm, self.app,
                    extra_text=f"{comm.city} • {logic.format_distance(dist)}",
                ).pack(fill="x", padx=(14, 6), pady=(0, 8))

        ctk.CTkFrame(self.scroll, fg_color="transparent", height=10).pack()

    def _jump_city(self, city_name):
        self.city_menu.set(city_name)
        self.pick_city(city_name)


# ---------- Detail Page ----------

class DetailPage(ctk.CTkFrame):
    def __init__(self, master, app, community_id):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.community_id = community_id
        self.comm = storage.find_community_by_id(community_id)
        self.active_tab = "Info"
        self.join_box_open = False

        illustrations.attach_page_bg(self, variant="detail")

        if self.comm is None:
            ctk.CTkLabel(
                self, text="Community not found.", font=k.make_font(15, True),
                text_color=k.TEXT,
            ).place(x=190, y=280, anchor="center")
            ctk.CTkButton(
                self, text="Back to Explore",
                command=lambda: app.open_page("explore"),
                width=150, height=38, corner_radius=16, fg_color=k.BLUE,
                text_color=k.WHITE, font=k.make_font(13, True),
            ).place(x=190, y=325, anchor="center")
            BottomNavBar(self, app, "explore").place(x=0, y=618)
            return

        # 1. Top Banner (380 x 195)
        raw_banner = illustrations.make_detail_banner(self.comm).convert("RGBA").resize(
            (380, 195), Image.LANCZOS
        )
        self._banner_ref = ctk.CTkImage(
            light_image=raw_banner, dark_image=raw_banner, size=(380, 195)
        )
        ctk.CTkLabel(
            self, image=self._banner_ref, text="", width=380, height=195
        ).place(x=0, y=0)

        # Seamlessly blended Back & Favorite round buttons cropped directly from banner
        self.back_lbl = make_blended_banner_button(
            self, raw_banner, 14, 14, "back", app.go_back, size=40
        )
        self.back_lbl.place(x=14, y=14)

        self.heart_lbl = make_blended_banner_button(
            self, raw_banner, 326, 14, "heart", self.toggle_wishlist, size=40
        )
        self.heart_lbl.place(x=326, y=14)
        self.refresh_heart()

        # 2. Rounded White Content Sheet overlapping bottom of banner
        sheet = ctk.CTkFrame(
            self, width=380, height=442, fg_color=k.WHITE, corner_radius=22
        )
        sheet.place(x=0, y=170)
        sheet.pack_propagate(False)

        # Title + Verified Checkmark
        title_row = ctk.CTkFrame(sheet, fg_color="transparent")
        title_row.pack(fill="x", padx=18, pady=(16, 2))
        ctk.CTkLabel(
            title_row, text=self.comm.name, font=k.make_font(19, True),
            text_color=k.TEXT, wraplength=305, justify="left", anchor="w",
        ).pack(side="left")

        if self.comm.status == "approved":
            v_img = illustrations.make_verified_badge()
            self._v_ref = ctk.CTkImage(light_image=v_img, dark_image=v_img, size=(20, 20))
            ctk.CTkLabel(title_row, image=self._v_ref, text="").pack(
                side="left", padx=(6, 0)
            )

        # Subtitle metadata line: Category • City • Level • Min Age
        meta_line = (
            f"{self.comm.category}  •  {self.comm.city}  •  "
            f"{self.comm.level}  •  {self.comm.min_age}+ yrs"
        )
        ctk.CTkLabel(
            sheet, text=meta_line, font=k.make_font(12),
            text_color=k.GRAY, anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 8))

        # Member capacity progress bar + right-aligned count
        cap_row = ctk.CTkFrame(sheet, fg_color="transparent")
        cap_row.pack(fill="x", padx=18, pady=(0, 12))

        members = logic.member_count(self.comm.id)
        ratio = 0.0
        if self.comm.max_members > 0:
            ratio = min(1.0, max(0.03, members / float(self.comm.max_members)))

        self.prog_bar = ctk.CTkProgressBar(
            cap_row, width=210, height=8, corner_radius=4,
            fg_color="#EEF2F6", progress_color="#10B981",
        )
        self.prog_bar.set(ratio)
        self.prog_bar.pack(side="left")

        self.member_count_lbl = ctk.CTkLabel(
            cap_row, text=f"{members}/{self.comm.max_members} members",
            font=k.make_font(11, True), text_color=k.BLUE,
        )
        self.member_count_lbl.pack(side="right")

        # 5 Pill Tabs: Info | Schedule | News | Photos | Chat
        tab_row = ctk.CTkFrame(sheet, fg_color="transparent")
        tab_row.pack(fill="x", padx=16, pady=(0, 8))

        self.tab_buttons = {}
        tab_specs = [
            ("Info", 52),
            ("Schedule", 76),
            ("News", 60),
            ("Photos", 66),
            ("Chat", 56),
        ]
        for (t_name, t_w) in tab_specs:
            btn = ctk.CTkButton(
                tab_row, text=t_name, width=t_w, height=30, corner_radius=15,
                font=k.make_font(11, True),
                command=lambda name=t_name: self.switch_tab(name),
            )
            btn.pack(side="left", padx=(0, 5))
            self.tab_buttons[t_name] = btn

        # Scrollable Tab Content Area
        self.scroll = ctk.CTkScrollableFrame(
            sheet, width=364, height=292, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.pack(fill="both", expand=True)

        # 3. Clean Sticky Bottom Action Bar
        self.bottom_bar = ctk.CTkFrame(
            self, width=380, height=70, fg_color=k.WHITE, corner_radius=0
        )
        self.bottom_bar.place(x=0, y=610)
        self.bottom_bar.pack_propagate(False)

        ctk.CTkFrame(
            self.bottom_bar, width=380, height=1, fg_color=k.DIVIDER, corner_radius=0
        ).place(x=0, y=0)

        self.action_box = ctk.CTkFrame(
            self.bottom_bar, fg_color=k.WHITE, width=344, height=44
        )
        self.action_box.place(x=18, y=13)
        self.action_box.pack_propagate(False)

        self.render_actions()
        self.switch_tab("Info")

    def refresh_member_bar(self):
        members = logic.member_count(self.comm.id)
        ratio = 0.0
        if self.comm.max_members > 0:
            ratio = min(1.0, max(0.03, members / float(self.comm.max_members)))
        self.prog_bar.set(ratio)
        self.member_count_lbl.configure(
            text=f"{members}/{self.comm.max_members} members"
        )

    # ---------- Heart / Wishlist ----------

    def refresh_heart(self):
        saved = False
        if self.app.active_account is not None and self.comm is not None:
            saved = self.comm.id in storage.read_wishlist(self.app.active_account.id)
        kind = "heart_filled" if saved else "heart"
        composited = _composite_round_icon(self.heart_lbl._bg_patch, kind, size=40)
        photo = ctk.CTkImage(light_image=composited, dark_image=composited, size=(40, 40))
        self.heart_lbl.configure(image=photo)
        self.heart_lbl._photo_ref = photo

    def toggle_wishlist(self):
        if self.app.active_account is None or self.comm is None:
            return
        account_id = self.app.active_account.id
        if self.comm.id in storage.read_wishlist(account_id):
            storage.remove_wishlist(account_id, self.comm.id)
        else:
            storage.add_wishlist(account_id, self.comm.id)
        self.refresh_heart()

    # ---------- Tabs ----------

    def switch_tab(self, tab_name):
        self.active_tab = tab_name
        for (name, btn) in self.tab_buttons.items():
            if name == tab_name:
                btn.configure(
                    fg_color=k.BLUE, hover_color=k.BLUE_DARK, text_color=k.WHITE
                )
            else:
                btn.configure(
                    fg_color=k.BLUE_SOFT, hover_color=k.BORDER, text_color=k.BLUE
                )

        for child in self.scroll.winfo_children():
            child.destroy()

        if self.join_box_open:
            self.render_join_form_card()

        if tab_name == "Info":
            self.render_info_tab()
        elif tab_name == "Schedule":
            self.render_schedule_tab()
        elif tab_name == "News":
            self.render_news_tab()
        elif tab_name == "Photos":
            self.render_photos_tab()
        elif tab_name == "Chat":
            self.render_chat_tab()

    def render_join_form_card(self):
        form_card = ctk.CTkFrame(
            self.scroll, fg_color=k.BLUE_SOFT, corner_radius=16,
            border_width=1, border_color=k.BLUE,
        )
        form_card.pack(fill="x", padx=(16, 8), pady=(4, 10))

        top = ctk.CTkFrame(form_card, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(10, 4))
        ctk.CTkLabel(
            top, text=f"Join {self.comm.name}", font=k.make_font(13, True),
            text_color=k.TEXT,
        ).pack(side="left")
        ctk.CTkButton(
            top, text="✕", width=26, height=24, corner_radius=12,
            fg_color="transparent", hover_color=k.BORDER, text_color=k.GRAY,
            command=self.close_join_box,
        ).pack(side="right")

        self.join_status_lbl = ctk.CTkLabel(
            form_card, text="", font=k.make_font(11, True),
            text_color=k.RED_DARK, wraplength=316, justify="left", anchor="w",
        )
        self.join_status_lbl.pack(anchor="w", padx=14)

        # Option A: Request approval from organizer
        ctk.CTkLabel(
            form_card, text="1. Send Join Request (Organizer Approval)",
            font=k.make_font(11, True), text_color=k.GRAY, anchor="w",
        ).pack(anchor="w", padx=14, pady=(2, 3))

        self.reason_entry = ctk.CTkEntry(
            form_card, height=34, corner_radius=12, fg_color=k.WHITE,
            border_color=k.BORDER, text_color=k.TEXT,
            placeholder_text="Short note / reason to join...",
            font=k.make_font(12),
        )
        self.reason_entry.pack(fill="x", padx=14, pady=(0, 6))

        ctk.CTkButton(
            form_card, text="Submit Join Request", height=32, corner_radius=12,
            fg_color=k.BLUE, hover_color=k.BLUE_DARK, text_color=k.WHITE,
            font=k.make_font(12, True), command=self.submit_join_request,
        ).pack(fill="x", padx=14, pady=(0, 10))

        # Option B: Redeem member invite code
        ctk.CTkLabel(
            form_card, text="2. Or Redeem Member Code (Instant Join)",
            font=k.make_font(11, True), text_color=k.GRAY, anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 3))

        code_row = ctk.CTkFrame(form_card, fg_color="transparent")
        code_row.pack(fill="x", padx=14, pady=(0, 12))

        self.code_entry = ctk.CTkEntry(
            code_row, height=34, corner_radius=12, fg_color=k.WHITE,
            border_color=k.BORDER, text_color=k.TEXT,
            placeholder_text="Enter member code...",
            font=k.make_font(12),
        )
        self.code_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        ctk.CTkButton(
            code_row, text="Redeem", width=82, height=34, corner_radius=12,
            fg_color="#10B981", hover_color="#059669", text_color=k.WHITE,
            font=k.make_font(12, True), command=self.submit_member_code,
        ).pack(side="right")

    def render_info_tab(self):
        about_card = ctk.CTkFrame(
            self.scroll, fg_color=k.SURFACE, corner_radius=16,
            border_width=1, border_color=k.BORDER,
        )
        about_card.pack(fill="x", padx=(16, 8), pady=(4, 10))
        ctk.CTkLabel(
            about_card, text="About Community", font=k.make_font(13, True),
            text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(
            about_card, text=self.comm.description, font=k.make_font(12),
            text_color=k.GRAY, wraplength=316, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 12))

        owner = storage.find_account_by_id(self.comm.owner_id)
        owner_name = owner.full_name if owner is not None else self.comm.owner_id

        loc_card = ctk.CTkFrame(
            self.scroll, fg_color=k.SURFACE, corner_radius=16,
            border_width=1, border_color=k.BORDER,
        )
        loc_card.pack(fill="x", padx=(16, 8), pady=(0, 10))
        ctk.CTkLabel(
            loc_card, text=f"📍  City & Activity: {self.comm.city} ({self.comm.activity})",
            font=k.make_font(12, True), text_color=k.TEXT,
            wraplength=316, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(
            loc_card, text=f"🗓  Routine Schedule: {self.comm.routine_schedule}",
            font=k.make_font(12), text_color=k.GRAY,
            wraplength=316, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 4))
        ctk.CTkLabel(
            loc_card, text=f"👤  Organizer: {owner_name}",
            font=k.make_font(12), text_color=k.GRAY,
            wraplength=316, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 12))

        guide_card = ctk.CTkFrame(
            self.scroll, fg_color=k.BLUE_SOFT, corner_radius=16,
            border_width=1, border_color=k.BORDER,
        )
        guide_card.pack(fill="x", padx=(16, 8), pady=(0, 14))
        ctk.CTkLabel(
            guide_card, text="✨  What to Expect", font=k.make_font(12, True),
            text_color=k.BLUE, anchor="w",
        ).pack(anchor="w", padx=14, pady=(10, 3))
        ctk.CTkLabel(
            guide_card,
            text=f"Open to {self.comm.level.lower()} participants (ages {self.comm.min_age}+) in {self.comm.city}. "
                 "Check the Schedule, News, and Photos tabs above for upcoming sessions and recent updates!",
            font=k.make_font(12), text_color=k.GRAY,
            wraplength=316, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 10))

    def render_schedule_tab(self):
        sessions = storage.read_schedules(self.comm.id)
        ctk.CTkLabel(
            self.scroll,
            text=f"Community Schedule ({len(sessions)} Session(s))",
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=(16, 8), pady=(4, 8))

        if len(sessions) == 0:
            empty = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            empty.pack(fill="x", padx=(16, 8), pady=(0, 10))
            msg = "No dated sessions posted yet."
            if self.comm.routine_schedule != "-":
                msg += f"\nRoutine schedule: {self.comm.routine_schedule}"
            ctk.CTkLabel(
                empty, text=msg, font=k.make_font(12), text_color=k.GRAY,
                wraplength=316, justify="center",
            ).pack(padx=14, pady=22)
            return

        user = self.app.active_account
        for s in sessions:
            card = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            card.pack(fill="x", padx=(16, 8), pady=(0, 8))

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(10, 4))
            day_lbl = logic.short_day(s["date"])
            date_badge = f"{day_lbl}, {s['date']}" if day_lbl != "-" else s["date"]
            ctk.CTkLabel(
                top, text=date_badge, height=22, corner_radius=10,
                fg_color=k.BLUE_SOFT, text_color=k.BLUE,
                font=k.make_font(10, True), padx=8,
            ).pack(side="left")

            ctk.CTkLabel(
                card, text=s["title"], font=k.make_font(13, True),
                text_color=k.TEXT, wraplength=316, justify="left", anchor="w",
            ).pack(anchor="w", padx=12, pady=(2, 2))
            ctk.CTkLabel(
                card, text=f"🕒 {s['time']}   •   📍 {s['place']}",
                font=k.make_font(11), text_color=k.GRAY,
                wraplength=316, justify="left", anchor="w",
            ).pack(anchor="w", padx=12, pady=(0, 8))

            if user is not None:
                sid = s["id"]
                is_going = storage.has_reminder(user.id, sid)
                ctk.CTkButton(
                    card,
                    text=("✓ Reminder Set" if is_going else "Set Session Reminder"),
                    width=155, height=28, corner_radius=12,
                    fg_color=("#10B981" if is_going else k.BLUE),
                    hover_color=("#059669" if is_going else k.BLUE_DARK),
                    text_color=k.WHITE, font=k.make_font(11, True),
                    command=lambda item_id=sid: self._toggle_reminder(item_id),
                ).pack(anchor="w", padx=12, pady=(0, 10))

    def _toggle_reminder(self, schedule_id):
        user = self.app.active_account
        if user is None:
            return
        if storage.has_reminder(user.id, schedule_id):
            storage.remove_reminder(user.id, schedule_id)
        else:
            storage.add_reminder(user.id, schedule_id, self.comm.id)
        self.switch_tab("Schedule")

    def render_news_tab(self):
        news_list = storage.read_announcements(self.comm.id)
        ctk.CTkLabel(
            self.scroll,
            text=f"Announcements & Updates ({len(news_list)})",
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=(16, 8), pady=(4, 8))

        if len(news_list) == 0:
            empty = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            empty.pack(fill="x", padx=(16, 8), pady=(0, 10))
            ctk.CTkLabel(
                empty, text="No announcements posted yet.",
                font=k.make_font(12), text_color=k.GRAY,
            ).pack(padx=14, pady=22)
            return

        for n in news_list:
            card = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            card.pack(fill="x", padx=(16, 8), pady=(0, 8))

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(10, 4))
            ctk.CTkLabel(
                top, text="ANNOUNCEMENT", height=20, corner_radius=10,
                fg_color=k.BLUE_SOFT, text_color=k.BLUE,
                font=k.make_font(10, True), padx=8,
            ).pack(side="left")
            ctk.CTkLabel(
                top, text=n["created_at"], font=k.make_font(10), text_color=k.GRAY,
            ).pack(side="right")

            ctk.CTkLabel(
                card, text=n["content"], font=k.make_font(12),
                text_color=k.TEXT, wraplength=316, justify="left", anchor="w",
            ).pack(anchor="w", padx=12, pady=(2, 10))

    def _make_illustrated_photo(self, index):
        w, h = 328, 128
        palettes = [
            ((219, 234, 254), (147, 197, 253), (37, 99, 235)),
            ((209, 250, 229), (110, 231, 183), (5, 150, 105)),
            ((254, 243, 199), (252, 211, 77), (180, 83, 9)),
            ((237, 233, 254), (196, 181, 253), (109, 40, 217)),
        ]
        bg1, bg2, accent = palettes[index % len(palettes)]
        img = Image.new("RGBA", (w, h), bg1 + (255,))
        d = ImageDraw.Draw(img)
        d.ellipse([w - 130, -30, w + 30, 130], fill=bg2 + (190,))
        d.ellipse([-40, 50, 120, 170], fill=bg2 + (150,))
        d.rounded_rectangle([12, 12, w - 12, h - 12], radius=14, outline=accent + (90,), width=2)

        tile = illustrations.make_category_tile(self.comm.category, 56).convert("RGBA")
        img.alpha_composite(tile, (24, 36))

        d.rounded_rectangle([96, 28, w - 24, 52], radius=8, fill=(255, 255, 255, 220))
        d.rounded_rectangle([96, 60, w - 58, 78], radius=7, fill=(255, 255, 255, 180))
        d.rounded_rectangle([96, 86, 190, 104], radius=7, fill=accent + (220,))
        return img

    def render_photos_tab(self):
        photos = storage.read_photos(self.comm.id)
        ctk.CTkLabel(
            self.scroll,
            text=f"Community Gallery ({len(photos)} Photo(s))",
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=(16, 8), pady=(4, 8))

        if len(photos) == 0:
            empty = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            empty.pack(fill="x", padx=(16, 8), pady=(0, 10))
            ctk.CTkLabel(
                empty, text="No photos shared in this gallery yet.",
                font=k.make_font(12), text_color=k.GRAY,
            ).pack(padx=14, pady=22)
            return

        self._photo_tab_refs = []
        for idx, p in enumerate(photos):
            card = ctk.CTkFrame(
                self.scroll, fg_color=k.SURFACE, corner_radius=16,
                border_width=1, border_color=k.BORDER,
            )
            card.pack(fill="x", padx=(16, 8), pady=(0, 10))

            g_img = None
            img_path = p["image_path"]
            if img_path != "-" and os.path.isfile(img_path):
                try:
                    g_img = Image.open(img_path).convert("RGBA").resize(
                        (328, 128), Image.LANCZOS
                    )
                except OSError:
                    g_img = None

            if g_img is None:
                g_img = self._make_illustrated_photo(idx)

            ref = ctk.CTkImage(light_image=g_img, dark_image=g_img, size=(328, 128))
            self._photo_tab_refs.append(ref)
            ctk.CTkLabel(card, image=ref, text="").pack(padx=6, pady=(6, 6))

            ctk.CTkLabel(
                card, text=p["title"], font=k.make_font(12, True),
                text_color=k.TEXT, wraplength=316, justify="left", anchor="w",
            ).pack(anchor="w", padx=12, pady=(0, 2))

            meta = p["created_at"]
            if p["caption"] != "-":
                meta = f"{p['caption']}  •  {p['created_at']}"
            ctk.CTkLabel(
                card, text=meta, font=k.make_font(11),
                text_color=k.GRAY, wraplength=316, justify="left", anchor="w",
            ).pack(anchor="w", padx=12, pady=(0, 10))

    def render_chat_tab(self):
        user = self.app.active_account
        status = membership.user_status(user.id, self.comm.id) if user is not None else "none"
        is_member = status in ("member", "owner")

        if not is_member:
            box = ctk.CTkFrame(
                self.scroll, fg_color=k.WHITE, corner_radius=18,
                border_width=1, border_color=k.BORDER,
            )
            box.pack(fill="x", padx=(16, 8), pady=(10, 12))
            ctk.CTkLabel(
                box, text="Members-Only Chat", font=k.make_font(15, True),
                text_color=k.TEXT,
            ).pack(pady=(22, 6))
            ctk.CTkLabel(
                box,
                text="Join this community to chat with members,\ncoordinate meetups, and ask questions!",
                font=k.make_font(12), text_color=k.GRAY, justify="center",
            ).pack(padx=16, pady=(0, 22))
            return

        box = ctk.CTkFrame(
            self.scroll, fg_color=k.SURFACE, corner_radius=16,
            border_width=1, border_color=k.BORDER,
        )
        box.pack(fill="x", padx=(16, 8), pady=(6, 10))
        ctk.CTkLabel(
            box, text=f"💬  {self.comm.name} Lounge", font=k.make_font(13, True),
            text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=14, pady=(12, 4))
        ctk.CTkLabel(
            box,
            text="You are an active member! Open the live chat room to coordinate upcoming sessions with the group.",
            font=k.make_font(12), text_color=k.GRAY,
            wraplength=316, justify="left", anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 10))
        ctk.CTkButton(
            box, text="Open Group Chat",
            command=lambda: self.app.open_page("chat", community_id=self.comm.id),
            height=36, corner_radius=14, fg_color=k.BLUE,
            hover_color=k.BLUE_DARK, text_color=k.WHITE,
            font=k.make_font(12, True),
        ).pack(fill="x", padx=14, pady=(0, 12))

    # ---------- Membership & Sticky Bottom Action Bar ----------

    def render_actions(self):
        for child in self.action_box.winfo_children():
            child.destroy()

        user = self.app.active_account
        if user is None:
            ctk.CTkButton(
                self.action_box, text="Sign In to Join",
                command=lambda: self.app.open_page("login"),
                width=344, height=44, corner_radius=16,
                fg_color=k.BLUE, hover_color=k.BLUE_DARK,
                bg_color=k.WHITE, text_color=k.WHITE,
                font=k.make_font(14, True),
            ).pack(fill="both", expand=True)
            return

        status = membership.user_status(user.id, self.comm.id)

        if status == "owner":
            ctk.CTkButton(
                self.action_box, text="Manage Community",
                command=lambda: self.app.open_page("manage_community", community_id=self.comm.id),
                width=344, height=44, corner_radius=16,
                fg_color=k.BLUE, hover_color=k.BLUE_DARK,
                bg_color=k.WHITE, text_color=k.WHITE,
                font=k.make_font(14, True),
            ).pack(fill="both", expand=True)
        elif status == "member":
            ctk.CTkButton(
                self.action_box, text="Leave Community",
                command=self.leave_comm,
                width=344, height=44, corner_radius=16,
                fg_color="#FEE2E2", hover_color="#FECACA",
                bg_color=k.WHITE, text_color=k.RED_DARK,
                font=k.make_font(14, True),
            ).pack(fill="both", expand=True)
        elif status == "pending":
            ctk.CTkButton(
                self.action_box, text="Request Pending Approval",
                state="disabled", width=344, height=44, corner_radius=16,
                fg_color=k.SURFACE, bg_color=k.WHITE, text_color=k.GRAY,
                font=k.make_font(14, True),
            ).pack(fill="both", expand=True)
        else:
            members = logic.member_count(self.comm.id)
            full = members >= self.comm.max_members
            btn_text = "Community Full" if full else "Join Community"
            ctk.CTkButton(
                self.action_box, text=btn_text,
                command=self.open_join_box,
                state=("disabled" if full else "normal"),
                width=344, height=44, corner_radius=16,
                fg_color=(k.GRAY_LIGHT if full else k.BLUE),
                hover_color=k.BLUE_DARK, bg_color=k.WHITE,
                text_color=k.WHITE, font=k.make_font(14, True),
            ).pack(fill="both", expand=True)

    def open_join_box(self):
        self.join_box_open = True
        self.switch_tab(self.active_tab)

    def close_join_box(self):
        self.join_box_open = False
        self.switch_tab(self.active_tab)

    def submit_join_request(self):
        user = self.app.active_account
        if user is None or self.comm is None:
            return
        reason = self.reason_entry.get().strip()
        if reason == "":
            reason = "Interested in joining community activities."

        req_id = storage.add_request(user.id, self.comm.id, "new", reason, "pending")
        if req_id is not None:
            storage.add_notification(
                self.comm.owner_id,
                "request",
                f"{user.full_name} requested to join {self.comm.name}.",
                self.comm.id,
            )
            self.join_box_open = False
            self.render_actions()
            self.switch_tab(self.active_tab)
        else:
            self.join_status_lbl.configure(text="Could not submit join request.")

    def submit_member_code(self):
        user = self.app.active_account
        if user is None or self.comm is None:
            return
        code = self.code_entry.get().strip()
        if code == "":
            self.join_status_lbl.configure(text="Please enter a member code first.")
            return

        record = storage.find_code(code)
        if record is None or record["community_id"] != self.comm.id or record["used_by"] != "-":
            self.join_status_lbl.configure(text="Invalid or already used member code.")
            return

        if storage.use_code(code, user.id):
            storage.add_notification(
                self.comm.owner_id,
                "status",
                f"{user.full_name} joined {self.comm.name} with a member code.",
                self.comm.id,
            )
            self.join_box_open = False
            self.refresh_member_bar()
            self.render_actions()
            self.switch_tab(self.active_tab)
        else:
            self.join_status_lbl.configure(text="Failed to redeem code.")

    def leave_comm(self):
        user = self.app.active_account
        if user is None or self.comm is None:
            return
        all_items = storage.read_table("members.txt")
        changed = False
        for item in all_items:
            if item["community_id"] == self.comm.id and item["used_by"] == user.id:
                item["used_by"] = "-"
                changed = True
        if changed:
            storage.save_table("members.txt", all_items)
        self.refresh_member_bar()
        self.render_actions()
        self.switch_tab(self.active_tab)


# ---------- Wishlist Page ----------

class WishlistPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app

        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=72, height=32,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=22)

        ctk.CTkLabel(
            self, text="Saved Communities", font=k.make_font(19, True),
            text_color=k.TEXT,
        ).place(x=100, y=24)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=540, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=70)
        self.load_saved()

        BottomNavBar(self, app, "home").place(x=0, y=618)

    def load_saved(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        user = self.app.active_account
        saved_items = []
        if user is not None:
            for cid in storage.read_wishlist(user.id):
                comm = storage.find_community_by_id(cid)
                if comm is not None:
                    saved_items.append(comm)

        if len(saved_items) == 0:
            ctk.CTkLabel(
                self.scroll,
                text="No saved communities yet.\nTap the heart icon on any community to bookmark it!",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(110, 14))
            ctk.CTkButton(
                self.scroll, text="Discover Communities",
                command=lambda: self.app.open_page("explore"),
                width=170, height=38, corner_radius=16, fg_color=k.BLUE,
                hover_color=k.BLUE_DARK, text_color=k.WHITE,
                font=k.make_font(12, True),
            ).pack()
            return

        for comm in saved_items:
            cards.CommunityCard(self.scroll, comm, self.app).pack(
                fill="x", padx=(14, 6), pady=(0, 8)
            )