# pages_b.py - Naren's pages: Home, Explore, Search, Nearby, Detail, and Wishlist
import customtkinter as ctk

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


# Reusable white round icon button overlaid on the Detail banner
def make_overlay_button(parent, kind, command, bg_color=k.BLUE):
    img = illustrations.make_round_button(kind)
    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(38, 38))
    btn = ctk.CTkButton(
        parent, image=photo, text="", command=command, width=38, height=38,
        corner_radius=19, border_spacing=0, fg_color="transparent",
        bg_color=bg_color, hover=False,
    )
    btn._photo_ref = photo
    return btn


# Reusable chip that passes its own label back to a callback
class ChoiceChip(k.Chip):
    def __init__(self, parent, label, on_pick, active=False, width=None):
        self.label = label
        self.on_pick = on_pick
        super().__init__(parent, label, self._clicked, active=active, width=width)

    def _clicked(self):
        self.on_pick(self.label)


# ---------- Home Page ----------

class CategoryShortcut(ctk.CTkFrame):
    def __init__(self, parent, category, on_click):
        super().__init__(parent, fg_color="transparent", width=62, height=74)
        self.pack_propagate(False)
        self.category = category
        self.on_click = on_click

        tile = illustrations.make_category_tile(category, 46)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile, size=(46, 46))
        ctk.CTkButton(
            self, image=self._tile_ref, text="", command=self._pressed,
            width=48, height=48, corner_radius=14, border_spacing=0,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
        ).pack()
        ctk.CTkLabel(
            self, text=cards.truncate(category, 9), font=k.make_font(11, True),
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

        self.banner_btn = ctk.CTkButton(
            self.banner_box, text="", command=self.on_banner_click,
            width=342, height=122, corner_radius=0, border_spacing=0,
            fg_color="transparent", hover=False,
        )
        self.banner_btn.place(x=0, y=0)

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
        cat_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        cat_row.pack(fill="x", padx=(14, 8), pady=(4, 14))
        quick_cats = ["Sports", "Technology", "Arts", "Music", "Culture"]
        for cat in quick_cats:
            CategoryShortcut(cat_row, cat, self.open_category).pack(
                side="left", padx=3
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
        self.banner_btn.configure(image=self._banner_ref)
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

        ctk.CTkLabel(
            self, text="Explore", font=k.make_font(23, semi=True),
            text_color=k.TEXT,
        ).place(x=18, y=32, anchor="w")

        self.count_pill = ctk.CTkLabel(
            self, text="", height=24, corner_radius=12, fg_color=k.BLUE_SOFT,
            text_color=k.BLUE, font=k.make_font(11, True), padx=10,
        )
        self.count_pill.place(x=362, y=32, anchor="e")

        # Search bar
        self.search_entry = ctk.CTkEntry(
            self, width=272, height=38, corner_radius=15, border_width=2,
            border_color=k.BORDER, fg_color=k.SURFACE, text_color=k.TEXT,
            placeholder_text="Search name, city, or activity...",
            placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(13),
        )
        self.search_entry.place(x=18, y=56)
        self.search_entry.bind("<Return>", self.on_search_enter)
        ctk.CTkButton(
            self, text="Go", command=self.do_search, width=64, height=38,
            corner_radius=15, fg_color=k.BLUE, hover_color=k.BLUE_DARK,
            text_color=k.WHITE, font=k.make_font(13, True),
        ).place(x=298, y=56)

        # Horizontal scrollable category chips
        cat_scroll = ctk.CTkScrollableFrame(
            self, width=344, height=40, orientation="horizontal",
            fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.WHITE,
            scrollbar_button_hover_color=k.BORDER,
        )
        cat_scroll.place(x=14, y=102)

        self.cat_chips = {}
        cats = ["All"] + logic.category_list()
        for cat in cats:
            chip = ChoiceChip(
                cat_scroll, cat, self.pick_category,
                active=(cat == self.selected_category),
            )
            chip.pack(side="left", padx=(0, 6))
            self.cat_chips[cat] = chip

        # Level filter + Sort dropdown row
        filter_row = ctk.CTkFrame(self, fg_color="transparent", width=346, height=34)
        filter_row.place(x=18, y=156)
        filter_row.pack_propagate(False)

        self.level_chips = {}
        for lvl in ["All Levels", "Beginner", "Intermediate"]:
            short = "All" if lvl == "All Levels" else lvl
            chip = ChoiceChip(
                filter_row, short,
                lambda _lbl, full=lvl: self.pick_level(full),
                active=(lvl == self.selected_level),
                width=48 if short == "All" else (78 if short == "Beginner" else 98),
            )
            chip.pack(side="left", padx=(0, 5))
            self.level_chips[lvl] = chip

        self.sort_menu = ctk.CTkOptionMenu(
            filter_row, values=["Popular", "A–Z", "Open Spots"],
            command=self.pick_sort, width=102, height=30, corner_radius=14,
            fg_color=k.SURFACE, button_color=k.BLUE_SOFT,
            button_hover_color=k.BORDER, text_color=k.TEXT,
            dropdown_fg_color=k.WHITE, dropdown_text_color=k.TEXT,
            dropdown_hover_color=k.BLUE_SOFT, font=k.make_font(11, True),
            dropdown_font=k.make_font(12),
        )
        self.sort_menu.set("Popular")
        self.sort_menu.pack(side="right")

        # Results list
        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=416, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=198)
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

        # Top row with Back button & title
        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=66, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=22)

        ctk.CTkLabel(
            self, text="Search Results", font=k.make_font(19, True),
            text_color=k.TEXT,
        ).place(x=92, y=24)

        # Search input
        self.search_entry = ctk.CTkEntry(
            self, width=272, height=40, corner_radius=15, border_width=2,
            border_color=k.BORDER, fg_color=k.SURFACE, text_color=k.TEXT,
            placeholder_text="Try: cycling Surabaya, coding, music...",
            placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(13),
        )
        self.search_entry.place(x=18, y=64)
        self.search_entry.insert(0, query)
        self.search_entry.bind("<Return>", self.on_enter)

        ctk.CTkButton(
            self, text="Find", command=self.run_search, width=64, height=40,
            corner_radius=15, fg_color=k.BLUE, hover_color=k.BLUE_DARK,
            text_color=k.WHITE, font=k.make_font(13, True),
        ).place(x=298, y=64)

        self.status_label = ctk.CTkLabel(
            self, text="", font=k.make_font(12, True), text_color=k.GRAY,
            anchor="w",
        )
        self.status_label.place(x=20, y=112)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=476, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=138)

        self.run_search()
        BottomNavBar(self, app, "explore").place(x=0, y=618)

    def on_enter(self, event):
        self.run_search()

    def use_suggestion(self, word):
        self.search_entry.delete(0, "end")
        self.search_entry.insert(0, word)
        self.run_search()

    def run_search(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        query = self.search_entry.get().strip()
        if query == "":
            self.status_label.configure(text="Type keywords to search communities")
            self.show_suggestions()
            return

        results = logic.search(query)
        self.status_label.configure(
            text=f'{len(results)} result(s) for "{cards.truncate(query, 24)}"'
        )
        if len(results) == 0:
            ctk.CTkLabel(
                self.scroll,
                text="No matching communities found.\n"
                     "Try broader keywords or pick a suggestion below:",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(55, 16))
            self.show_suggestions()
            return

        for comm in results:
            cards.CommunityCard(self.scroll, comm, self.app).pack(
                fill="x", padx=(14, 6), pady=(0, 8)
            )

    def show_suggestions(self):
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(pady=8)
        for word in ["Surabaya", "Sports", "Technology", "Music"]:
            k.Chip(
                row, word, lambda w=word: self.use_suggestion(w),
            ).pack(side="left", padx=4)


# ---------- Nearby Radar Page ----------

class NearbyPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.selected_city = (logic.user_city(app.active_account.id)
                              if app.active_account is not None else locations.DEFAULT_CITY)
        self.selected_radius = 10

        # Radar header (380 x 164)
        self.header_label = ctk.CTkLabel(self, text="", width=380, height=164)
        self.header_label.place(x=0, y=0)
        self.refresh_header()

        # City dropdown row
        city_row = ctk.CTkFrame(self, fg_color="transparent", width=344, height=38)
        city_row.place(x=18, y=166)
        city_row.pack_propagate(False)

        ctk.CTkLabel(
            city_row, text="City:", font=k.make_font(13, True), text_color=k.TEXT,
        ).pack(side="left", padx=(0, 8))

        self.city_menu = ctk.CTkOptionMenu(
            city_row, values=locations.city_list(), command=self.pick_city,
            width=200, height=34, corner_radius=14, fg_color=k.BLUE_SOFT,
            button_color=k.BLUE, button_hover_color=k.BLUE_DARK,
            text_color=k.TEXT, dropdown_fg_color=k.WHITE,
            dropdown_text_color=k.TEXT, dropdown_hover_color=k.BLUE_SOFT,
            font=k.make_font(13, True), dropdown_font=k.make_font(13),
        )
        self.city_menu.set(self.selected_city)
        self.city_menu.pack(side="left")

        self.count_label = ctk.CTkLabel(
            city_row, text="", font=k.make_font(12, True), text_color=k.BLUE,
        )
        self.count_label.pack(side="right")

        # Distance radius chips (1, 2, 5, 10, 25 km)
        rad_row = ctk.CTkFrame(self, fg_color="transparent", width=348, height=34)
        rad_row.place(x=16, y=212)
        rad_row.pack_propagate(False)

        self.radius_chips = {}
        for km in logic.DISTANCE_LIMITS:
            label = f"{km} km"
            chip = ChoiceChip(
                rad_row, label, lambda _lbl, val=km: self.pick_radius(val),
                active=(km == self.selected_radius), width=64,
            )
            chip.pack(side="left", padx=(0, 5))
            self.radius_chips[km] = chip

        # Nearby list
        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=360, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=254)
        self.load_list()

        BottomNavBar(self, app, "nearby").place(x=0, y=618)

    def refresh_header(self):
        img = illustrations.make_nearby_header(self.selected_city)
        self._header_ref = ctk.CTkImage(light_image=img, dark_image=img,
                                        size=(380, 164))
        self.header_label.configure(image=self._header_ref)

    def pick_city(self, city):
        self.selected_city = city
        self.refresh_header()
        self.load_list()

    def pick_radius(self, km):
        self.selected_radius = km
        for (val, chip) in self.radius_chips.items():
            chip.set_active(val == km)
        self.load_list()

    def load_list(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        pairs = logic.nearby(self.selected_city, self.selected_radius)
        self.count_label.configure(text=f"{len(pairs)} found")

        if len(pairs) == 0:
            ctk.CTkLabel(
                self.scroll,
                text=f"No communities within {self.selected_radius} km of "
                     f"{self.selected_city}.\nTry increasing the radius or choosing another city.",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
                wraplength=310,
            ).pack(pady=(80, 0))
            return

        for (dist, comm) in pairs:
            cards.CommunityCard(
                self.scroll, comm, self.app,
                extra_text=logic.format_distance(dist),
            ).pack(fill="x", padx=(14, 6), pady=(0, 8))


# ---------- Community Detail Page (5 Tabs + Unique Banner) ----------

class TabButton(ctk.CTkButton):
    def __init__(self, parent, key, label, on_select, active=False):
        self.key = key
        self.on_select = on_select
        super().__init__(
            parent, text=label, command=self._clicked, width=64, height=30,
            corner_radius=12, font=k.make_font(12, True),
        )
        self.set_active(active)

    def set_active(self, active):
        if active:
            self.configure(fg_color=k.BLUE, hover_color=k.BLUE_DARK,
                           text_color=k.WHITE)
        else:
            self.configure(fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
                           text_color=k.BLUE)

    def _clicked(self):
        self.on_select(self.key)


class ScheduleRow(k.Card):
    def __init__(self, parent, sched, community_id, app, on_refresh):
        super().__init__(parent, border_color=k.BORDER, fill_color=k.SURFACE)
        self.sched = sched
        self.community_id = community_id
        self.app = app
        self.on_refresh = on_refresh

        day_short = logic.short_day(sched["date"])
        day_num = logic.day_number(sched["date"])
        tile = illustrations.make_date_tile(day_short, day_num, k.BLUE,
                                            k.BLUE_DARK, size=44)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile, size=(44, 44))
        ctk.CTkLabel(self, image=self._tile_ref, text="", width=44, height=44).pack(
            side="left", padx=(10, 10), pady=10
        )

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, pady=8)
        ctk.CTkLabel(
            col, text=sched["title"], font=k.make_font(13, True),
            text_color=k.TEXT, anchor="w", wraplength=180, justify="left",
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=f'{sched["date"]} • {sched["time"]}',
            font=k.make_font(11, True), text_color=k.BLUE, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=sched["place"], font=k.make_font(11), text_color=k.GRAY,
            anchor="w", wraplength=180, justify="left",
        ).pack(anchor="w")

        saved = False
        if app.active_account is not None:
            saved = storage.has_reminder(app.active_account.id, sched["id"])

        btn_text = "Saved ✓" if saved else "Remind"
        btn_fg = k.MINT if saved else k.ORANGE_SOFT
        btn_txt = k.WHITE if saved else k.ORANGE_DARK
        ctk.CTkButton(
            self, text=btn_text, command=self.toggle_remind, width=64, height=28,
            corner_radius=14, fg_color=btn_fg, hover_color=k.BORDER,
            text_color=btn_txt, font=k.make_font(11, True),
        ).pack(side="right", padx=(4, 10))

    def toggle_remind(self):
        if self.app.active_account is None:
            return
        is_now_saved, msg = notifications.toggle_reminder(
            self.app.active_account.id, self.sched["id"], self.community_id
        )
        k.show_popup(
            self, "Reminder Updated", msg,
            kind="success" if is_now_saved else "info",
        )
        self.on_refresh()


class DetailPage(ctk.CTkFrame):
    def __init__(self, master, app, community_id=""):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.community = storage.find_community_by_id(community_id)
        self.active_tab = "info"

        if self.community is None:
            ctk.CTkLabel(
                self, text="Community not found.", font=k.make_font(15, True),
                text_color=k.TEXT,
            ).place(relx=0.5, rely=0.45, anchor="center")
            k.Button3D(self, "Go Back", self.app.go_back, width=180).place(
                relx=0.5, rely=0.55, anchor="center"
            )
            return

        # Unique community banner (380 x 190)
        banner_img = illustrations.make_detail_banner(self.community)
        self._banner_ref = ctk.CTkImage(light_image=banner_img,
                                        dark_image=banner_img, size=(380, 190))
        ctk.CTkLabel(self, image=self._banner_ref, text="", width=380,
                     height=190).place(x=0, y=0)

        # Back and Wishlist Heart overlay buttons
        make_overlay_button(self, "back", self.app.go_back, k.BLUE).place(x=14, y=14)
        self.heart_btn = make_overlay_button(
            self, self._heart_kind(), self.toggle_wishlist, k.BLUE
        )
        self.heart_btn.place(x=328, y=14)

        # Community title + Verified badge
        title_row = ctk.CTkFrame(self, fg_color="transparent")
        title_row.place(x=18, y=184)
        ctk.CTkLabel(
            title_row, text=cards.truncate(self.community.name, 26),
            font=k.make_font(18, True), text_color=k.TEXT,
        ).pack(side="left")
        if self.community.status == "approved":
            badge = illustrations.make_verified_badge()
            self._badge_ref = ctk.CTkImage(light_image=badge, dark_image=badge,
                                           size=(20, 20))
            ctk.CTkLabel(title_row, image=self._badge_ref, text="").pack(
                side="left", padx=(6, 0)
            )

        # Subtitle metadata + capacity progress bar
        members = logic.member_count(self.community.id)
        max_m = self.community.max_members if self.community.max_members > 0 else 1
        ratio = min(members / max_m, 1.0)
        ctk.CTkLabel(
            self,
            text=f"{self.community.category} • {self.community.city} • "
                 f"{self.community.level} • {self.community.min_age}+ yrs",
            font=k.make_font(12), text_color=k.GRAY, anchor="w",
        ).place(x=18, y=214)

        cap_row = ctk.CTkFrame(self, fg_color="transparent", width=344, height=22)
        cap_row.place(x=18, y=236)
        cap_row.pack_propagate(False)
        bar_col = k.RED if membership.is_full(self.community) else k.MINT
        k.ProgressBar(cap_row, value=ratio, color=bar_col, width=215).pack(
            side="left", pady=6
        )
        cap_txt = f"{members}/{self.community.max_members} members"
        ctk.CTkLabel(
            cap_row, text=cap_txt, font=k.make_font(11, True),
            text_color=k.RED if membership.is_full(self.community) else k.BLUE,
        ).pack(side="right")

        # 5 tabs bar: Info, Schedule, News, Photos, Chat
        tab_bar = ctk.CTkFrame(self, fg_color="transparent", width=352, height=34)
        tab_bar.place(x=14, y=266)
        tab_bar.pack_propagate(False)
        self.tab_buttons = {}
        tab_specs = [
            ("info", "Info"),
            ("schedule", "Schedule"),
            ("news", "News"),
            ("photos", "Photos"),
            ("chat", "Chat"),
        ]
        for (key, label) in tab_specs:
            btn = TabButton(tab_bar, key, label, self.select_tab,
                            active=(key == "info"))
            btn.pack(side="left", padx=3)
            self.tab_buttons[key] = btn

        # Tab body scrollable area
        self.body = ctk.CTkScrollableFrame(
            self, width=364, height=300, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.body.place(x=0, y=306)
        self.render_tab()

        # Sticky bottom action bar
        self.build_bottom_bar()

    def _is_saved(self):
        if self.app.active_account is None:
            return False
        return self.community.id in storage.read_wishlist(self.app.active_account.id)

    def _heart_kind(self):
        return "heart_filled" if self._is_saved() else "heart"

    def toggle_wishlist(self):
        if self.app.active_account is None:
            return
        uid = self.app.active_account.id
        if self._is_saved():
            storage.remove_wishlist(uid, self.community.id)
            msg = f'Removed "{self.community.name}" from your wishlist.'
            kind = "info"
        else:
            storage.add_wishlist(uid, self.community.id)
            msg = f'Saved "{self.community.name}" to your wishlist!'
            kind = "success"
        img = illustrations.make_round_button(self._heart_kind())
        self.heart_btn._photo_ref = ctk.CTkImage(light_image=img, dark_image=img,
                                                 size=(38, 38))
        self.heart_btn.configure(image=self.heart_btn._photo_ref)
        k.show_popup(self, "Wishlist", msg, kind=kind)

    def select_tab(self, key):
        self.active_tab = key
        for (k_name, btn) in self.tab_buttons.items():
            btn.set_active(k_name == key)
        self.render_tab()

    def render_tab(self):
        for child in self.body.winfo_children():
            child.destroy()

        if self.active_tab == "info":
            self.render_info_tab()
        elif self.active_tab == "schedule":
            self.render_schedule_tab()
        elif self.active_tab == "news":
            self.render_news_tab()
        elif self.active_tab == "photos":
            self.render_photos_tab()
        elif self.active_tab == "chat":
            self.render_chat_tab()

    def render_info_tab(self):
        c = self.community
        ctk.CTkLabel(
            self.body, text="About this community", font=k.make_font(14, True),
            text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=18, pady=(8, 4))
        ctk.CTkLabel(
            self.body, text=c.description, font=k.make_font(13),
            text_color=k.GRAY, anchor="w", justify="left", wraplength=324,
        ).pack(anchor="w", padx=18, pady=(0, 12))

        owner = storage.find_account_by_id(c.owner_id)
        owner_name = owner.full_name if owner is not None else c.owner_id
        routine = c.routine_schedule if c.routine_schedule != "-" else "Flexible / announced in Schedule"

        info_card = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
        info_card.pack(fill="x", padx=(16, 8), pady=(0, 12))
        rows = [
            ("Activity", c.activity),
            ("Routine", routine),
            ("Location", f"{c.city} ({c.lat:.4f}, {c.lon:.4f})"),
            ("Min. Age", f"{c.min_age} years old"),
            ("Organizer", owner_name),
        ]
        for (lbl, val) in rows:
            r = ctk.CTkFrame(info_card, fg_color="transparent")
            r.pack(fill="x", padx=14, pady=5)
            ctk.CTkLabel(r, text=lbl, font=k.make_font(12, True),
                         text_color=k.GRAY, width=78, anchor="w").pack(side="left")
            ctk.CTkLabel(r, text=val, font=k.make_font(12), text_color=k.TEXT,
                         anchor="w", wraplength=210, justify="left").pack(
                side="left", fill="x", expand=True
            )

    def render_schedule_tab(self):
        schedules = logic.upcoming_schedules(self.community.id)
        if len(schedules) == 0:
            ctk.CTkLabel(
                self.body,
                text="No upcoming events scheduled yet.\nCheck back soon!",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(70, 0))
            return

        for sched in schedules:
            ScheduleRow(
                self.body, sched, self.community.id, self.app, self.render_tab
            ).pack(fill="x", padx=(14, 6), pady=(6, 4))

    def render_news_tab(self):
        items = storage.read_announcements(self.community.id)
        if len(items) == 0:
            ctk.CTkLabel(
                self.body, text="No announcements posted yet.",
                font=k.make_font(13), text_color=k.GRAY,
            ).pack(pady=(70, 0))
            return

        for item in items:
            card = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
            card.pack(fill="x", padx=(14, 6), pady=(6, 4))
            ctk.CTkLabel(
                card, text=notifications.relative_time(item["created_at"]),
                font=k.make_font(11, True), text_color=k.BLUE, anchor="w",
            ).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(
                card, text=item["content"], font=k.make_font(13),
                text_color=k.TEXT, anchor="w", justify="left", wraplength=300,
            ).pack(anchor="w", padx=14, pady=(0, 12))

    def render_photos_tab(self):
        photos = storage.read_photos(self.community.id)
        if len(photos) == 0:
            ctk.CTkLabel(
                self.body,
                text="No community photos uploaded yet.\n"
                     "Owners can share highlights from the Owner Dashboard!",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(65, 0))
            return

        self._gallery_refs = []
        for item in photos:
            card = k.Card(self.body, border_color=k.BORDER, fill_color=k.WHITE)
            card.pack(fill="x", padx=(14, 6), pady=(6, 6))
            img = illustrations.load_gallery_image(
                item["image_path"], self.community.category, size=(304, 136)
            )
            photo_ref = ctk.CTkImage(light_image=img, dark_image=img,
                                     size=(304, 136))
            self._gallery_refs.append(photo_ref)
            ctk.CTkLabel(card, image=photo_ref, text="").pack(padx=12, pady=(12, 6))
            ctk.CTkLabel(
                card, text=item["title"], font=k.make_font(13, True),
                text_color=k.TEXT, anchor="w",
            ).pack(anchor="w", padx=14)
            if item["caption"] != "-":
                ctk.CTkLabel(
                    card, text=item["caption"], font=k.make_font(12),
                    text_color=k.GRAY, anchor="w", justify="left", wraplength=296,
                ).pack(anchor="w", padx=14, pady=(2, 2))
            ctk.CTkLabel(
                card, text=item["created_at"], font=k.make_font(10),
                text_color=k.GRAY_LIGHT, anchor="w",
            ).pack(anchor="w", padx=14, pady=(0, 10))

    def render_chat_tab(self):
        user = self.app.active_account
        allowed = (user is not None
                   and membership.is_member_or_owner(user.id, self.community))
        if not allowed:
            lock_card = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
            lock_card.pack(fill="x", padx=(16, 8), pady=(28, 12))
            ctk.CTkLabel(
                lock_card, text="Members-Only Chat",
                font=k.make_font(15, True), text_color=k.TEXT,
            ).pack(pady=(18, 6))
            ctk.CTkLabel(
                lock_card,
                text="Join this community to chat with members,\n"
                     "coordinate meetups, and ask questions!",
                font=k.make_font(12), text_color=k.GRAY, justify="center",
            ).pack(padx=14, pady=(0, 18))
            return

        # Message input row at top of chat tab for easy access
        input_row = ctk.CTkFrame(self.body, fg_color="transparent")
        input_row.pack(fill="x", padx=(14, 6), pady=(6, 10))
        self.chat_entry = ctk.CTkEntry(
            input_row, height=36, corner_radius=14, border_width=2,
            border_color=k.BORDER, fg_color=k.WHITE, text_color=k.TEXT,
            placeholder_text="Write a message...",
            placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(12),
        )
        self.chat_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.chat_entry.bind("<Return>", self.on_chat_enter)
        ctk.CTkButton(
            input_row, text="Send", command=self.send_chat, width=58, height=36,
            corner_radius=14, fg_color=k.BLUE, hover_color=k.BLUE_DARK,
            text_color=k.WHITE, font=k.make_font(12, True),
        ).pack(side="right")

        messages = storage.read_messages(self.community.id)
        if len(messages) == 0:
            ctk.CTkLabel(
                self.body, text="No messages yet. Say hi to the group!",
                font=k.make_font(12), text_color=k.GRAY,
            ).pack(pady=(40, 0))
            return

        # Show newest messages first so latest replies are immediately visible
        for msg in reversed(messages):
            mine = msg["account_id"] == user.id
            bg = k.BLUE_SOFT if mine else k.SURFACE
            bubble = k.Card(self.body, border_color=k.BORDER, fill_color=bg)
            bubble.pack(fill="x", padx=(24 if mine else 14, 6 if mine else 22),
                        pady=(0, 6))
            head = ctk.CTkFrame(bubble, fg_color="transparent")
            head.pack(fill="x", padx=12, pady=(8, 2))
            sender_tag = "You" if mine else msg["sender_name"]
            if msg["account_id"] == self.community.owner_id:
                sender_tag += " (Owner)"
            ctk.CTkLabel(
                head, text=sender_tag, font=k.make_font(11, True),
                text_color=k.BLUE,
            ).pack(side="left")
            ctk.CTkLabel(
                head, text=notifications.relative_time(msg["created_at"]),
                font=k.make_font(10), text_color=k.GRAY,
            ).pack(side="right")
            ctk.CTkLabel(
                bubble, text=msg["content"], font=k.make_font(12),
                text_color=k.TEXT, anchor="w", justify="left", wraplength=275,
            ).pack(anchor="w", padx=12, pady=(0, 8))

    def on_chat_enter(self, event):
        self.send_chat()

    def send_chat(self):
        ok, reply = membership.send_chat_message(
            self.app.active_account, self.community, self.chat_entry.get()
        )
        if not ok:
            k.show_popup(self, "Chat", reply, kind="warning")
            return
        self.render_tab()

    def build_bottom_bar(self):
        bar = ctk.CTkFrame(self, fg_color=k.WHITE, width=380, height=68,
                           corner_radius=0)
        bar.place(x=0, y=612)
        bar.pack_propagate(False)
        ctk.CTkFrame(bar, fg_color=k.DIVIDER, width=380, height=1,
                     corner_radius=0).place(x=0, y=0)

        user = self.app.active_account
        if user is None:
            return

        if self.community.owner_id == user.id:
            k.Button3D(
                bar, "Open Owner Dashboard", self.open_dashboard,
                width=336, height=42, color=k.ORANGE, edge_color=k.ORANGE_DARK,
            ).place(x=22, y=11)
            return

        status = membership.user_status(user.id, self.community.id)
        if status == "member":
            k.Button3D(
                bar, "View Member Card", self.open_card,
                width=336, height=42, color=k.MINT, edge_color=k.MINT_DARK,
            ).place(x=22, y=11)
        elif status == "pending":
            k.Button3D(
                bar, "Join Request Pending", self.open_me,
                width=336, height=42, color=k.GRAY, edge_color=k.TEXT,
            ).place(x=22, y=11)
        elif membership.is_full(self.community):
            k.Button3D(
                bar, "Community Full", self.show_full_info,
                width=336, height=42, color=k.RED, edge_color=k.RED_DARK,
            ).place(x=22, y=11)
        else:
            k.Button3D(
                bar, "Join Community", self.open_join, width=336, height=42,
            ).place(x=22, y=11)

    def open_join(self):
        self.app.open_page("join", community_id=self.community.id)

    def open_dashboard(self):
        self.app.open_page("dashboard", community_id=self.community.id)

    def open_card(self):
        self.app.open_page("card", community_id=self.community.id)

    def open_me(self):
        self.app.open_page("me")

    def show_full_info(self):
        k.show_popup(
            self, "Community Full",
            f'"{self.community.name}" has reached its maximum capacity of '
            f"{self.community.max_members} members.",
            kind="warning",
        )


# ---------- Saved Wishlist Page ----------

class WishlistCard(k.Card):
    def __init__(self, parent, community, app, on_removed):
        super().__init__(parent)
        self.community = community
        self.app = app
        self.on_removed = on_removed

        tile = illustrations.make_category_tile(community.category, 46)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile, size=(46, 46))
        ctk.CTkLabel(self, image=self._tile_ref, text="", width=46, height=46).pack(
            side="left", padx=(12, 10), pady=12
        )

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, pady=10)
        ctk.CTkLabel(
            col, text=cards.truncate(community.name, 20),
            font=k.make_font(14, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=f"{community.category} • {community.level}",
            font=k.make_font(11), text_color=k.GRAY, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=community.city, font=k.make_font(11, True),
            text_color=k.BLUE, anchor="w",
        ).pack(anchor="w")

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(side="right", padx=(4, 10))
        ctk.CTkButton(
            actions, text="View", command=self.open_detail, width=60, height=26,
            corner_radius=13, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(11, True),
        ).pack(pady=(0, 4))
        ctk.CTkButton(
            actions, text="Remove", command=self.remove_item, width=60, height=24,
            corner_radius=12, fg_color=k.RED_SOFT, hover_color=k.BORDER,
            text_color=k.RED, font=k.make_font(10, True),
        ).pack()

    def open_detail(self):
        self.app.open_page("detail", community_id=self.community.id)

    def remove_item(self):
        storage.remove_wishlist(self.app.active_account.id, self.community.id)
        self.on_removed()


class WishlistPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app

        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=66, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=24)

        ctk.CTkLabel(
            self, text="Saved Wishlist", font=k.make_font(20, True),
            text_color=k.TEXT,
        ).place(x=92, y=25)

        self.count_pill = ctk.CTkLabel(
            self, text="", height=24, corner_radius=12, fg_color=k.PINK_SOFT,
            text_color=k.PINK_DARK, font=k.make_font(11, True), padx=10,
        )
        self.count_pill.place(x=362, y=28, anchor="e")

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=548, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=68)
        self.load_list()

        BottomNavBar(self, app, "home").place(x=0, y=618)

    def load_list(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        saved_ids = storage.read_wishlist(self.app.active_account.id)
        communities = []
        for cid in saved_ids:
            c = storage.find_community_by_id(cid)
            if c is not None:
                communities.append(c)

        self.count_pill.configure(text=f"{len(communities)} saved")
        if len(communities) == 0:
            ctk.CTkLabel(
                self.scroll,
                text="Your wishlist is empty.\nTap the heart icon on any community\nto save it for later!",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(95, 18))
            k.Button3D(
                self.scroll, "Explore Communities",
                lambda: self.app.open_page("explore"), width=220, height=40,
            ).pack()
            return

        for comm in communities:
            WishlistCard(self.scroll, comm, self.app, self.load_list).pack(
                fill="x", padx=(14, 6), pady=(0, 8)
            )