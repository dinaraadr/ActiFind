# navigation.py - 5-tab bottom navigation bar shared by all main pages
import customtkinter as ctk

import components as k
import illustrations
import storage

# Tab order: (page_key, label, center_x)
NAV_ITEMS = [
    ("home", "Home", 42),
    ("explore", "Explore", 116),
    ("nearby", "Nearby", 190),
    ("notifications", "Alerts", 264),
    ("me", "Me", 338),
]


class NavButton(ctk.CTkFrame):
    def __init__(self, parent, app, page_key, label, active):
        bg = k.BLUE_SOFT if active else "transparent"
        super().__init__(parent, fg_color=bg, corner_radius=16, width=64, height=50)
        self.pack_propagate(False)
        self.app = app
        self.page_key = page_key

        img = illustrations.make_nav_icon(page_key, active)
        self.icon_ref = ctk.CTkImage(light_image=img, dark_image=img, size=(22, 22))
        text_col = k.BLUE if active else k.GRAY

        btn = ctk.CTkButton(
            self, image=self.icon_ref, text=label, compound="top",
            command=self.open_tab, width=64, height=50, corner_radius=16,
            fg_color="transparent", hover_color=k.BLUE_SOFT,
            text_color=text_col, font=k.make_font(10, active),
        )
        btn.pack(fill="both", expand=True)

    def open_tab(self):
        self.app.open_page(self.page_key)


class BottomNavBar(ctk.CTkFrame):
    def __init__(self, parent, app, active_page):
        super().__init__(parent, fg_color=k.WHITE, corner_radius=0,
                         width=380, height=62)
        self.pack_propagate(False)

        # Subtle top divider line
        ctk.CTkFrame(self, fg_color=k.DIVIDER, width=380, height=1,
                     corner_radius=0).place(x=0, y=0)

        for (page_key, label, center_x) in NAV_ITEMS:
            btn = NavButton(self, app, page_key, label, page_key == active_page)
            btn.place(x=center_x - 32, y=6)

        # Red unread badge on Alerts tab
        if app.active_account is not None:
            unread = storage.unread_count(app.active_account.id)
            if unread > 0:
                badge_text = str(unread) if unread < 10 else "9+"
                ctk.CTkLabel(
                    self, text=badge_text, width=18, height=18,
                    corner_radius=9, fg_color=k.RED, text_color=k.WHITE,
                    font=k.make_font(10, True),
                ).place(x=274, y=6)