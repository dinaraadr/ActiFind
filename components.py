# components.py - shared colors, fonts, reusable widgets, and popups for ActiFind
import customtkinter as ctk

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


# 3D button with a darker bottom edge that never clips its shadow
class Button3D(ctk.CTkFrame):
    def __init__(self, master, text, command, width=300, height=44, edge=5,
                 color=BLUE, edge_color=BLUE_DARK, text_color=WHITE,
                 parent_bg=WHITE, font_size=15):
        super().__init__(master, fg_color=parent_bg,
                         width=width, height=height + edge, corner_radius=0)
        self.pack_propagate(False)
        self.grid_propagate(False)

        back = ctk.CTkButton(
            self, text="", width=width, height=height, corner_radius=16,
            fg_color=edge_color, hover=False, bg_color=parent_bg,
        )
        back.place(x=0, y=edge)

        self.front = ctk.CTkButton(
            self, text=text, command=command, width=width, height=height,
            corner_radius=16, fg_color=color, hover_color=edge_color,
            text_color=text_color, bg_color=parent_bg,
            font=make_font(font_size, True),
        )
        self.front.place(x=0, y=0)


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


# Popup dialog with a meaningful icon ("success", "error", "warning", or "info")
def show_popup(parent, title, message, button_text="OK", command=None, kind="info"):
    import illustrations

    win = ctk.CTkToplevel(parent)
    win.title("ActiFind")
    win.geometry("310x265")
    win.resizable(False, False)
    win.configure(fg_color=WHITE)
    win.transient(parent.winfo_toplevel())

    icon_img = illustrations.make_popup_icon(kind, 56)
    win._icon_ref = ctk.CTkImage(light_image=icon_img, dark_image=icon_img, size=(56, 56))
    ctk.CTkLabel(win, image=win._icon_ref, text="").pack(pady=(22, 8))

    ctk.CTkLabel(win, text=title, font=make_font(17, True),
                 text_color=TEXT, wraplength=260).pack(pady=(0, 6))
    ctk.CTkLabel(win, text=message, font=make_font(13), text_color=GRAY,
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
        win.destroy()
        if command is not None:
            command()

    Button3D(win, button_text, close, width=220, height=40,
             color=btn_color, edge_color=btn_edge).pack(pady=(18, 0))
    win.after(150, win.focus_force)
    return win


# Popup with one input field (e.g. rejection reason).
# on_submit(text) must return (success, message).
def show_input_popup(parent, title, hint, button_text, on_submit,
                     color=RED, edge_color=RED_DARK):
    win = ctk.CTkToplevel(parent)
    win.title("ActiFind")
    win.geometry("320x315")
    win.resizable(False, False)
    win.configure(fg_color=WHITE)
    win.transient(parent.winfo_toplevel())

    ctk.CTkLabel(win, text=title, font=make_font(18, True),
                 text_color=TEXT).pack(pady=(22, 4))
    ctk.CTkLabel(win, text=hint, font=make_font(13), text_color=GRAY,
                 wraplength=270, justify="center").pack(padx=20)

    entry = ctk.CTkEntry(
        win, width=270, height=40, corner_radius=14,
        border_width=2, border_color=BORDER, fg_color=WHITE,
        text_color=TEXT, font=make_font(13),
    )
    entry.pack(pady=(14, 0))

    err_label = ctk.CTkLabel(win, text="", font=make_font(12),
                             text_color=RED, height=18, wraplength=270)
    err_label.pack(pady=(6, 0))

    def submit():
        ok, reply = on_submit(entry.get())
        if ok:
            win.destroy()
        else:
            err_label.configure(text=reply)

    Button3D(win, button_text, submit, width=270, height=40,
             color=color, edge_color=edge_color).pack(pady=(10, 0))
    ctk.CTkButton(
        win, text="Cancel", command=win.destroy,
        fg_color="transparent", hover_color=BLUE_SOFT,
        text_color=GRAY, font=make_font(13),
    ).pack(pady=(6, 0))
    win.after(150, win.focus_force)
    return win


# Confirmation popup with Confirm + Cancel buttons
def show_confirm_popup(parent, title, message, confirm_text="Confirm",
                       on_confirm=None, danger=False):
    import illustrations

    win = ctk.CTkToplevel(parent)
    win.title("ActiFind")
    win.geometry("310x285")
    win.resizable(False, False)
    win.configure(fg_color=WHITE)
    win.transient(parent.winfo_toplevel())

    icon_kind = "warning" if danger else "info"
    icon_img = illustrations.make_popup_icon(icon_kind, 52)
    win._icon_ref = ctk.CTkImage(light_image=icon_img, dark_image=icon_img, size=(52, 52))
    ctk.CTkLabel(win, image=win._icon_ref, text="").pack(pady=(20, 8))

    ctk.CTkLabel(win, text=title, font=make_font(17, True),
                 text_color=TEXT).pack(pady=(0, 6))
    ctk.CTkLabel(win, text=message, font=make_font(13), text_color=GRAY,
                 wraplength=260, justify="center").pack(padx=20)

    def confirm():
        win.destroy()
        if on_confirm is not None:
            on_confirm()

    btn_color = RED if danger else BLUE
    btn_edge = RED_DARK if danger else BLUE_DARK
    Button3D(win, confirm_text, confirm, width=230, height=40,
             color=btn_color, edge_color=btn_edge).pack(pady=(18, 0))
    ctk.CTkButton(
        win, text="Cancel", command=win.destroy,
        fg_color="transparent", hover_color=BLUE_SOFT,
        text_color=GRAY, font=make_font(13),
    ).pack(pady=(6, 0))
    win.after(150, win.focus_force)
    return win