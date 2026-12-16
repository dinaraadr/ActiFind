# pages_c.py - Haekal's pages: Join, Member Card, Me/Profile, Edit Profile,
# Create/Edit Community, Owner Dashboard (6 tabs), and Admin Manage Communities
from tkinter import filedialog
import customtkinter as ctk

import auth
import cards
import components as k
import illustrations
import locations
import logic
import membership
import notifications
import owner
import storage
from navigation import BottomNavBar


# Reusable field label & entry helpers
def make_label(parent, text):
    return ctk.CTkLabel(
        parent, text=text, font=k.make_font(12, True),
        text_color=k.GRAY, anchor="w", height=18,
    )


def make_entry(parent, width=324, placeholder=""):
    return ctk.CTkEntry(
        parent, width=width, height=40, corner_radius=14,
        border_width=2, border_color=k.BORDER, fg_color=k.WHITE,
        text_color=k.TEXT, placeholder_text=placeholder,
        placeholder_text_color=k.GRAY_LIGHT, font=k.make_font(13),
    )


def make_dropdown(parent, values, default, width=324):
    menu = ctk.CTkOptionMenu(
        parent, values=values, width=width, height=38, corner_radius=14,
        fg_color=k.BLUE_SOFT, button_color=k.BLUE,
        button_hover_color=k.BLUE_DARK, text_color=k.TEXT,
        dropdown_fg_color=k.WHITE, dropdown_text_color=k.TEXT,
        dropdown_hover_color=k.BLUE_SOFT, font=k.make_font(13),
        dropdown_font=k.make_font(13),
    )
    if default in values:
        menu.set(default)
    elif len(values) > 0:
        menu.set(values[0])
    return menu


# Status pill colors: (bg_color, text_color, display_label)
STATUS_STYLE = {
    "approved": (k.MINT_SOFT, k.MINT_DARK, "Approved"),
    "member": (k.MINT_SOFT, k.MINT_DARK, "Member"),
    "pending": (k.ORANGE_SOFT, k.ORANGE_DARK, "Pending"),
    "rejected": (k.RED_SOFT, k.RED, "Rejected"),
}


def make_status_pill(parent, status):
    bg, fg, label = STATUS_STYLE.get(status, (k.BLUE_SOFT, k.BLUE, status.title()))
    return ctk.CTkLabel(
        parent, text=label, height=22, corner_radius=11,
        fg_color=bg, text_color=fg, font=k.make_font(10, True), padx=8,
    )


# ---------- Join Community Page ----------

class JoinOptionButton(ctk.CTkButton):
    def __init__(self, parent, title, subtitle, command, active=False):
        super().__init__(
            parent, text=f"{title}\n{subtitle}", command=command,
            width=332, height=62, corner_radius=16, border_width=2,
            anchor="w", font=k.make_font(13, True),
        )
        self.set_active(active)

    def set_active(self, active):
        if active:
            self.configure(
                fg_color=k.BLUE_SOFT, hover_color=k.BLUE_SOFT,
                border_color=k.BLUE, text_color=k.BLUE_DARK,
            )
        else:
            self.configure(
                fg_color=k.WHITE, hover_color=k.SURFACE,
                border_color=k.BORDER, text_color=k.TEXT,
            )


class JoinPage(ctk.CTkFrame):
    def __init__(self, master, app, community_id=""):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.community = storage.find_community_by_id(community_id)
        self.mode = "new"
        illustrations.attach_page_bg(self, variant="default")

        if self.community is None:
            ctk.CTkLabel(self, text="Community not found.",
                         font=k.make_font(15, True), text_color=k.TEXT).place(
                relx=0.5, rely=0.45, anchor="center"
            )
            k.Button3D(self, "Go Back", self.app.go_back, width=180).place(
                relx=0.5, rely=0.55, anchor="center"
            )
            return

        # Header
        img = illustrations.make_header("Join Community",
                                        cards.truncate(self.community.name, 26))
        self._header_ref = ctk.CTkImage(light_image=img, dark_image=img,
                                        size=(380, 186))
        ctk.CTkLabel(self, image=self._header_ref, text="", width=380,
                     height=186).place(x=0, y=0)

        # Community summary strip
        members = membership.member_count(self.community.id)
        ctk.CTkLabel(
            self,
            text=f"{self.community.city} • {self.community.min_age}+ yrs • "
                 f"{members}/{self.community.max_members} members",
            font=k.make_font(12, True), text_color=k.BLUE,
        ).place(x=24, y=194)

        # Two join mode options
        self.opt_new = JoinOptionButton(
            self, "Apply as a new member",
            "Write a short reason and wait for owner approval",
            lambda: self.select_mode("new"), active=True,
        )
        self.opt_new.place(x=24, y=224)

        self.opt_code = JoinOptionButton(
            self, "I already have a member code",
            "Verify instantly with an offline code from the organizer",
            lambda: self.select_mode("code"), active=False,
        )
        self.opt_code.place(x=24, y=296)

        # Dynamic input area
        self.input_label = make_label(self, "Why do you want to join? (min. 5 chars)")
        self.input_label.place(x=24, y=374)

        self.input_entry = make_entry(
            self, width=332, placeholder="e.g. Excited to join weekly sessions!"
        )
        self.input_entry.place(x=24, y=398)

        self.error_label = ctk.CTkLabel(
            self, text="", font=k.make_font(12), text_color=k.RED,
            wraplength=332, justify="center",
        )
        self.error_label.place(relx=0.5, y=462, anchor="center")

        self.submit_btn = k.Button3D(
            self, "Send Join Request", self.handle_submit, width=332,
        )
        self.submit_btn.place(x=24, y=492)

        ctk.CTkButton(
            self, text="Cancel", command=self.app.go_back, width=120, height=34,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
            text_color=k.GRAY, font=k.make_font(13, True),
        ).place(relx=0.5, y=566, anchor="center")

    def select_mode(self, mode):
        self.mode = mode
        self.opt_new.set_active(mode == "new")
        self.opt_code.set_active(mode == "code")
        self.error_label.configure(text="")
        self.input_entry.delete(0, "end")
        if mode == "new":
            self.input_label.configure(text="Why do you want to join? (min. 5 chars)")
            self.input_entry.configure(
                placeholder_text="e.g. Excited to join weekly sessions!"
            )
            self.submit_btn.front.configure(text="Send Join Request")
        else:
            self.input_label.configure(text="Enter your member code (e.g. SCC-001)")
            self.input_entry.configure(placeholder_text="Enter code here...")
            self.submit_btn.front.configure(text="Verify & Join Now")

    def handle_submit(self):
        user = self.app.active_account
        text = self.input_entry.get()
        if self.mode == "code":
            ok, result = membership.join_with_code(user, self.community, text)
            if ok:
                k.show_popup(
                    self, "Joined Successfully!",
                    f'Welcome to "{self.community.name}"!\nYour member code: {result}',
                    button_text="Open Member Card",
                    command=self.open_card, kind="success",
                )
            else:
                self.error_label.configure(text=result)
        else:
            ok, msg = membership.submit_request(user, self.community, text)
            if ok:
                k.show_popup(
                    self, "Request Sent!", msg,
                    button_text="Back to Community",
                    command=self.app.go_back, kind="success",
                )
            else:
                self.error_label.configure(text=msg)

    def open_card(self):
        self.app.open_page("card", community_id=self.community.id)


# ---------- Digital Member Card Page ----------

class MemberCardPage(ctk.CTkFrame):
    def __init__(self, master, app, community_id=""):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.community = storage.find_community_by_id(community_id)
        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=66, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=18, y=24)

        ctk.CTkLabel(
            self, text="Member Card", font=k.make_font(20, True),
            text_color=k.TEXT,
        ).place(x=94, y=25)

        if self.community is None or app.active_account is None:
            ctk.CTkLabel(self, text="Member card unavailable.",
                         font=k.make_font(14), text_color=k.GRAY).place(
                relx=0.5, rely=0.5, anchor="center"
            )
            return

        user = app.active_account
        code = membership.member_code(user.id, self.community.id)
        joined = membership.join_date(user.id, self.community.id)

        # Styled digital pass card
        pass_card = ctk.CTkFrame(
            self, fg_color=k.BLUE, corner_radius=24, width=332, height=400,
        )
        pass_card.place(x=24, y=92)
        pass_card.pack_propagate(False)

        top_bar = ctk.CTkFrame(pass_card, fg_color="transparent")
        top_bar.pack(fill="x", padx=20, pady=(20, 12))
        ctk.CTkLabel(
            top_bar, text="ACTIFIND MEMBER PASS", font=k.make_font(11, True),
            text_color="#CFE0FF",
        ).pack(side="left")

        badge = illustrations.make_verified_badge()
        self._badge_ref = ctk.CTkImage(light_image=badge, dark_image=badge,
                                       size=(22, 22))
        ctk.CTkLabel(top_bar, image=self._badge_ref, text="").pack(side="right")

        # Community tile + name
        tile = illustrations.make_category_tile(self.community.category, 52)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile,
                                      size=(52, 52))
        ctk.CTkLabel(pass_card, image=self._tile_ref, text="").pack(pady=(4, 8))

        ctk.CTkLabel(
            pass_card, text=self.community.name, font=k.make_font(18, True),
            text_color=k.WHITE, wraplength=290, justify="center",
        ).pack(padx=16)
        ctk.CTkLabel(
            pass_card, text=f"{self.community.category} • {self.community.city}",
            font=k.make_font(12), text_color="#DCE7FF",
        ).pack(pady=(2, 16))

        # Inner white details box
        inner = ctk.CTkFrame(pass_card, fg_color=k.WHITE, corner_radius=18)
        inner.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        ctk.CTkLabel(
            inner, text="MEMBER CODE", font=k.make_font(10, True),
            text_color=k.GRAY,
        ).pack(pady=(14, 2))
        ctk.CTkLabel(
            inner, text=code, font=k.make_font(24, True), text_color=k.BLUE,
        ).pack()

        ctk.CTkFrame(inner, fg_color=k.DIVIDER, height=1).pack(
            fill="x", padx=18, pady=10
        )

        info_rows = [
            ("Member", user.full_name),
            ("Username", "@" + user.username),
            ("Joined", joined if joined != "-" else "Verified"),
        ]
        for (lbl, val) in info_rows:
            r = ctk.CTkFrame(inner, fg_color="transparent")
            r.pack(fill="x", padx=18, pady=2)
            ctk.CTkLabel(r, text=lbl, font=k.make_font(11, True),
                         text_color=k.GRAY).pack(side="left")
            ctk.CTkLabel(r, text=val, font=k.make_font(12, True),
                         text_color=k.TEXT).pack(side="right")

        k.Button3D(
            self, "Open Community Page",
            lambda: self.app.open_page("detail", community_id=self.community.id),
            width=332, height=42, color=k.MINT, edge_color=k.MINT_DARK,
        ).place(x=24, y=522)

        ctk.CTkButton(
            self, text="Back to My Communities",
            command=lambda: self.app.open_page("me"), width=200, height=32,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
            text_color=k.BLUE, font=k.make_font(13, True),
        ).place(relx=0.5, y=592, anchor="center")


# ---------- Me / Profile & My Communities Page ----------

class MyCommunityCard(k.Card):
    def __init__(self, parent, community, status, is_owner, app):
        super().__init__(parent)
        self.community = community
        self.status = status
        self.is_owner = is_owner
        self.app = app

        tile = illustrations.make_category_tile(community.category, 42)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile, size=(42, 42))
        ctk.CTkLabel(self, image=self._tile_ref, text="", width=42, height=42).pack(
            side="left", padx=(12, 10), pady=12
        )

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, pady=10)
        ctk.CTkLabel(
            col, text=cards.truncate(community.name, 20),
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w")

        meta = ctk.CTkFrame(col, fg_color="transparent")
        meta.pack(anchor="w", pady=(3, 0))
        make_status_pill(meta, status).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            meta, text=community.city, font=k.make_font(11), text_color=k.GRAY,
        ).pack(side="left")

        if is_owner:
            btn_text = "Manage"
            btn_col = k.ORANGE_SOFT
            btn_fg = k.ORANGE_DARK
        elif status == "member":
            btn_text = "Card"
            btn_col = k.MINT_SOFT
            btn_fg = k.MINT_DARK
        else:
            btn_text = "View"
            btn_col = k.BLUE_SOFT
            btn_fg = k.BLUE

        ctk.CTkButton(
            self, text=btn_text, command=self.on_action, width=64, height=28,
            corner_radius=14, fg_color=btn_col, hover_color=k.BORDER,
            text_color=btn_fg, font=k.make_font(11, True),
        ).pack(side="right", padx=(4, 12))

    def on_action(self):
        if self.is_owner:
            self.app.open_page("dashboard", community_id=self.community.id)
        elif self.status == "member":
            self.app.open_page("card", community_id=self.community.id)
        else:
            self.app.open_page("detail", community_id=self.community.id)


class MePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        user = app.active_account
        illustrations.attach_page_bg(self, variant="default")

        # Top title bar
        ctk.CTkLabel(
            self, text="Profile & Clubs", font=k.make_font(21, semi=True),
            text_color=k.TEXT,
        ).place(x=18, y=28, anchor="w")

        ctk.CTkButton(
            self, text="Sign Out", command=self.app.sign_out, width=70, height=28,
            corner_radius=14, fg_color=k.RED_SOFT, hover_color=k.BORDER,
            text_color=k.RED, font=k.make_font(12, True),
        ).place(x=362, y=28, anchor="e")

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=560, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=56)

        if user is not None:
            owned = owner.owned_communities(user.id)
            joined = owner.joined_communities(user.id)
            wishlist_ids = storage.read_wishlist(user.id)
            reminders = self._collect_reminders(user.id, owned)

            self.build_profile_card(user, owned, joined, wishlist_ids)
            self.build_stats_and_shortcuts(owned, joined, wishlist_ids, reminders)
            self.build_owned_section(owned)
            self.build_joined_section(joined)
            self.build_reminders_section(reminders)

        ctk.CTkFrame(self.scroll, fg_color="transparent", height=16).pack()
        BottomNavBar(self, app, "me").place(x=0, y=618)

    def _collect_reminders(self, user_id, owned_list):
        seen_cids = set()
        all_comms = []
        for c in owned_list:
            if c.id not in seen_cids:
                seen_cids.add(c.id)
                all_comms.append(c)
        for c in logic.approved_communities():
            if c.id not in seen_cids:
                seen_cids.add(c.id)
                all_comms.append(c)

        found = []
        for comm in all_comms:
            for sched in storage.read_schedules(comm.id):
                if storage.has_reminder(user_id, sched["id"]):
                    found.append((sched, comm))
        return found

    def build_profile_card(self, user, owned, joined, wishlist_ids):
        profile = storage.get_profile(user.id)
        age = auth.account_age(user)
        age_str = f"{age} yrs" if age is not None else ""

        card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.SURFACE)
        card.pack(fill="x", padx=(14, 6), pady=(4, 10))

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(14, 8))

        av_img = illustrations.make_avatar(notifications.initials(user.full_name),
                                           k.BLUE, size=54)
        self._avatar_ref = ctk.CTkImage(light_image=av_img, dark_image=av_img,
                                        size=(54, 54))
        ctk.CTkLabel(top, image=self._avatar_ref, text="", width=54,
                     height=54).pack(side="left", padx=(0, 12))

        info = ctk.CTkFrame(top, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True)

        name_row = ctk.CTkFrame(info, fg_color="transparent")
        name_row.pack(fill="x", anchor="w")
        ctk.CTkLabel(
            name_row, text=cards.truncate(user.full_name, 16),
            font=k.make_font(16, True), text_color=k.TEXT, anchor="w",
        ).pack(side="left")

        # Activity Rank Badge
        active_memberships = len([1 for (_c, st) in joined if st == "member"])
        if len(owned) > 0:
            rank_lbl, rank_bg, rank_fg = "Organizer", k.ORANGE_SOFT, k.ORANGE_DARK
        elif active_memberships >= 2:
            rank_lbl, rank_bg, rank_fg = "Active Explorer", k.MINT_SOFT, k.MINT_DARK
        elif len(joined) > 0:
            rank_lbl, rank_bg, rank_fg = "Rising Member", k.BLUE_SOFT, k.BLUE
        else:
            rank_lbl, rank_bg, rank_fg = "New Explorer", k.BLUE_SOFT, k.BLUE

        ctk.CTkLabel(
            name_row, text=rank_lbl, height=20, corner_radius=10,
            fg_color=rank_bg, text_color=rank_fg,
            font=k.make_font(10, True), padx=8,
        ).pack(side="right")

        ctk.CTkLabel(
            info, text=f"@{user.username} • {profile.get('city', 'Surabaya')}"
                       + (f" • {age_str}" if age_str else ""),
            font=k.make_font(11), text_color=k.GRAY, anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        # Bio or friendly prompt
        bio_txt = profile.get("bio", "-")
        if bio_txt != "-":
            ctk.CTkLabel(
                card, text=bio_txt, font=k.make_font(12),
                text_color=k.TEXT, anchor="w", justify="left", wraplength=302,
            ).pack(anchor="w", padx=14, pady=(0, 6))
        else:
            ctk.CTkLabel(
                card, text="No bio yet — tap Edit Profile to share your hobbies!",
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
                justify="left", wraplength=302,
            ).pack(anchor="w", padx=14, pady=(0, 6))

        # Social handles
        socials = []
        if profile.get("instagram", "-") != "-":
            socials.append("IG: " + profile["instagram"])
        if profile.get("social_other", "-") != "-":
            socials.append(profile["social_other"])
        if len(socials) > 0:
            ctk.CTkLabel(
                card, text="  •  ".join(socials), font=k.make_font(11, True),
                text_color=k.BLUE, anchor="w", wraplength=302,
            ).pack(anchor="w", padx=14, pady=(0, 6))

        # Interest Pills Grid
        interests = auth.parse_interests(profile.get("interests", "-"))
        if len(interests) > 0:
            chips_grid = ctk.CTkFrame(card, fg_color="transparent")
            chips_grid.pack(fill="x", padx=14, pady=(0, 8))
            for idx, item in enumerate(interests):
                pill = ctk.CTkLabel(
                    chips_grid, text=item, width=96, height=22,
                    corner_radius=11, fg_color=k.MINT_SOFT,
                    text_color=k.MINT_DARK, font=k.make_font(10, True),
                )
                pill.grid(row=idx // 3, column=idx % 3, padx=(0, 6), pady=2)
        else:
            ctk.CTkButton(
                card, text="+ Add Hobby Interests",
                command=lambda: self.app.open_page("edit_profile"),
                height=24, corner_radius=12, fg_color=k.MINT_SOFT,
                hover_color=k.BORDER, text_color=k.MINT_DARK,
                font=k.make_font(10, True),
            ).pack(anchor="w", padx=14, pady=(0, 8))

        # Action buttons row: Edit Profile & Saved Wishlist
        wish_lbl = (f"Wishlist ({len(wishlist_ids)})"
                    if len(wishlist_ids) > 0 else "Saved Wishlist")
        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=14, pady=(2, 14))
        ctk.CTkButton(
            btn_row, text="Edit Profile",
            command=lambda: self.app.open_page("edit_profile"),
            height=32, corner_radius=14, fg_color=k.BLUE,
            hover_color=k.BLUE_DARK, text_color=k.WHITE,
            font=k.make_font(12, True),
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(
            btn_row, text=wish_lbl,
            command=lambda: self.app.open_page("wishlist"),
            height=32, corner_radius=14, fg_color=k.PINK_SOFT,
            hover_color=k.BORDER, text_color=k.PINK_DARK,
            font=k.make_font(12, True),
        ).pack(side="left", fill="x", expand=True, padx=(6, 0))

    def build_stats_and_shortcuts(self, owned, joined, wishlist_ids, reminders):
        # 3-Column Summary Card
        stats_card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.WHITE)
        stats_card.pack(fill="x", padx=(14, 6), pady=(0, 10))

        total_clubs = len(owned) + len(joined)
        specs = [
            ("CLUBS", str(total_clubs), k.BLUE),
            ("WISHLIST", str(len(wishlist_ids)), k.PINK_DARK),
            ("REMINDERS", str(len(reminders)), k.MINT_DARK),
        ]
        for idx, (s_lbl, s_val, s_col) in enumerate(specs):
            col = ctk.CTkFrame(stats_card, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True, pady=8)
            ctk.CTkLabel(
                col, text=s_val, font=k.make_font(16, True), text_color=s_col,
            ).pack()
            ctk.CTkLabel(
                col, text=s_lbl, font=k.make_font(9, True), text_color=k.GRAY,
            ).pack()
            if idx < 2:
                ctk.CTkFrame(
                    stats_card, width=1, height=28, fg_color=k.DIVIDER
                ).pack(side="left")

        # Primary Create Community CTA button
        k.Button3D(
            self.scroll, "+ Create a New Community",
            lambda: self.app.open_page("create"), width=338, height=40,
            color=k.ORANGE, edge_color=k.ORANGE_DARK, font_size=13,
        ).pack(padx=(14, 6), pady=(0, 8))

        # Quick Explore & Nearby Shortcuts
        quick_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        quick_row.pack(fill="x", padx=(14, 6), pady=(0, 12))
        ctk.CTkButton(
            quick_row, text="Explore Clubs",
            command=lambda: self.app.open_page("explore"),
            height=30, corner_radius=13, fg_color=k.BLUE_SOFT,
            hover_color=k.BORDER, text_color=k.BLUE,
            font=k.make_font(11, True),
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))
        ctk.CTkButton(
            quick_row, text="Nearby Radar",
            command=lambda: self.app.open_page("nearby"),
            height=30, corner_radius=13, fg_color=k.MINT_SOFT,
            hover_color=k.BORDER, text_color=k.MINT_DARK,
            font=k.make_font(11, True),
        ).pack(side="left", fill="x", expand=True, padx=(4, 0))

    def build_owned_section(self, owned):
        ctk.CTkLabel(
            self.scroll, text=f"Owned Communities ({len(owned)}/{owner.MAX_COMMUNITIES})",
            font=k.make_font(14, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=16, pady=(2, 6))

        if len(owned) == 0:
            empty_card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.SURFACE)
            empty_card.pack(fill="x", padx=(14, 6), pady=(0, 12))
            ctk.CTkLabel(
                empty_card, text="You haven't created any community yet.",
                font=k.make_font(12, True), text_color=k.TEXT, anchor="w",
            ).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(
                empty_card,
                text=f"Build your own club and manage up to {owner.MAX_COMMUNITIES} communities.",
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
                wraplength=302, justify="left",
            ).pack(anchor="w", padx=14, pady=(0, 10))
            return

        for comm in owned:
            MyCommunityCard(
                self.scroll, comm, comm.status, is_owner=True, app=self.app
            ).pack(fill="x", padx=(14, 6), pady=(0, 8))

    def build_joined_section(self, joined):
        ctk.CTkLabel(
            self.scroll, text=f"Joined & Requests ({len(joined)})",
            font=k.make_font(14, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=16, pady=(6, 6))

        if len(joined) == 0:
            empty_card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.SURFACE)
            empty_card.pack(fill="x", padx=(14, 6), pady=(0, 10))
            ctk.CTkLabel(
                empty_card,
                text="You haven't joined any community yet.\nExplore communities to find your circle!",
                font=k.make_font(12), text_color=k.GRAY, anchor="w", justify="left",
            ).pack(anchor="w", padx=14, pady=12)
            return

        for (comm, status) in joined:
            MyCommunityCard(
                self.scroll, comm, status, is_owner=False, app=self.app
            ).pack(fill="x", padx=(14, 6), pady=(0, 8))

    def build_reminders_section(self, reminders):
        ctk.CTkLabel(
            self.scroll, text=f"Upcoming Session Reminders ({len(reminders)})",
            font=k.make_font(14, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=16, pady=(8, 6))

        if len(reminders) == 0:
            empty_card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.SURFACE)
            empty_card.pack(fill="x", padx=(14, 6), pady=(0, 10))
            ctk.CTkLabel(
                empty_card,
                text="No session reminders set yet.\nOpen any community's Schedule tab to save an event!",
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
                justify="left", wraplength=302,
            ).pack(anchor="w", padx=14, pady=10)
            return

        for (sched, comm) in reminders:
            card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.WHITE)
            card.pack(fill="x", padx=(14, 6), pady=(0, 8))

            col = ctk.CTkFrame(card, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=10)

            day_lbl = logic.short_day(sched["date"])
            badge_txt = f"{day_lbl}, {sched['date']}" if day_lbl != "-" else sched["date"]
            ctk.CTkLabel(
                col, text=badge_txt, height=20, corner_radius=10,
                fg_color=k.MINT_SOFT, text_color=k.MINT_DARK,
                font=k.make_font(10, True), padx=8,
            ).pack(anchor="w", pady=(0, 3))

            ctk.CTkLabel(
                col, text=cards.truncate(sched["title"], 24),
                font=k.make_font(12, True), text_color=k.TEXT, anchor="w",
            ).pack(anchor="w")
            ctk.CTkLabel(
                col, text=f"{cards.truncate(comm.name, 18)} • {sched['time']}",
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
            ).pack(anchor="w")

            ctk.CTkButton(
                card, text="Open",
                command=lambda cid=comm.id: self.app.open_page("detail", community_id=cid),
                width=58, height=28, corner_radius=14, fg_color=k.BLUE_SOFT,
                hover_color=k.BORDER, text_color=k.BLUE,
                font=k.make_font(11, True),
            ).pack(side="right", padx=(4, 12))


# ---------- Edit Profile Page ----------

class EditProfilePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        user = app.active_account
        profile = storage.get_profile(user.id)
        self.selected_interests = auth.parse_interests(profile.get("interests", "-"))
        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=66, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=22)

        ctk.CTkLabel(
            self, text="Edit Profile", font=k.make_font(20, True),
            text_color=k.TEXT,
        ).place(x=92, y=23)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=610, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=64)

        make_label(self.scroll, "Short Bio (max 160 chars)").pack(
            anchor="w", padx=18, pady=(8, 4)
        )
        self.bio_entry = make_entry(
            self.scroll, width=326, placeholder="Tell others about your hobbies..."
        )
        if profile.get("bio", "-") != "-":
            self.bio_entry.insert(0, profile["bio"])
        self.bio_entry.pack(anchor="w", padx=18, pady=(0, 10))

        make_label(self.scroll, "Home City (used for Nearby & Recommendations)").pack(
            anchor="w", padx=18, pady=(2, 4)
        )
        self.city_menu = make_dropdown(
            self.scroll, locations.city_list(),
            profile.get("city", locations.DEFAULT_CITY), width=326,
        )
        self.city_menu.pack(anchor="w", padx=18, pady=(0, 10))

        make_label(self.scroll, "Instagram Handle (optional)").pack(
            anchor="w", padx=18, pady=(2, 4)
        )
        self.ig_entry = make_entry(self.scroll, width=326, placeholder="@username")
        if profile.get("instagram", "-") != "-":
            self.ig_entry.insert(0, profile["instagram"])
        self.ig_entry.pack(anchor="w", padx=18, pady=(0, 10))

        make_label(self.scroll, "Other Social / Link (optional)").pack(
            anchor="w", padx=18, pady=(2, 4)
        )
        self.other_entry = make_entry(
            self.scroll, width=326, placeholder="e.g. GitHub / LinkedIn / TikTok"
        )
        if profile.get("social_other", "-") != "-":
            self.other_entry.insert(0, profile["social_other"])
        self.other_entry.pack(anchor="w", padx=18, pady=(0, 12))

        make_label(self.scroll, "Your Interests (tap to toggle)").pack(
            anchor="w", padx=18, pady=(2, 6)
        )
        self.interest_chips = {}
        grid_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        grid_frame.pack(fill="x", padx=16, pady=(0, 14))

        for i in range(len(owner.CATEGORIES)):
            cat = owner.CATEGORIES[i]
            row_idx = i // 3
            col_idx = i % 3
            chip = k.Chip(
                grid_frame, cat, lambda c=cat: self.toggle_interest(c),
                active=(cat in self.selected_interests), width=102,
            )
            chip.grid(row=row_idx, column=col_idx, padx=3, pady=4)
            self.interest_chips[cat] = chip

        self.error_label = ctk.CTkLabel(
            self.scroll, text="", font=k.make_font(12), text_color=k.RED,
            wraplength=320,
        )
        self.error_label.pack(pady=(2, 6))

        k.Button3D(
            self.scroll, "Save Profile", self.handle_save, width=326, height=42,
        ).pack(anchor="w", padx=18, pady=(4, 24))

    def toggle_interest(self, category):
        if category in self.selected_interests:
            self.selected_interests.remove(category)
        else:
            self.selected_interests.append(category)
        self.interest_chips[category].set_active(category in self.selected_interests)

    def handle_save(self):
        ok, msg = auth.update_profile(
            self.app.active_account.id,
            self.bio_entry.get(),
            self.city_menu.get(),
            self.ig_entry.get(),
            self.other_entry.get(),
            self.selected_interests,
        )
        if ok:
            k.show_popup(
                self, "Profile Saved!", msg,
                command=self.app.go_back, kind="success",
            )
        else:
            self.error_label.configure(text=msg)


# ---------- Create / Edit Community Page ----------

class CreateCommunityPage(ctk.CTkFrame):
    def __init__(self, master, app, community_id=""):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.edit_target = (storage.find_community_by_id(community_id)
                            if community_id != "" else None)
        self.is_edit = self.edit_target is not None
        self.is_admin = auth.is_admin(app.active_account)
        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=66, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=22)

        page_title = "Edit Community" if self.is_edit else "Create Community"
        ctk.CTkLabel(
            self, text=page_title, font=k.make_font(19, True), text_color=k.TEXT,
        ).place(x=92, y=23)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=612, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=64)

        # Pre-check owner eligibility in Create mode (for non-admin)
        if not self.is_edit and not self.is_admin:
            blocked = owner.can_create_community(app.active_account)
            if blocked != "":
                warn = k.Card(self.scroll, border_color=k.RED, fill_color=k.RED_SOFT)
                warn.pack(fill="x", padx=(16, 8), pady=(10, 12))
                ctk.CTkLabel(
                    warn, text=blocked, font=k.make_font(12, True),
                    text_color=k.RED, wraplength=300, justify="left",
                ).pack(padx=14, pady=12)

        c = self.edit_target

        make_label(self.scroll, "Community Name (5–40 chars)").pack(
            anchor="w", padx=18, pady=(8, 4)
        )
        self.name_entry = make_entry(
            self.scroll, width=326, placeholder="e.g. Surabaya Python Club"
        )
        if c:
            self.name_entry.insert(0, c.name)
        self.name_entry.pack(anchor="w", padx=18, pady=(0, 8))

        # Category + Level side by side
        row1 = ctk.CTkFrame(self.scroll, fg_color="transparent", width=326, height=62)
        row1.pack(anchor="w", padx=18, pady=(0, 8))
        row1.pack_propagate(False)

        left1 = ctk.CTkFrame(row1, fg_color="transparent")
        left1.pack(side="left", padx=(0, 10))
        make_label(left1, "Category").pack(anchor="w", pady=(0, 4))
        self.cat_menu = make_dropdown(
            left1, owner.CATEGORIES, c.category if c else owner.CATEGORIES[0], width=158
        )
        self.cat_menu.pack()

        right1 = ctk.CTkFrame(row1, fg_color="transparent")
        right1.pack(side="left")
        make_label(right1, "Level").pack(anchor="w", pady=(0, 4))
        self.level_menu = make_dropdown(
            right1, owner.LEVELS, c.level if c else owner.LEVELS[0], width=158
        )
        self.level_menu.pack()

        make_label(self.scroll, "Main Activity").pack(anchor="w", padx=18, pady=(0, 4))
        self.activity_entry = make_entry(
            self.scroll, width=326, placeholder="e.g. Weekend cycling & coffee"
        )
        if c:
            self.activity_entry.insert(0, c.activity)
        self.activity_entry.pack(anchor="w", padx=18, pady=(0, 8))

        make_label(self.scroll, "Description (min. 30 chars)").pack(
            anchor="w", padx=18, pady=(0, 4)
        )
        self.desc_box = ctk.CTkTextbox(
            self.scroll, width=326, height=84, corner_radius=14,
            border_width=2, border_color=k.BORDER, fg_color=k.WHITE,
            text_color=k.TEXT, font=k.make_font(13),
        )
        if c:
            self.desc_box.insert("1.0", c.description)
        self.desc_box.pack(anchor="w", padx=18, pady=(0, 8))

        # City dropdown + optional custom city & coordinates
        make_label(self.scroll, "City").pack(anchor="w", padx=18, pady=(0, 4))
        city_vals = locations.city_list()
        default_city = c.city if (c and c.city in city_vals) else locations.DEFAULT_CITY
        self.city_menu = make_dropdown(self.scroll, city_vals, default_city, width=326)
        self.city_menu.pack(anchor="w", padx=18, pady=(0, 8))

        make_label(self.scroll, "Custom City / Lat / Lon (optional)").pack(
            anchor="w", padx=18, pady=(0, 4)
        )
        coord_row = ctk.CTkFrame(self.scroll, fg_color="transparent", width=326, height=40)
        coord_row.pack(anchor="w", padx=18, pady=(0, 8))
        coord_row.pack_propagate(False)
        self.custom_city_entry = make_entry(coord_row, width=116, placeholder="City")
        self.custom_city_entry.pack(side="left", padx=(0, 6))
        self.lat_entry = make_entry(coord_row, width=100, placeholder="Lat")
        self.lat_entry.pack(side="left", padx=(0, 6))
        self.lon_entry = make_entry(coord_row, width=98, placeholder="Lon")
        self.lon_entry.pack(side="left")
        if c and c.city not in city_vals:
            self.custom_city_entry.insert(0, c.city)
            self.lat_entry.insert(0, str(c.lat))
            self.lon_entry.insert(0, str(c.lon))

        # Min Age + Member Capacity side by side
        row2 = ctk.CTkFrame(self.scroll, fg_color="transparent", width=326, height=62)
        row2.pack(anchor="w", padx=18, pady=(0, 8))
        row2.pack_propagate(False)

        left2 = ctk.CTkFrame(row2, fg_color="transparent")
        left2.pack(side="left", padx=(0, 10))
        make_label(left2, "Min. Age").pack(anchor="w", pady=(0, 4))
        self.age_menu = make_dropdown(
            left2, owner.AGE_OPTIONS, str(c.min_age) if c else "15", width=158
        )
        self.age_menu.pack()

        right2 = ctk.CTkFrame(row2, fg_color="transparent")
        right2.pack(side="left")
        make_label(right2, "Max Members").pack(anchor="w", pady=(0, 4))
        cap_vals = owner.CAPACITY_OPTIONS[:]
        if c and str(c.max_members) not in cap_vals:
            cap_vals.append(str(c.max_members))
        self.cap_menu = make_dropdown(
            right2, cap_vals, str(c.max_members) if c else "30", width=158
        )
        self.cap_menu.pack()

        # Routine schedule
        make_label(self.scroll, "Routine Schedule (optional)").pack(
            anchor="w", padx=18, pady=(0, 4)
        )
        self.routine_entry = make_entry(
            self.scroll, width=326, placeholder="e.g. Every Sunday, 06.30"
        )
        if c and c.routine_schedule != "-":
            self.routine_entry.insert(0, c.routine_schedule)
        self.routine_entry.pack(anchor="w", padx=18, pady=(0, 8))

        # Custom Banner image path (optional)
        make_label(self.scroll, "Banner Image File (optional)").pack(
            anchor="w", padx=18, pady=(0, 4)
        )
        ban_row = ctk.CTkFrame(self.scroll, fg_color="transparent", width=326, height=40)
        ban_row.pack(anchor="w", padx=18, pady=(0, 10))
        ban_row.pack_propagate(False)
        self.banner_entry = make_entry(
            ban_row, width=240, placeholder="Auto / choose image..."
        )
        if c and c.banner_key not in ("", "-", c.id):
            self.banner_entry.insert(0, c.banner_key)
        self.banner_entry.pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            ban_row, text="Browse", command=self.browse_banner, width=80,
            height=40, corner_radius=14, fg_color=k.BLUE_SOFT,
            hover_color=k.BORDER, text_color=k.BLUE, font=k.make_font(12, True),
        ).pack(side="left")

        # Admin status override in Edit mode
        self.status_menu = None
        if self.is_edit and self.is_admin:
            make_label(self.scroll, "Admin Status Override").pack(
                anchor="w", padx=18, pady=(0, 4)
            )
            self.status_menu = make_dropdown(
                self.scroll, ["approved", "pending", "rejected"],
                c.status, width=326,
            )
            self.status_menu.pack(anchor="w", padx=18, pady=(0, 10))

        # Optional first event in Create mode
        self.ev_date = None
        if not self.is_edit:
            ev_card = k.Card(self.scroll, border_color=k.BORDER, fill_color=k.SURFACE)
            ev_card.pack(fill="x", padx=(16, 8), pady=(4, 10))
            ctk.CTkLabel(
                ev_card, text="First Upcoming Event (Optional)",
                font=k.make_font(12, True), text_color=k.BLUE, anchor="w",
            ).pack(anchor="w", padx=12, pady=(10, 6))

            dt_row = ctk.CTkFrame(ev_card, fg_color="transparent")
            dt_row.pack(fill="x", padx=12, pady=(0, 6))
            self.ev_date = make_entry(dt_row, width=154, placeholder="YYYY-MM-DD")
            self.ev_date.pack(side="left", padx=(0, 6))
            self.ev_time = make_entry(dt_row, width=136, placeholder="HH.MM")
            self.ev_time.pack(side="left")

            self.ev_title = make_entry(ev_card, width=296, placeholder="Event title")
            self.ev_title.pack(padx=12, pady=(0, 6))
            self.ev_place = make_entry(ev_card, width=296, placeholder="Location")
            self.ev_place.pack(padx=12, pady=(0, 12))

        self.error_label = ctk.CTkLabel(
            self.scroll, text="", font=k.make_font(12), text_color=k.RED,
            wraplength=324, justify="center",
        )
        self.error_label.pack(pady=(2, 6))

        btn_label = "Save Changes" if self.is_edit else "Submit Community"
        k.Button3D(
            self.scroll, btn_label, self.handle_submit, width=326, height=42,
        ).pack(anchor="w", padx=18, pady=(4, 10))

        ctk.CTkButton(
            self.scroll, text="Cancel", command=self.app.go_back, width=100,
            height=30, fg_color="transparent", hover_color=k.BLUE_SOFT,
            text_color=k.GRAY, font=k.make_font(13, True),
        ).pack(pady=(0, 24))

    def browse_banner(self):
        path = filedialog.askopenfilename(
            title="Select Community Banner Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp")],
        )
        if path:
            self.banner_entry.delete(0, "end")
            self.banner_entry.insert(0, path)

    def handle_submit(self):
        name = self.name_entry.get()
        category = self.cat_menu.get()
        level = self.level_menu.get()
        activity = self.activity_entry.get()
        description = self.desc_box.get("1.0", "end").strip()
        city = self.custom_city_entry.get().strip() or self.city_menu.get()
        custom_lat = self.lat_entry.get().strip()
        custom_lon = self.lon_entry.get().strip()
        min_age = self.age_menu.get()
        capacity = self.cap_menu.get()
        routine = self.routine_entry.get()
        banner = self.banner_entry.get()

        if self.is_edit:
            status_val = self.status_menu.get() if self.status_menu else ""
            ok, msg = owner.update_community(
                self.edit_target.id, name, category, activity, description,
                city, level, min_age, capacity, routine, banner,
                status=status_val, custom_lat=custom_lat, custom_lon=custom_lon,
            )
        else:
            first_event = None
            if self.ev_date is not None:
                first_event = (
                    self.ev_date.get(), self.ev_time.get(),
                    self.ev_title.get(), self.ev_place.get(),
                )
            ok, msg = owner.create_community(
                self.app.active_account, name, category, activity, description,
                city, level, min_age, capacity, routine, banner,
                custom_lat=custom_lat, custom_lon=custom_lon,
                initial_event=first_event, is_admin=self.is_admin,
            )

        if ok:
            k.show_popup(
                self, "Success!", msg, command=self.app.go_back, kind="success",
            )
        else:
            self.error_label.configure(text=msg)


# ---------- Owner Dashboard (6 Tabs) ----------

class OwnerDashboardPage(ctk.CTkFrame):
    def __init__(self, master, app, community_id="", initial_tab="requests"):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.community = storage.find_community_by_id(community_id)
        self.active_tab = initial_tab
        illustrations.attach_page_bg(self, variant="default")

        if self.community is None:
            ctk.CTkLabel(self, text="Community not found.",
                         font=k.make_font(15, True), text_color=k.TEXT).place(
                relx=0.5, rely=0.45, anchor="center"
            )
            k.Button3D(self, "Go Back", self.app.go_back, width=180).place(
                relx=0.5, rely=0.55, anchor="center"
            )
            return

        # Top bar
        ctk.CTkButton(
            self, text="← Back", command=self.app.go_back, width=66, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=18)

        ctk.CTkButton(
            self, text="Edit Info",
            command=lambda: self.app.open_page("create", community_id=self.community.id),
            width=74, height=30, corner_radius=15, fg_color=k.ORANGE_SOFT,
            hover_color=k.BORDER, text_color=k.ORANGE_DARK,
            font=k.make_font(12, True),
        ).place(x=304, y=18, anchor="ne")

        ctk.CTkButton(
            self, text="View",
            command=lambda: self.app.open_page("detail", community_id=self.community.id),
            width=58, height=30, corner_radius=15, fg_color=k.BLUE_SOFT,
            hover_color=k.BORDER, text_color=k.BLUE,
            font=k.make_font(12, True),
        ).place(x=368, y=18, anchor="ne")

        # Community title + status pill
        ctk.CTkLabel(
            self, text=cards.truncate(self.community.name, 26),
            font=k.make_font(18, True), text_color=k.TEXT, anchor="w",
        ).place(x=18, y=58)
        make_status_pill(self, self.community.status).place(x=362, y=62, anchor="ne")

        # 6-tab grid (2 rows x 3 buttons)
        tabs_frame = ctk.CTkFrame(self, fg_color="transparent")
        tabs_frame.place(x=16, y=94)
        self.tab_buttons = {}
        tab_specs = [
            ("requests", "Requests"),
            ("codes", "Codes"),
            ("schedule", "Schedule"),
            ("news", "News"),
            ("photos", "Photos"),
            ("stats", "Stats"),
        ]
        for idx in range(len(tab_specs)):
            key, label = tab_specs[idx]
            btn = k.Chip(
                tabs_frame, label, lambda k_name=key: self.select_tab(k_name),
                active=(key == self.active_tab), width=110,
            )
            btn.grid(row=idx // 3, column=idx % 3, padx=3, pady=3)
            self.tab_buttons[key] = btn

        # Tab body
        self.body = ctk.CTkScrollableFrame(
            self, width=364, height=496, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.body.place(x=0, y=174)
        self.render_tab()

    def select_tab(self, tab_key):
        self.active_tab = tab_key
        for (k_name, btn) in self.tab_buttons.items():
            btn.set_active(k_name == tab_key)
        self.render_tab()

    def refresh_current(self):
        self.community = storage.find_community_by_id(self.community.id)
        self.render_tab()

    def render_tab(self):
        for child in self.body.winfo_children():
            child.destroy()

        if self.active_tab == "requests":
            self.render_requests()
        elif self.active_tab == "codes":
            self.render_codes()
        elif self.active_tab == "schedule":
            self.render_schedule()
        elif self.active_tab == "news":
            self.render_news()
        elif self.active_tab == "photos":
            self.render_photos()
        elif self.active_tab == "stats":
            self.render_stats()

    def render_requests(self):
        items = owner.pending_requests(self.community.id)
        if len(items) == 0:
            ctk.CTkLabel(
                self.body, text="No pending join requests right now.",
                font=k.make_font(13), text_color=k.GRAY,
            ).pack(pady=(90, 0))
            return

        for (req, applicant) in items:
            card = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
            card.pack(fill="x", padx=(14, 6), pady=(6, 4))

            ctk.CTkLabel(
                card, text=f"{applicant.full_name} (@{applicant.username})",
                font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
            ).pack(anchor="w", padx=14, pady=(12, 2))
            ctk.CTkLabel(
                card, text=req["reason"], font=k.make_font(12),
                text_color=k.GRAY, anchor="w", justify="left", wraplength=296,
            ).pack(anchor="w", padx=14, pady=(0, 10))

            row = ctk.CTkFrame(card, fg_color="transparent", height=36)
            row.pack(fill="x", padx=14, pady=(0, 12))
            k.Button3D(
                row, "Accept", lambda rid=req["id"]: self.handle_req(rid, True),
                width=142, height=32, edge=4, color=k.MINT,
                edge_color=k.MINT_DARK, parent_bg=k.SURFACE, font_size=12,
            ).pack(side="left", padx=(0, 8))
            k.Button3D(
                row, "Decline", lambda rid=req["id"]: self.handle_req(rid, False),
                width=142, height=32, edge=4, color=k.RED,
                edge_color=k.RED_DARK, parent_bg=k.SURFACE, font_size=12,
            ).pack(side="left")

    def handle_req(self, request_id, approve):
        ok, reply = notifications.handle_request(request_id, approve)
        k.show_popup(
            self, "Request Updated" if ok else "Action Blocked", reply,
            kind="success" if ok else "error",
        )
        self.refresh_current()

    def render_codes(self):
        k.Button3D(
            self.body, "+ Generate New Member Code", self.generate_code,
            width=332, height=40, color=k.BLUE, edge_color=k.BLUE_DARK,
            font_size=13,
        ).pack(padx=(14, 6), pady=(6, 12))

        codes = owner.code_list(self.community.id)
        if len(codes) == 0:
            ctk.CTkLabel(
                self.body,
                text="No member codes generated yet.\nShare generated codes with offline members.",
                font=k.make_font(12), text_color=k.GRAY, justify="center",
            ).pack(pady=(50, 0))
            return

        for (code, used_by) in codes:
            card = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
            card.pack(fill="x", padx=(14, 6), pady=(0, 6))
            ctk.CTkLabel(
                card, text=code, font=k.make_font(14, True), text_color=k.BLUE,
            ).pack(side="left", padx=14, pady=10)
            status_txt = f"Used by {used_by}" if used_by != "" else "Available"
            status_col = k.GRAY if used_by != "" else k.MINT_DARK
            ctk.CTkLabel(
                card, text=status_txt, font=k.make_font(12, True),
                text_color=status_col,
            ).pack(side="right", padx=14, pady=10)

    def generate_code(self):
        code = membership.create_code(self.community)
        k.show_popup(
            self, "Code Generated!",
            f"New member code: {code}\nShare this code with your offline member.",
            kind="success",
        )
        self.refresh_current()

    def render_schedule(self):
        form = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
        form.pack(fill="x", padx=(14, 6), pady=(6, 12))
        ctk.CTkLabel(
            form, text="Add New Activity Schedule", font=k.make_font(13, True),
            text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=12, pady=(10, 6))

        dt_row = ctk.CTkFrame(form, fg_color="transparent")
        dt_row.pack(fill="x", padx=12, pady=(0, 6))
        self.s_date = make_entry(dt_row, width=156, placeholder="YYYY-MM-DD")
        self.s_date.pack(side="left", padx=(0, 6))
        self.s_time = make_entry(dt_row, width=136, placeholder="HH.MM")
        self.s_time.pack(side="left")

        self.s_title = make_entry(form, width=298, placeholder="Event title (min. 3 chars)")
        self.s_title.pack(padx=12, pady=(0, 6))
        self.s_place = make_entry(form, width=298, placeholder="Venue / meeting point")
        self.s_place.pack(padx=12, pady=(0, 8))

        k.Button3D(
            form, "Add to Schedule", self.submit_schedule, width=298, height=36,
            edge=4, parent_bg=k.SURFACE, font_size=13,
        ).pack(padx=12, pady=(0, 12))

        schedules = storage.read_schedules(self.community.id)
        if len(schedules) == 0:
            ctk.CTkLabel(self.body, text="No schedules created yet.",
                         font=k.make_font(12), text_color=k.GRAY).pack(pady=18)
            return

        for sched in schedules:
            card = k.Card(self.body)
            card.pack(fill="x", padx=(14, 6), pady=(0, 6))
            col = ctk.CTkFrame(card, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(
                col, text=sched["title"], font=k.make_font(13, True),
                text_color=k.TEXT, anchor="w",
            ).pack(anchor="w")
            ctk.CTkLabel(
                col, text=f'{sched["date"]} • {sched["time"]} • {sched["place"]}',
                font=k.make_font(11), text_color=k.GRAY, anchor="w",
                wraplength=220, justify="left",
            ).pack(anchor="w")
            ctk.CTkButton(
                card, text="Delete",
                command=lambda sid=sched["id"]: self.delete_schedule(sid),
                width=58, height=26, corner_radius=13, fg_color=k.RED_SOFT,
                hover_color=k.BORDER, text_color=k.RED,
                font=k.make_font(11, True),
            ).pack(side="right", padx=10)

    def submit_schedule(self):
        ok, msg = owner.add_schedule(
            self.community.id, self.s_date.get(), self.s_time.get(),
            self.s_title.get(), self.s_place.get(),
        )
        k.show_popup(
            self, "Schedule" if ok else "Check Input", msg,
            kind="success" if ok else "error",
        )
        if ok:
            self.refresh_current()

    def delete_schedule(self, schedule_id):
        storage.delete_schedule(schedule_id)
        self.refresh_current()

    def render_news(self):
        form = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
        form.pack(fill="x", padx=(14, 6), pady=(6, 12))
        ctk.CTkLabel(
            form, text="Post Announcement to All Members",
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=12, pady=(10, 6))
        self.news_box = ctk.CTkTextbox(
            form, width=298, height=74, corner_radius=12, border_width=2,
            border_color=k.BORDER, fg_color=k.WHITE, text_color=k.TEXT,
            font=k.make_font(12),
        )
        self.news_box.pack(padx=12, pady=(0, 8))
        k.Button3D(
            form, "Send Announcement", self.submit_news, width=298, height=36,
            edge=4, color=k.ORANGE, edge_color=k.ORANGE_DARK,
            parent_bg=k.SURFACE, font_size=13,
        ).pack(padx=12, pady=(0, 12))

        items = storage.read_announcements(self.community.id)
        if len(items) == 0:
            ctk.CTkLabel(self.body, text="No announcements posted yet.",
                         font=k.make_font(12), text_color=k.GRAY).pack(pady=18)
            return

        for item in items:
            card = k.Card(self.body)
            card.pack(fill="x", padx=(14, 6), pady=(0, 6))
            ctk.CTkLabel(
                card, text=notifications.relative_time(item["created_at"]),
                font=k.make_font(11, True), text_color=k.BLUE, anchor="w",
            ).pack(anchor="w", padx=12, pady=(8, 2))
            ctk.CTkLabel(
                card, text=item["content"], font=k.make_font(12),
                text_color=k.TEXT, anchor="w", justify="left", wraplength=296,
            ).pack(anchor="w", padx=12, pady=(0, 10))

    def submit_news(self):
        ok, msg = owner.add_announcement(
            self.community, self.news_box.get("1.0", "end").strip()
        )
        k.show_popup(
            self, "Announcement" if ok else "Check Input", msg,
            kind="success" if ok else "error",
        )
        if ok:
            self.refresh_current()

    def render_photos(self):
        form = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
        form.pack(fill="x", padx=(14, 6), pady=(6, 12))
        ctk.CTkLabel(
            form, text="Add Community Photo", font=k.make_font(13, True),
            text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=12, pady=(10, 6))

        self.p_title = make_entry(form, width=298, placeholder="Photo title (min. 3 chars)")
        self.p_title.pack(padx=12, pady=(0, 6))
        self.p_caption = make_entry(form, width=298, placeholder="Caption (optional)")
        self.p_caption.pack(padx=12, pady=(0, 6))

        path_row = ctk.CTkFrame(form, fg_color="transparent")
        path_row.pack(fill="x", padx=12, pady=(0, 8))
        self.p_path = make_entry(path_row, width=216, placeholder="Image file (optional)")
        self.p_path.pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            path_row, text="Browse", command=self.browse_photo, width=76,
            height=40, corner_radius=14, fg_color=k.BLUE_SOFT,
            hover_color=k.BORDER, text_color=k.BLUE, font=k.make_font(12, True),
        ).pack(side="left")

        k.Button3D(
            form, "Add to Gallery", self.submit_photo, width=298, height=36,
            edge=4, color=k.MINT, edge_color=k.MINT_DARK,
            parent_bg=k.SURFACE, font_size=13,
        ).pack(padx=12, pady=(0, 12))

        photos = storage.read_photos(self.community.id)
        if len(photos) == 0:
            ctk.CTkLabel(self.body, text="No gallery photos yet.",
                         font=k.make_font(12), text_color=k.GRAY).pack(pady=16)
            return

        for item in photos:
            card = k.Card(self.body)
            card.pack(fill="x", padx=(14, 6), pady=(0, 6))
            col = ctk.CTkFrame(card, fg_color="transparent")
            col.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(
                col, text=item["title"], font=k.make_font(13, True),
                text_color=k.TEXT, anchor="w",
            ).pack(anchor="w")
            if item["caption"] != "-":
                ctk.CTkLabel(
                    col, text=cards.truncate(item["caption"], 42),
                    font=k.make_font(11), text_color=k.GRAY, anchor="w",
                ).pack(anchor="w")
            ctk.CTkButton(
                card, text="Delete",
                command=lambda pid=item["id"]: self.delete_photo(pid),
                width=58, height=26, corner_radius=13, fg_color=k.RED_SOFT,
                hover_color=k.BORDER, text_color=k.RED,
                font=k.make_font(11, True),
            ).pack(side="right", padx=10)

    def browse_photo(self):
        path = filedialog.askopenfilename(
            title="Select Gallery Photo",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp")],
        )
        if path:
            self.p_path.delete(0, "end")
            self.p_path.insert(0, path)

    def submit_photo(self):
        ok, msg = owner.add_photo(
            self.community.id, self.p_title.get(),
            self.p_caption.get(), self.p_path.get(),
        )
        k.show_popup(
            self, "Gallery" if ok else "Check Input", msg,
            kind="success" if ok else "error",
        )
        if ok:
            self.refresh_current()

    def delete_photo(self, photo_id):
        storage.delete_photo(photo_id)
        self.refresh_current()

    def render_stats(self):
        st = owner.community_stats(self.community)

        # Capacity card
        cap_card = k.Card(self.body, border_color=k.BORDER, fill_color=k.SURFACE)
        cap_card.pack(fill="x", padx=(14, 6), pady=(6, 10))
        ctk.CTkLabel(
            cap_card,
            text=f"Member Capacity: {st['members']} / {st['max_members']}",
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w",
        ).pack(anchor="w", padx=14, pady=(12, 6))
        k.ProgressBar(
            cap_card, value=st["fill_ratio"],
            color=k.RED if st["fill_ratio"] >= 1.0 else k.MINT, width=296,
        ).pack(padx=14, pady=(0, 12))

        ctk.CTkLabel(
            cap_card,
            text=f"Member Codes Used: {st['codes_used']} / {st['codes_total']} "
                 f"({st['codes_unused']} available)",
            font=k.make_font(12, True), text_color=k.BLUE, anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 6))
        k.ProgressBar(
            cap_card, value=st["code_ratio"], color=k.BLUE, width=296,
        ).pack(padx=14, pady=(0, 14))

        # Summary grid (2 x 3 tiles)
        grid = ctk.CTkFrame(self.body, fg_color="transparent")
        grid.pack(padx=12, pady=(0, 14))
        metrics = [
            ("Pending", str(st["pending_requests"]), k.ORANGE),
            ("Upcoming", str(st["upcoming_schedules"]), k.BLUE),
            ("News", str(st["announcements"]), k.MINT_DARK),
            ("Photos", str(st["photos"]), k.PINK_DARK),
            ("Chat Msgs", str(st["messages"]), k.BLUE_DARK),
            ("Min. Age", f"{self.community.min_age}+", k.TEXT),
        ]
        for idx in range(len(metrics)):
            lbl, val, col = metrics[idx]
            box = k.Card(grid, border_color=k.BORDER, fill_color=k.WHITE)
            box.configure(width=106, height=68)
            box.grid_propagate(False)
            box.grid(row=idx // 3, column=idx % 3, padx=4, pady=4)
            ctk.CTkLabel(box, text=val, font=k.make_font(18, True),
                         text_color=col).place(relx=0.5, y=24, anchor="center")
            ctk.CTkLabel(box, text=lbl, font=k.make_font(11),
                         text_color=k.GRAY).place(relx=0.5, y=48, anchor="center")

        # Danger zone: Delete community
        k.Button3D(
            self.body, "Delete Community", self.confirm_delete,
            width=332, height=40, color=k.RED, edge_color=k.RED_DARK,
            font_size=13,
        ).pack(padx=(14, 6), pady=(6, 20))

    def confirm_delete(self):
        k.show_confirm_popup(
            self, "Delete Community?",
            f'This will permanently remove "{self.community.name}" along with '
            "its schedules, codes, photos, and chat history.",
            confirm_text="Delete Permanently",
            on_confirm=self.do_delete, danger=True,
        )

    def do_delete(self):
        owner.delete_community(self.community.id)
        if auth.is_admin(self.app.active_account):
            self.app.open_page("manage")
        else:
            self.app.open_page("me")


# ---------- Admin Manage All Communities Page ----------

class ManageCommunityCard(k.Card):
    def __init__(self, parent, community, page):
        super().__init__(parent)
        self.community = community
        self.page = page

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(
            top, text=cards.truncate(community.name, 22),
            font=k.make_font(14, True), text_color=k.TEXT,
        ).pack(side="left")
        make_status_pill(top, community.status).pack(side="right")

        ctk.CTkLabel(
            self,
            text=f"{community.id} • {community.category} • {community.city} • "
                 f"{membership.member_count(community.id)}/{community.max_members}",
            font=k.make_font(11), text_color=k.GRAY, anchor="w",
        ).pack(anchor="w", padx=14, pady=(0, 10))

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=14, pady=(0, 12))
        ctk.CTkButton(
            btn_row, text="Edit", command=self.edit_item, width=90, height=28,
            corner_radius=13, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(11, True),
        ).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            btn_row, text="Dashboard", command=self.open_dash, width=96,
            height=28, corner_radius=13, fg_color=k.ORANGE_SOFT,
            hover_color=k.BORDER, text_color=k.ORANGE_DARK,
            font=k.make_font(11, True),
        ).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            btn_row, text="Delete", command=self.confirm_delete, width=82,
            height=28, corner_radius=13, fg_color=k.RED_SOFT,
            hover_color=k.BORDER, text_color=k.RED,
            font=k.make_font(11, True),
        ).pack(side="right")

    def edit_item(self):
        self.page.app.open_page("create", community_id=self.community.id)

    def open_dash(self):
        self.page.app.open_page("dashboard", community_id=self.community.id)

    def confirm_delete(self):
        k.show_confirm_popup(
            self, "Delete Community?",
            f'Remove "{self.community.name}" permanently?',
            confirm_text="Delete", on_confirm=self.do_delete, danger=True,
        )

    def do_delete(self):
        owner.delete_community(self.community.id)
        self.page.load_list()


class ManageCommunitiesPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.status_filter = "all"
        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkButton(
            self, text="← Admin", command=self.app.go_back, width=74, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).place(x=16, y=20)

        ctk.CTkLabel(
            self, text="Manage All", font=k.make_font(19, True), text_color=k.TEXT,
        ).place(x=98, y=21)

        ctk.CTkButton(
            self, text="+ Add", command=lambda: self.app.open_page("create"),
            width=66, height=30, corner_radius=15, fg_color=k.MINT,
            hover_color=k.MINT_DARK, text_color=k.WHITE,
            font=k.make_font(12, True),
        ).place(x=364, y=20, anchor="ne")

        # Status filter chips
        chip_row = ctk.CTkFrame(self, fg_color="transparent")
        chip_row.place(x=16, y=60)
        self.chips = {}
        for (key, lbl, w) in [("all", "All", 54), ("approved", "Approved", 88),
                              ("pending", "Pending", 82), ("rejected", "Rejected", 86)]:
            chip = k.Chip(
                chip_row, lbl, lambda s=key: self.select_status(s),
                active=(key == "all"), width=w,
            )
            chip.pack(side="left", padx=(0, 5))
            self.chips[key] = chip

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=568, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=104)
        self.load_list()

    def select_status(self, key):
        self.status_filter = key
        for (k_name, chip) in self.chips.items():
            chip.set_active(k_name == key)
        self.load_list()

    def load_list(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        items = storage.read_communities()
        filtered = []
        for c in items:
            if self.status_filter == "all" or c.status == self.status_filter:
                filtered.append(c)

        if len(filtered) == 0:
            ctk.CTkLabel(
                self.scroll, text="No communities in this filter.",
                font=k.make_font(13), text_color=k.GRAY,
            ).pack(pady=(90, 0))
            return

        for comm in filtered:
            ManageCommunityCard(self.scroll, comm, self).pack(
                fill="x", padx=(14, 6), pady=(0, 8)
            )