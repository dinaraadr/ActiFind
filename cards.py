# cards.py - reusable community cards for Home, Explore, Search, Nearby, and Wishlist
import customtkinter as ctk

import components as k
import illustrations
import logic
import membership


# Truncate long text cleanly with an ellipsis
def truncate(text, max_len):
    if len(text) <= max_len:
        return text
    return text[:max_len - 1] + "…"


class CommunityCard(k.Card):
    # extra_text replaces city (e.g. "2.1 km") when shown on Nearby page
    def __init__(self, parent, community, app, extra_text=""):
        super().__init__(parent)
        self.community = community
        self.app = app

        tile_img = illustrations.make_category_tile(community.category, 48)
        self.tile_ref = ctk.CTkImage(light_image=tile_img, dark_image=tile_img,
                                     size=(48, 48))
        ctk.CTkLabel(self, image=self.tile_ref, text="", width=48, height=48).pack(
            side="left", padx=(12, 10), pady=12
        )

        ctk.CTkButton(
            self, text="View", command=self.open_detail, width=58, height=30,
            corner_radius=15, fg_color=k.BLUE_SOFT, hover_color=k.BORDER,
            text_color=k.BLUE, font=k.make_font(12, True),
        ).pack(side="right", padx=(6, 12))

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, pady=10)

        place_text = community.city if extra_text == "" else extra_text
        members = logic.member_count(community.id)
        full = membership.is_full(community)
        cap_text = f"{members}/{community.max_members} members"
        if full:
            cap_text = f"Full ({members}/{community.max_members})"
        cap_color = k.RED if full else k.BLUE

        ctk.CTkLabel(
            col, text=truncate(community.name, 22),
            font=k.make_font(14, True), text_color=k.TEXT, anchor="w", height=20,
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=f"{place_text} • {community.level}",
            font=k.make_font(12), text_color=k.GRAY, anchor="w", height=16,
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=f"{community.category} • {cap_text}",
            font=k.make_font(11, full), text_color=cap_color, anchor="w", height=16,
        ).pack(anchor="w")

    def open_detail(self):
        self.app.open_page("detail", community_id=self.community.id)


# Compact card used in Home's "Recommended for You" list
class RecommendedCard(k.Card):
    def __init__(self, parent, community, app, reason_badge="For you"):
        super().__init__(parent, border_color=k.BORDER, fill_color=k.SURFACE)
        self.community = community
        self.app = app

        tile_img = illustrations.make_category_tile(community.category, 40)
        self.tile_ref = ctk.CTkImage(light_image=tile_img, dark_image=tile_img,
                                     size=(40, 40))
        ctk.CTkLabel(self, image=self.tile_ref, text="", width=40, height=40).pack(
            side="left", padx=(10, 8), pady=10
        )

        ctk.CTkButton(
            self, text="Open", command=self.open_detail, width=54, height=28,
            corner_radius=14, fg_color=k.BLUE, hover_color=k.BLUE_DARK,
            text_color=k.WHITE, font=k.make_font(11, True),
        ).pack(side="right", padx=(6, 10))

        col = ctk.CTkFrame(self, fg_color="transparent")
        col.pack(side="left", fill="x", expand=True, pady=8)
        ctk.CTkLabel(
            col, text=truncate(community.name, 21),
            font=k.make_font(13, True), text_color=k.TEXT, anchor="w", height=18,
        ).pack(anchor="w")
        ctk.CTkLabel(
            col, text=f"{community.city} • {reason_badge}",
            font=k.make_font(11), text_color=k.BLUE, anchor="w", height=15,
        ).pack(anchor="w")

    def open_detail(self):
        self.app.open_page("detail", community_id=self.community.id)