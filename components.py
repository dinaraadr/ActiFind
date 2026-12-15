# components.py - shared colors, fonts, reusable widgets, and popups for ActiFind
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont

# Theme palette: bright blue with orange, mint, and pink accents
BLUE = "#2F6BFF"
BLUE_DARK = "#1C45AF"
BLUE_HOVER = "#2558DB"
BLUE_LIGHT = "#6993FF"
BLUE_SOFT = "#E6EDFF"
BORDER = "#D7E3FF"
SURFACE = "#F7F9FF"

ORANGE = "#FE9F43"
ORANGE_DARK = "#C47122"
ORANGE_SOFT = "#FFF2E2"

MINT = "#1EC99F"
MINT_DARK = "#128067"
MINT_SOFT = "#E3FAF3"

PINK = "#FF6B9D"
PINK_DARK = "#B3436B"
PINK_SOFT = "#FFE8F0"

RED = "#E5484D"
RED_DARK = "#B72F34"
RED_SOFT = "#FBE3E4"

UNREAD_BG = "#EEF2FF"
WHITE = "#FFFFFF"
TEXT = "#1B2140"
GRAY = "#666C86"
GRAY_LIGHT = "#A0A6BD"
DIVIDER = "#ECEFF6"


# Create a font inside widget/page creation (never at module import time)
def make_font(size=14, bold=False, semi=False):
    if semi:
        return ctk.CTkFont(family="Segoe UI Semibold", size=size)
    if bold:
        return ctk.CTkFont(family="Segoe UI", size=size, weight="bold")
    return ctk.CTkFont(family="Segoe UI", size=size)


def _pil_font(size, bold=False):
    names = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
             if bold else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
    for name in names:
        try:
            return ImageFont.truetype(name, int(size))
        except OSError:
            pass
    return ImageFont.load_default()


def _draw_3d_button_pil(text, width, height, edge, color, edge_color, text_color, font_size):
    s = 2
    w2, h2, e2 = int(width * s), int(height * s), int(edge * s)
    total_h2 = h2 + e2
    radius = min(16 * s, h2 // 2)

    img = Image.new("RGBA", (w2, total_h2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if e2 > 0:
        draw.rounded_rectangle((0, e2, w2 - 1, total_h2 - 1), radius=radius, fill=edge_color)
    draw.rounded_rectangle((0, 0, w2 - 1, h2 - 1), radius=radius, fill=color)

    font = _pil_font(font_size * s, bold=True)
    draw.text((w2 / 2, h2 / 2), str(text), font=font, fill=text_color, anchor="mm")
    return img.resize((int(width), int(height + edge)), Image.LANCZOS)


# Smooth 3D button with transparent anti-aliased edges (no blocky corner cutouts)
class Button3D(ctk.CTkLabel):
    def __init__(self, master, text, command, width=300, height=44, edge=5,
                 color=BLUE, edge_color=BLUE_DARK, text_color=WHITE,
                 parent_bg=WHITE, font_size=15):
        self._btn_ready = False
        self._btn_text = text
        self.command = command
        self._btn_w = int(width)
        self._btn_h = int(height)
        self._btn_edge = int(edge)
        self._btn_color = color
        self._btn_edge_color = edge_color
        self._btn_text_color = text_color
        self._btn_font_size = int(font_size)
        self._btn_disabled = False
        self.front = self

        super().__init__(
            master, text="", width=self._btn_w, height=self._btn_h + self._btn_edge,
            fg_color="transparent", cursor="hand2",
        )
        self._btn_ready = True
        self._rebuild_images()
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _rebuild_images(self):
        normal_pil = _draw_3d_button_pil(
            self._btn_text, self._btn_w, self._btn_h, self._btn_edge,
            self._btn_color, self._btn_edge_color, self._btn_text_color, self._btn_font_size,
        )
        pressed_pil = _draw_3d_button_pil(
            self._btn_text, self._btn_w, self._btn_h, max(1, self._btn_edge // 2),
            self._btn_color, self._btn_edge_color, self._btn_text_color, self._btn_font_size,
        )
        self._img_normal = ctk.CTkImage(
            light_image=normal_pil, dark_image=normal_pil,
            size=(self._btn_w, self._btn_h + self._btn_edge),
        )
        self._img_pressed = ctk.CTkImage(
            light_image=pressed_pil, dark_image=pressed_pil,
            size=(self._btn_w, self._btn_h + max(1, self._btn_edge // 2)),
        )
        super().configure(image=self._img_normal)

    def _on_press(self, _event=None):
        if not self._btn_disabled:
            super().configure(image=self._img_pressed)

    def _on_release(self, event=None):
        super().configure(image=self._img_normal)
        if self._btn_disabled or self.command is None:
            return
        if event is None or (0 <= event.x <= self._btn_w and 0 <= event.y <= self._btn_h + self._btn_edge):
            self.command()

    def configure(self, **kwargs):
        if not getattr(self, "_btn_ready", False):
            super().configure(**kwargs)
            return
        if "command" in kwargs:
            self.command = kwargs.pop("command")
        if "state" in kwargs:
            self._btn_disabled = (kwargs.pop("state") == "disabled")
            super().configure(cursor="arrow" if self._btn_disabled else "hand2")
        rebuild = False
        if "text" in kwargs:
            self._btn_text = kwargs.pop("text")
            rebuild = True
        if "fg_color" in kwargs and kwargs["fg_color"] != "transparent":
            self._btn_color = kwargs.pop("fg_color")
            rebuild = True
        if "color" in kwargs:
            self._btn_color = kwargs.pop("color")
            rebuild = True
        if "edge_color" in kwargs:
            self._btn_edge_color = kwargs.pop("edge_color")
            rebuild = True
        if "text_color" in kwargs:
            self._btn_text_color = kwargs.pop("text_color")
            rebuild = True
        if kwargs:
            super().configure(**kwargs)
        if rebuild:
            self._rebuild_images()


# Small rounded filter chip (categories, levels, notification tabs)
class Chip(ctk.CTkButton):
    def __init__(self, master, text, command, active=False, width=None):
        if width is None:
            width = len(text) * 8 + 30
        super().__init__(
            master, text=text, command=command, height=32,
            width=width, corner_radius=16, font=make_font(12, True),
        )
        self.set_active(active)

    def set_active(self, active):
        if active:
            self.configure(fg_color=BLUE, hover_color=BLUE_DARK, text_color=WHITE)
        else:
            self.configure(fg_color=BLUE_SOFT, hover_color=BORDER, text_color=BLUE)


# White bordered card container used across lists and dashboards
class Card(ctk.CTkFrame):
    def __init__(self, master, border_color=BORDER, fill_color=WHITE):
        super().__init__(
            master, fg_color=fill_color, corner_radius=18,
            border_width=2, border_color=border_color,
        )


# Progress bar with values from 0.0 to 1.0
class ProgressBar(ctk.CTkProgressBar):
    def __init__(self, master, value=0.0, color=MINT, width=260):
        super().__init__(
            master, width=width, height=10, corner_radius=5,
            progress_color=color, fg_color=BLUE_SOFT,
        )
        self.set(value)


# Full-screen pastel backdrop for rounded in-app modal popups
def _create_modal_backdrop(parent):
    root = parent.winfo_toplevel()
    backdrop = ctk.CTkFrame(root, fg_color="#DCE5F9", corner_radius=0)
    backdrop.place(x=0, y=0, relwidth=1.0, relheight=1.0)
    backdrop.lift()
    return backdrop


# Rounded in-app popup dialog with icon ("success", "error", "warning", or "info")
def show_popup(parent, title, message, button_text="OK", command=None, kind="info"):
    import illustrations

    backdrop = _create_modal_backdrop(parent)
    card = ctk.CTkFrame(
        backdrop, width=316, fg_color=WHITE,
        corner_radius=28, border_width=2, border_color=BORDER,
    )
    card.place(relx=0.5, rely=0.5, anchor="center")

    icon_img = illustrations.make_popup_icon(kind, 56)
    card._icon_ref = ctk.CTkImage(light_image=icon_img, dark_image=icon_img, size=(56, 56))
    ctk.CTkLabel(card, image=card._icon_ref, text="").pack(pady=(22, 8))

    ctk.CTkLabel(card, text=title, font=make_font(17, True),
                 text_color=TEXT, wraplength=260, justify="center").pack(pady=(0, 6))
    ctk.CTkLabel(card, text=message, font=make_font(13), text_color=GRAY,
                 wraplength=260, justify="center").pack(padx=20)

    btn_color = BLUE
    btn_edge = BLUE_DARK
    if kind == "success":
        btn_color, btn_edge = MINT, MINT_DARK
    elif kind == "error":
        btn_color, btn_edge = RED, RED_DARK
    elif kind == "warning":
        btn_color, btn_edge = ORANGE, ORANGE_DARK

    def close():
        backdrop.destroy()
        if command is not None:
            command()

    Button3D(card, button_text, close, width=220, height=40,
             color=btn_color, edge_color=btn_edge).pack(pady=(18, 22))
    return backdrop


# Rounded in-app popup with one input field (e.g. rejection reason).
# on_submit(text) must return (success, message).
def show_input_popup(parent, title, hint, button_text, on_submit,
                     color=RED, edge_color=RED_DARK):
    backdrop = _create_modal_backdrop(parent)
    card = ctk.CTkFrame(
        backdrop, width=326, fg_color=WHITE,
        corner_radius=28, border_width=2, border_color=BORDER,
    )
    card.place(relx=0.5, rely=0.5, anchor="center")

    ctk.CTkLabel(card, text=title, font=make_font(18, True),
                 text_color=TEXT).pack(pady=(22, 4))
    ctk.CTkLabel(card, text=hint, font=make_font(13), text_color=GRAY,
                 wraplength=270, justify="center").pack(padx=20)

    entry = ctk.CTkEntry(
        card, width=270, height=40, corner_radius=14,
        border_width=2, border_color=BORDER, fg_color=WHITE,
        text_color=TEXT, font=make_font(13),
    )
    entry.pack(pady=(14, 0))
    entry.after(80, entry.focus_set)

    err_label = ctk.CTkLabel(card, text="", font=make_font(12),
                             text_color=RED, height=18, wraplength=270)
    err_label.pack(pady=(6, 0))

    def submit():
        ok, reply = on_submit(entry.get())
        if ok:
            backdrop.destroy()
        else:
            err_label.configure(text=reply)

    Button3D(card, button_text, submit, width=270, height=40,
             color=color, edge_color=edge_color).pack(pady=(10, 0))
    ctk.CTkButton(
        card, text="Cancel", command=backdrop.destroy,
        fg_color="transparent", hover_color=BLUE_SOFT,
        text_color=GRAY, font=make_font(13),
    ).pack(pady=(6, 18))
    return backdrop


# Rounded in-app confirmation popup with Confirm + Cancel buttons
def show_confirm_popup(parent, title, message, confirm_text="Confirm",
                       on_confirm=None, danger=False):
    import illustrations

    backdrop = _create_modal_backdrop(parent)
    card = ctk.CTkFrame(
        backdrop, width=316, fg_color=WHITE,
        corner_radius=28, border_width=2, border_color=BORDER,
    )
    card.place(relx=0.5, rely=0.5, anchor="center")

    icon_kind = "warning" if danger else "info"
    icon_img = illustrations.make_popup_icon(icon_kind, 52)
    card._icon_ref = ctk.CTkImage(light_image=icon_img, dark_image=icon_img, size=(52, 52))
    ctk.CTkLabel(card, image=card._icon_ref, text="").pack(pady=(20, 8))

    ctk.CTkLabel(card, text=title, font=make_font(17, True),
                 text_color=TEXT).pack(pady=(0, 6))
    ctk.CTkLabel(card, text=message, font=make_font(13), text_color=GRAY,
                 wraplength=260, justify="center").pack(padx=20)

    def confirm():
        backdrop.destroy()
        if on_confirm is not None:
            on_confirm()

    btn_color = RED if danger else BLUE
    btn_edge = RED_DARK if danger else BLUE_DARK
    Button3D(card, confirm_text, confirm, width=230, height=40,
             color=btn_color, edge_color=btn_edge).pack(pady=(18, 0))
    ctk.CTkButton(
        card, text="Cancel", command=backdrop.destroy,
        fg_color="transparent", hover_color=BLUE_SOFT,
        text_color=GRAY, font=make_font(13),
    ).pack(pady=(6, 18))
    return backdrop