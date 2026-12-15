# pages_a.py - Dinara's pages: Start, Sign In, Sign Up, Admin Panel, and Notifications
import customtkinter as ctk

import admin
import auth
import components as k
import illustrations
import logic
import notifications
import storage
from navigation import BottomNavBar


# List of birth years from 2013 (min age 13 in 2026) down to 1940
def year_list():
    result = []
    year = 2013
    while year >= 1940:
        result.append(str(year))
        year -= 1
    return result


# Zero-padded numbers "01", "02", ... for birth month and day dropdowns
def number_list(limit):
    result = []
    for i in range(1, limit + 1):
        result.append(f"{i:02d}")
    return result


# Standard rounded text entry
def make_entry(parent, mask=None, placeholder=""):
    return ctk.CTkEntry(
        parent, width=320, height=44, corner_radius=16,
        border_width=2, border_color=k.BORDER, fg_color=k.WHITE,
        text_color=k.TEXT, placeholder_text=placeholder,
        placeholder_text_color=k.GRAY_LIGHT,
        font=k.make_font(14), show=mask if mask is not None else "",
    )


# Small bold field label
def make_field_label(parent, text):
    return ctk.CTkLabel(
        parent, text=text, font=k.make_font(13, bold=True),
        text_color=k.GRAY, anchor="w", height=18,
    )


# Blue header illustration (380 x 186)
def make_page_header(parent, title, subtitle):
    img = illustrations.make_header(title, subtitle)
    photo = ctk.CTkImage(light_image=img, dark_image=img, size=(380, 186))
    label = ctk.CTkLabel(parent, image=photo, text="", width=380, height=186)
    label._photo_ref = photo
    return label


# ---------- Start / Onboarding Page ----------

class StartPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        illustrations.attach_page_bg(self, variant="default")

        # Top illustration: pin, category tiles, characters, and curved sheet
        hero_img = illustrations.make_start_hero()
        self._hero_ref = ctk.CTkImage(light_image=hero_img, dark_image=hero_img,
                                      size=(380, 338))
        ctk.CTkLabel(self, image=self._hero_ref, text="", width=380,
                     height=338).place(x=0, y=0)

        # Skip button on top-right
        ctk.CTkButton(
            self, text="Skip", command=self.go_sign_in, width=56, height=26,
            corner_radius=0, fg_color=k.BLUE, hover_color=k.BLUE,
            bg_color=k.BLUE, text_color=k.WHITE, font=k.make_font(14, True),
        ).place(x=366, y=30, anchor="e")

        # Three page indicator dots
        ctk.CTkFrame(self, width=22, height=6, corner_radius=3,
                     fg_color=k.BLUE).place(x=166, y=326)
        ctk.CTkFrame(self, width=6, height=6, corner_radius=3,
                     fg_color=k.BORDER).place(x=195, y=326)
        ctk.CTkFrame(self, width=6, height=6, corner_radius=3,
                     fg_color=k.BORDER).place(x=207, y=326)

        # Title and tagline
        ctk.CTkLabel(
            self, text="Find your circle with\nActiFind",
            font=k.make_font(23, semi=True), text_color=k.TEXT, justify="center",
        ).place(relx=0.5, y=388, anchor="center")

        ctk.CTkLabel(
            self,
            text="Discover communities and local activities across\n"
                 "Indonesia, from cycling to coding. Meet new\n"
                 "friends and join events together!",
            font=k.make_font(13), text_color=k.GRAY, justify="center",
        ).place(relx=0.5, y=468, anchor="center")

        # Round 3D arrow button -> Sign Up
        arrow_img = illustrations.make_arrow_button()
        self._arrow_ref = ctk.CTkImage(light_image=arrow_img, dark_image=arrow_img,
                                       size=(65, 65))
        ctk.CTkButton(
            self, image=self._arrow_ref, text="", command=self.go_sign_up,
            width=65, height=65, corner_radius=0, border_spacing=0,
            hover=False, fg_color="transparent",
        ).place(x=157, y=536)

        # Sign In link
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.place(relx=0.5, y=640, anchor="center")
        ctk.CTkLabel(row, text="Already have an account?",
                     font=k.make_font(14), text_color=k.GRAY).pack(side="left")
        ctk.CTkButton(
            row, text="Sign In", command=self.go_sign_in, width=56,
            fg_color="transparent", hover_color=k.WHITE,
            text_color=k.BLUE, font=k.make_font(14, semi=True),
        ).pack(side="left")

    def go_sign_up(self):
        self.app.show_page(SignUpPage)

    def go_sign_in(self):
        self.app.show_page(SignInPage)


# ---------- Sign In Page ----------

class SignInPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        illustrations.attach_page_bg(self, variant="default")

        make_page_header(self, "Welcome back",
                         "Sign in to keep exploring").place(x=0, y=0)

        make_field_label(self, "Username").place(x=30, y=202)
        self.username_entry = make_entry(self, placeholder="Enter your username")
        self.username_entry.place(x=30, y=226)

        make_field_label(self, "Password").place(x=30, y=284)
        self.password_entry = make_entry(self, mask="•",
                                         placeholder="Enter your password")
        self.password_entry.place(x=30, y=308)
        self.password_entry.bind("<Return>", self.on_enter)

        self.error_label = ctk.CTkLabel(
            self, text="", font=k.make_font(12), text_color=k.RED,
            height=18, wraplength=320,
        )
        self.error_label.place(relx=0.5, y=372, anchor="center")

        k.Button3D(self, "Sign In", self.handle_sign_in, width=320).place(x=30, y=392)

        row = ctk.CTkFrame(self, fg_color="transparent")
        row.place(relx=0.5, y=470, anchor="center")
        ctk.CTkLabel(row, text="Don't have an account?",
                     font=k.make_font(13), text_color=k.GRAY).pack(side="left")
        ctk.CTkButton(
            row, text="Sign Up", command=self.go_sign_up, width=54,
            fg_color="transparent", hover_color=k.WHITE,
            text_color=k.BLUE, font=k.make_font(13, True),
        ).pack(side="left")

        ctk.CTkLabel(
            self,
            text="By signing in, you agree to follow the\nActiFind community guidelines.",
            font=k.make_font(11), text_color=k.GRAY, justify="center",
        ).place(relx=0.5, y=640, anchor="center")

    def on_enter(self, event):
        self.handle_sign_in()

    def handle_sign_in(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if username == "":
            self.error_label.configure(text="Please enter your username")
            return
        if password == "":
            self.error_label.configure(text="Please enter your password")
            return

        user = auth.sign_in(username, password)
        if user is None:
            self.error_label.configure(text="Incorrect username or password")
            return

        self.app.active_account = user
        if auth.is_admin(user):
            self.app.show_page(AdminPage)
        else:
            self.app.open_home()

    def go_sign_up(self):
        self.app.show_page(SignUpPage)


# ---------- Sign Up Page ----------

class SignUpPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        illustrations.attach_page_bg(self, variant="default")

        make_page_header(self, "Create account",
                         "Free and takes only a minute").place(x=0, y=0)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=492, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=188)

        self.name_entry = self.add_field("Full name", placeholder="e.g. Dinara Adriana")
        self.username_entry = self.add_field("Username", placeholder="e.g. dinara")

        # Birth date: 3 dropdowns (Year, Month, Day)
        make_field_label(self.scroll, "Birth date (YYYY / MM / DD)").pack(
            anchor="w", padx=(30, 0), pady=(13, 0)
        )
        row = ctk.CTkFrame(self.scroll, fg_color="transparent", width=320, height=40)
        row.pack(anchor="w", padx=(30, 0), pady=(7, 0))
        row.pack_propagate(False)
        self.year_menu = self.make_dropdown(row, year_list(), "2005", 118)
        self.month_menu = self.make_dropdown(row, number_list(12), "01", 92)
        self.day_menu = self.make_dropdown(row, number_list(31), "01", 92)

        self.password_entry = self.add_field("Password (min. 6 characters)",
                                             mask="•", placeholder="••••••")
        self.confirm_entry = self.add_field("Repeat password",
                                            mask="•", placeholder="••••••")

        self.error_label = ctk.CTkLabel(
            self.scroll, text="", font=k.make_font(12), text_color=k.RED,
            height=18, wraplength=320,
        )
        self.error_label.pack(pady=(8, 0))

        k.Button3D(self.scroll, "Sign Up", self.handle_sign_up, width=320).pack(
            anchor="w", padx=(30, 0), pady=(10, 0)
        )

        sign_in_row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        sign_in_row.pack(pady=(16, 24))
        ctk.CTkLabel(sign_in_row, text="Already have an account?",
                     font=k.make_font(13), text_color=k.GRAY).pack(side="left")
        ctk.CTkButton(
            sign_in_row, text="Sign In", command=self.go_sign_in, width=54,
            fg_color="transparent", hover_color=k.WHITE,
            text_color=k.BLUE, font=k.make_font(13, True),
        ).pack(side="left")

    def add_field(self, label_text, mask=None, placeholder=""):
        make_field_label(self.scroll, label_text).pack(
            anchor="w", padx=(30, 0), pady=(13, 0)
        )
        entry = make_entry(self.scroll, mask=mask, placeholder=placeholder)
        entry.pack(anchor="w", padx=(30, 0), pady=(7, 0))
        return entry

    def make_dropdown(self, parent, values, default, width):
        menu = ctk.CTkOptionMenu(
            parent, values=values, width=width, height=40, corner_radius=14,
            fg_color=k.BLUE_SOFT, button_color=k.BLUE,
            button_hover_color=k.BLUE_DARK, text_color=k.TEXT,
            dropdown_fg_color=k.WHITE, dropdown_text_color=k.TEXT,
            dropdown_hover_color=k.BLUE_SOFT, font=k.make_font(13),
            dropdown_font=k.make_font(13),
        )
        menu.set(default)
        menu.pack(side="left", padx=(0, 8))
        return menu

    def handle_sign_up(self):
        ok, message = auth.register_account(
            self.name_entry.get(), self.username_entry.get(),
            self.year_menu.get(), self.month_menu.get(), self.day_menu.get(),
            self.password_entry.get(), self.confirm_entry.get(),
        )
        if ok:
            k.show_popup(
                self, "Account Created!",
                "Welcome to ActiFind! Please sign in with your new account.",
                button_text="Sign In Now", command=self.go_sign_in, kind="success",
            )
        else:
            self.error_label.configure(text=message)

    def go_sign_in(self):
        self.app.show_page(SignInPage)


# ---------- Admin Panel ----------

class AdminCommunityCard(k.Card):
    def __init__(self, parent, community, page):
        super().__init__(parent)
        self.community = community
        self.page = page

        ctk.CTkLabel(
            self, text=community.name, font=k.make_font(15, True),
            text_color=k.TEXT, anchor="w", wraplength=295, justify="left",
        ).pack(anchor="w", padx=15, pady=(16, 0))

        ctk.CTkLabel(
            self,
            text=f"{community.category} • {community.city} • {community.level}",
            font=k.make_font(12), text_color=k.GRAY, anchor="w", height=16,
        ).pack(anchor="w", padx=15, pady=(6, 0))

        owner = storage.find_account_by_id(community.owner_id)
        owner_text = (f"{owner.full_name} ({community.owner_id})"
                      if owner is not None else community.owner_id)
        ctk.CTkLabel(
            self, text=f"Owner: {owner_text}  •  Max {community.max_members} members",
            font=k.make_font(12), text_color=k.BLUE, anchor="w", height=16,
        ).pack(anchor="w", padx=15, pady=(4, 0))

        ctk.CTkLabel(
            self, text=community.description, font=k.make_font(12),
            text_color=k.TEXT, anchor="w", justify="left", wraplength=295,
        ).pack(anchor="w", padx=15, pady=(12, 6))

        # Four automatic admin validation checks
        for (label_text, passed) in admin.check_community(community):
            self.add_check_row(label_text, passed)

        btn_row = ctk.CTkFrame(self, fg_color="transparent", width=290, height=44)
        btn_row.pack(pady=(14, 14))
        btn_row.pack_propagate(False)
        k.Button3D(
            btn_row, "Approve", self.handle_approve, width=140, height=38,
            color=k.MINT, edge_color=k.MINT_DARK, font_size=13,
        ).pack(side="left", padx=(0, 10))
        k.Button3D(
            btn_row, "Reject", self.handle_reject, width=140, height=38,
            color=k.RED, edge_color=k.RED_DARK, font_size=13,
        ).pack(side="left")

    def add_check_row(self, text, passed):
        row = ctk.CTkFrame(self, fg_color="transparent", height=20)
        row.pack(anchor="w", padx=15, pady=(4, 0))
        mark = "✓" if passed else "✕"
        color = k.MINT_DARK if passed else k.RED
        ctk.CTkLabel(row, text=mark, font=k.make_font(13, True),
                     text_color=color, width=20, height=18).pack(side="left")
        ctk.CTkLabel(row, text=text, font=k.make_font(12),
                     text_color=k.TEXT, height=18).pack(side="left")

    def handle_approve(self):
        admin.approve(self.community.id)
        self.page.after(50, self.page.refresh)

    def handle_reject(self):
        k.show_input_popup(
            self, "Reject Community",
            f'Write a reason for rejecting "{self.community.name}". '
            "The reason will be sent to the owner.",
            "Send Rejection", self.submit_reject,
        )

    def submit_reject(self, reason):
        ok, msg = admin.reject(self.community.id, reason)
        if ok:
            self.page.after(150, self.page.refresh)
        return ok, msg


class AdminPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        illustrations.attach_page_bg(self, variant="default")

        make_page_header(self, "Admin Panel",
                         "Review new community submissions").place(x=0, y=0)
        pending = admin.pending_communities()

        # Top control bar: Manage | Pending count | Sign Out
        ctk.CTkButton(
            self, text="Manage", command=self.open_manage, width=64, height=28,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
            text_color=k.BLUE, font=k.make_font(13, True),
        ).place(x=12, y=202, anchor="w")

        ctk.CTkLabel(
            self, text=f"{len(pending)} pending review",
            width=170, height=28, corner_radius=14,
            fg_color=k.BLUE_SOFT, text_color=k.BLUE, font=k.make_font(12, True),
        ).place(relx=0.5, y=202, anchor="center")

        ctk.CTkButton(
            self, text="Sign Out", command=self.app.sign_out, width=68, height=28,
            fg_color="transparent", hover_color=k.RED_SOFT,
            text_color=k.RED, font=k.make_font(13, True),
        ).place(x=368, y=202, anchor="e")

        # Scrollable list of pending community cards
        self.scroll = ctk.CTkScrollableFrame(
            self, width=356, height=400, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=224)

        if len(pending) == 0:
            ctk.CTkLabel(
                self.scroll,
                text="No pending communities right now.\nAll submissions have been reviewed!",
                font=k.make_font(13), text_color=k.GRAY, justify="center",
            ).pack(pady=(95, 0))
        for community in pending:
            AdminCommunityCard(self.scroll, community, self).pack(
                fill="x", padx=(18, 6), pady=(10, 4)
            )

        ctk.CTkButton(
            self, text="+ Add 2 sample submissions (test)",
            command=self.add_samples, width=215, height=30, corner_radius=15,
            fg_color=k.BLUE_SOFT, hover_color=k.BORDER, text_color=k.BLUE,
            font=k.make_font(12, True),
        ).place(relx=0.5, y=648, anchor="center")

    def open_manage(self):
        self.app.open_page("manage")

    def refresh(self):
        self.app.show_page(AdminPage)

    def add_samples(self):
        admin.add_sample_pending()
        self.after(50, self.refresh)


# ---------- Notifications & Schedule Reminders Page ----------

class NotificationRow(ctk.CTkFrame):
    def __init__(self, parent, notif, page):
        is_read = notif["is_read"] != "0"
        bg = k.WHITE if is_read else k.UNREAD_BG
        super().__init__(parent, fg_color=bg, corner_radius=0)
        self.notif = notif
        self.page = page
        self.request_id = None

        kind = notif["kind"]
        if kind == "request":
            applicant_name = notif["message"].split(" wants")[0]
            img = illustrations.make_avatar(notifications.initials(applicant_name), k.PINK)
        elif kind == "result":
            img = illustrations.make_icon_tile(k.MINT, k.MINT_DARK, "check")
        elif kind == "announcement":
            img = illustrations.make_icon_tile(k.ORANGE, k.ORANGE_DARK, "calendar")
        else:
            img = illustrations.make_icon_tile(k.BLUE, k.BLUE_DARK, "people")

        self._icon_ref = ctk.CTkImage(light_image=img, dark_image=img, size=(46, 46))
        ctk.CTkLabel(self, image=self._icon_ref, text="", width=46, height=46).pack(
            side="left", anchor="n", padx=(16, 10), pady=(14, 0)
        )

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, anchor="n", pady=(12, 12))

        ctk.CTkLabel(
            col, text=notif["message"], font=k.make_font(13),
            text_color=k.TEXT, anchor="w", justify="left", wraplength=252,
        ).pack(anchor="w")

        ctk.CTkLabel(
            col, text=notifications.relative_time(notif["created_at"]),
            font=k.make_font(11), text_color=k.GRAY, anchor="w", height=16,
        ).pack(anchor="w", pady=(3, 0))

        # Inline Accept / Decline buttons if this request is still pending
        req = notifications.find_matching_request(notif)
        if req is not None:
            self.request_id = req["id"]
            btn_row = ctk.CTkFrame(col, fg_color="transparent", width=180, height=36)
            btn_row.pack(anchor="w", pady=(8, 0))
            btn_row.pack_propagate(False)
            k.Button3D(
                btn_row, "Accept", self.handle_accept, width=84, height=30,
                edge=4, font_size=12, parent_bg=bg,
            ).pack(side="left", padx=(0, 8))
            ctk.CTkButton(
                btn_row, text="Decline", command=self.handle_decline,
                width=78, height=30, corner_radius=14, fg_color=k.WHITE,
                border_width=2, border_color=k.BORDER, hover_color=k.BLUE_SOFT,
                text_color=k.TEXT, bg_color=bg, font=k.make_font(12, True),
            ).pack(side="left")

        if not is_read:
            ctk.CTkFrame(self, width=8, height=8, corner_radius=4,
                         fg_color=k.BLUE).place(relx=1.0, x=-18, y=22, anchor="ne")

        # Thin bottom divider
        ctk.CTkFrame(self, fg_color=k.DIVIDER, height=1, corner_radius=0).place(
            relx=0, rely=1.0, relwidth=1.0, anchor="sw"
        )

    def handle_accept(self):
        ok, reply = notifications.handle_request(self.request_id, True)
        if not ok:
            k.show_popup(self.page, "Cannot Accept", reply, kind="error")
        else:
            self.page.after(50, self.page.load_list)

    def handle_decline(self):
        notifications.handle_request(self.request_id, False)
        self.page.after(50, self.page.load_list)


class ReminderRow(k.Card):
    def __init__(self, parent, rem, page):
        super().__init__(parent, border_color=k.BORDER, fill_color=k.SURFACE)
        self.rem = rem
        self.page = page

        day_short = logic.short_day(rem["date"])
        day_num = logic.day_number(rem["date"])
        tile = illustrations.make_date_tile(day_short, day_num, k.ORANGE,
                                            k.ORANGE_DARK, size=46)
        self._tile_ref = ctk.CTkImage(light_image=tile, dark_image=tile, size=(46, 46))
        ctk.CTkLabel(self, image=self._tile_ref, text="", width=46, height=46).pack(
            side="left", padx=(12, 10), pady=12
        )

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, pady=10)
        ctk.CTkLabel(
            col, text=rem["title"], font=k.make_font(13, True),
            text_color=k.TEXT, anchor="w", wraplength=180, justify="left",
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=rem["community_name"], font=k.make_font(11, True),
            text_color=k.BLUE, anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=f'{rem["date"]} • {rem["time"]} • {rem["place"]}',
            font=k.make_font(11), text_color=k.GRAY, anchor="w",
            wraplength=180, justify="left",
        ).pack(anchor="w")

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(side="right", padx=(4, 10))
        ctk.CTkButton(
            actions, text="Open", command=self.open_community, width=54, height=26,
            corner_radius=13, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(11, True),
        ).pack(pady=(0, 4))
        ctk.CTkButton(
            actions, text="Remove", command=self.remove_reminder, width=54, height=24,
            corner_radius=12, fg_color=k.RED_SOFT, hover_color=k.BORDER,
            text_color=k.RED, font=k.make_font(10, True),
        ).pack()

    def open_community(self):
        self.page.app.open_page("detail", community_id=self.rem["community_id"])

    def remove_reminder(self):
        notifications.toggle_reminder(
            self.page.app.active_account.id,
            self.rem["schedule_id"],
            self.rem["community_id"],
        )
        self.page.after(50, self.page.load_list)


class NotificationsPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=k.WHITE, corner_radius=0)
        self.app = app
        self.active_filter = "all"
        illustrations.attach_page_bg(self, variant="default")

        ctk.CTkLabel(
            self, text="Alerts", font=k.make_font(23, semi=True),
            text_color=k.TEXT,
        ).place(x=18, y=38, anchor="w")

        ctk.CTkButton(
            self, text="Mark all read", command=self.mark_all_read,
            width=96, height=28, fg_color="transparent",
            hover_color=k.BLUE_SOFT, text_color=k.BLUE,
            font=k.make_font(13, semi=True),
        ).place(x=364, y=38, anchor="e")

        # Four filter chips: All, Unread, Requests, Reminders
        self.chip_all = k.Chip(self, "All", lambda: self.select_filter("all"),
                               active=True, width=54)
        self.chip_all.place(x=18, y=70)
        self.chip_unread = k.Chip(self, "Unread", lambda: self.select_filter("unread"),
                                  width=72)
        self.chip_unread.place(x=78, y=70)
        self.chip_req = k.Chip(self, "Requests", lambda: self.select_filter("request"),
                               width=86)
        self.chip_req.place(x=156, y=70)
        self.chip_rem = k.Chip(self, "Reminders", lambda: self.select_filter("reminders"),
                               width=98)
        self.chip_rem.place(x=248, y=70)

        self.scroll = ctk.CTkScrollableFrame(
            self, width=364, height=500, fg_color=k.WHITE, corner_radius=0,
            scrollbar_button_color=k.BORDER,
            scrollbar_button_hover_color=k.BLUE_LIGHT,
        )
        self.scroll.place(x=0, y=114)
        self.load_list()

        BottomNavBar(self, app, "notifications").place(x=0, y=618)

    def load_list(self):
        for child in self.scroll.winfo_children():
            child.destroy()

        user_id = self.app.active_account.id
        if self.active_filter == "reminders":
            items = notifications.upcoming_reminders(user_id)
            if len(items) == 0:
                ctk.CTkLabel(
                    self.scroll,
                    text="No upcoming schedule reminders.\n"
                         "Tap 'Remind Me' on any community schedule\n"
                         "to save it here!",
                    font=k.make_font(13), text_color=k.GRAY, justify="center",
                ).pack(pady=(95, 0))
            for rem in items:
                ReminderRow(self.scroll, rem, self).pack(
                    fill="x", padx=(14, 6), pady=(8, 2)
                )
            return

        items = notifications.filter_notifications(user_id, self.active_filter)
        if len(items) == 0:
            ctk.CTkLabel(
                self.scroll, text="No notifications here yet.",
                font=k.make_font(13), text_color=k.GRAY,
            ).pack(pady=(95, 0))
        for notif in items:
            NotificationRow(self.scroll, notif, self).pack(fill="x")

        ctk.CTkButton(
            self.scroll, text="+ Add sample alerts (test)",
            command=self.add_samples, width=185, height=28, corner_radius=14,
            fg_color=k.BLUE_SOFT, hover_color=k.BORDER, text_color=k.BLUE,
            font=k.make_font(12, True),
        ).pack(pady=(18, 18))

    def select_filter(self, kind):
        self.active_filter = kind
        self.chip_all.set_active(kind == "all")
        self.chip_unread.set_active(kind == "unread")
        self.chip_req.set_active(kind == "request")
        self.chip_rem.set_active(kind == "reminders")
        self.load_list()

    def mark_all_read(self):
        storage.mark_all_read(self.app.active_account.id)
        self.after(50, self.refresh)

    def add_samples(self):
        notifications.add_sample_notifications(self.app.active_account.id)
        self.after(50, self.refresh)

    def refresh(self):
        self.app.show_page(NotificationsPage)