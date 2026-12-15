# illustrations.py - Pillow-drawn illustrations and community banner loader for ActiFind.
# Most illustrations are rendered at 2x-4x resolution so CTkImage downscales them smoothly.
import os
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFont, ImageOps

import components as k
import storage

HAIR = "#2B2B33"
SKIN_1 = "#F3C39F"
SKIN_2 = "#D49F73"
SHADOW = "#285AD5"
HIGHLIGHT = "#FEC58E"
BAND_1 = "#DB883A"
BAND_2 = "#DB5C87"
BAND_3 = "#18A582"
SUBTITLE_TINT = "#D6E2FF"

# Subtle pastel colors for airy white-background accents across all pages
BG_BLUE_TINT = "#EFF4FF"
BG_MINT_TINT = "#E9FAF4"
BG_PEACH_TINT = "#FFF4E8"
BG_PINK_TINT = "#FFEEF4"
BG_RING_TINT = "#E2EBFF"
BG_DOT_BLUE = "#D7E4FF"
BG_DOT_MINT = "#C7F0E3"
BG_DOT_PEACH = "#FFE0C2"
BG_DOT_PINK = "#FFD4E4"

# Right half of the location pin body curve (in multiples of radius r)
PIN_CURVE = [
    (1.0, 0.0), (1.0, 0.23), (0.96, 0.40), (0.89, 0.58), (0.80, 0.75),
    (0.72, 0.92), (0.60, 1.10), (0.49, 1.27), (0.36, 1.45), (0.22, 1.62),
    (0.07, 1.80), (0.0, 1.87),
]

# Heart polygon points normalized between -1 and 1
HEART_POINTS = [
    (0.0, -0.31), (0.03, -0.43), (0.2, -0.65), (0.53, -0.74), (0.86, -0.59),
    (1.0, -0.25), (0.86, 0.12), (0.53, 0.45), (0.2, 0.74), (0.03, 0.97),
    (0.0, 1.06), (-0.03, 0.97), (-0.2, 0.74), (-0.53, 0.45), (-0.86, 0.12),
    (-1.0, -0.25), (-0.86, -0.59), (-0.53, -0.74), (-0.2, -0.65), (-0.03, -0.43),
]


# Load system font with graceful fallback
def load_font(size, bold=False):
    names = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
             if bold else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def circle(draw, x, y, r, color):
    draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def ring(draw, x, y, r, width, color=k.WHITE):
    draw.ellipse((x - r, y - r, x + r, y + r), outline=color, width=int(round(width)))


def stroke(draw, points, width, color=k.WHITE):
    w = int(round(width))
    draw.line(points, fill=color, width=w, joint="curve")
    for (x, y) in points:
        circle(draw, x, y, width / 2.0, color)


def sparkle(draw, x, y, r, color=k.WHITE):
    d = r / 3
    pts = [
        (x, y - r), (x + d, y - d), (x + r, y), (x + d, y + d),
        (x, y + r), (x - d, y + d), (x - r, y), (x - d, y - d),
    ]
    draw.polygon(pts, fill=color)


def dotted_grid(draw, x0, y0, cols=4, rows=3, step=18, r=3, color=BG_DOT_BLUE):
    for row in range(rows):
        for col in range(cols):
            circle(draw, x0 + col * step, y0 + row * step, r, color)


def plus_mark(draw, x, y, arm=8, width=3, color=BG_DOT_BLUE):
    stroke(draw, [(x - arm, y), (x + arm, y)], width, color)
    stroke(draw, [(x, y - arm), (x, y + arm)], width, color)


# ---------- Subtle Pastel Background Accents (Consistent Across All Pages) ----------

def make_page_bg(width=380, height=680, variant="default"):
    w, h = width * 2, height * 2
    img = Image.new("RGBA", (w, h), k.WHITE)
    draw = ImageDraw.Draw(img)

    if variant == "home":
        circle(draw, w - 32, 46, 132, BG_BLUE_TINT)
        ring(draw, w - 54, 118, 56, 3, BG_RING_TINT)
        dotted_grid(draw, w - 138, 28, cols=4, rows=3, step=18, r=3, color=BG_DOT_BLUE)
        circle(draw, 26, 210, 78, BG_PEACH_TINT)
        circle(draw, w - 24, 465, 92, BG_MINT_TINT)
        ring(draw, w - 34, 465, 58, 3, BG_DOT_MINT)
        circle(draw, 30, 700, 96, BG_PINK_TINT)
        dotted_grid(draw, 24, 830, cols=3, rows=4, step=18, r=3, color=BG_DOT_PINK)
        circle(draw, w - 38, 980, 82, BG_BLUE_TINT)
        sparkle(draw, w - 126, 52, 12, BG_DOT_BLUE)
        plus_mark(draw, 46, 355, 8, 3, BG_DOT_PEACH)
        sparkle(draw, w - 42, 645, 11, BG_DOT_MINT)
        plus_mark(draw, w - 44, 1110, 8, 3, BG_DOT_BLUE)
    elif variant == "explore":
        circle(draw, w - 26, 40, 118, BG_BLUE_TINT)
        ring(draw, w - 46, 224, 48, 3, BG_RING_TINT)
        dotted_grid(draw, w - 118, 240, cols=3, rows=4, step=17, r=3, color=BG_DOT_BLUE)
        circle(draw, 22, 260, 72, BG_MINT_TINT)
        circle(draw, w - 20, 625, 96, BG_PEACH_TINT)
        ring(draw, w - 28, 625, 62, 3, BG_DOT_PEACH)
        circle(draw, 32, 990, 90, BG_PINK_TINT)
        sparkle(draw, w - 44, 420, 11, BG_DOT_MINT)
        plus_mark(draw, w - 38, 845, 8, 3, BG_DOT_BLUE)
        sparkle(draw, 48, 1120, 10, BG_DOT_PINK)
    elif variant == "nearby":
        circle(draw, 28, 395, 82, BG_MINT_TINT)
        dotted_grid(draw, 24, 485, cols=3, rows=3, step=18, r=3, color=BG_DOT_MINT)
        circle(draw, w - 24, 465, 96, BG_BLUE_TINT)
        ring(draw, w - 40, 465, 60, 3, BG_RING_TINT)
        circle(draw, 34, 950, 88, BG_PEACH_TINT)
        sparkle(draw, w - 48, 385, 11, BG_DOT_MINT)
        plus_mark(draw, w - 42, 740, 8, 3, BG_DOT_BLUE)
        sparkle(draw, 54, 1100, 10, BG_DOT_PEACH)
    elif variant == "detail":
        circle(draw, w - 22, 435, 94, BG_BLUE_TINT)
        ring(draw, w - 34, 435, 58, 3, BG_RING_TINT)
        circle(draw, 24, 630, 78, BG_PINK_TINT)
        circle(draw, w - 28, 930, 90, BG_MINT_TINT)
        dotted_grid(draw, w - 106, 720, cols=3, rows=3, step=17, r=3, color=BG_DOT_BLUE)
        sparkle(draw, w - 40, 535, 10, BG_DOT_BLUE)
        plus_mark(draw, w - 38, 1115, 8, 3, BG_DOT_MINT)
    else:
        circle(draw, w - 30, 52, 118, BG_BLUE_TINT)
        dotted_grid(draw, w - 134, 34, cols=4, rows=3, step=18, r=3, color=BG_DOT_BLUE)
        circle(draw, 26, 268, 78, BG_PINK_TINT)
        ring(draw, w - 48, 290, 50, 3, BG_RING_TINT)
        circle(draw, w - 26, 650, 94, BG_MINT_TINT)
        ring(draw, w - 34, 650, 58, 3, BG_DOT_MINT)
        circle(draw, 32, 990, 88, BG_PEACH_TINT)
        sparkle(draw, w - 108, 86, 11, BG_DOT_BLUE)
        plus_mark(draw, w - 42, 470, 8, 3, BG_DOT_PINK)
        sparkle(draw, 46, 565, 10, BG_DOT_PINK)
        plus_mark(draw, w - 40, 1120, 8, 3, BG_DOT_BLUE)

    return img


def attach_page_bg(parent, width=380, height=680, variant="default"):
    bg_img = make_page_bg(width=width, height=height, variant=variant)
    photo = ctk.CTkImage(light_image=bg_img, dark_image=bg_img, size=(width, height))
    lbl = ctk.CTkLabel(parent, image=photo, text="", width=width, height=height)
    lbl._bg_photo_ref = photo
    lbl.place(x=0, y=0)
    lbl.lower()
    return lbl


# ---------- Icon & Shape Primitives ----------

# Bolder, smoother white icon drawn centered at (x, y) inside a 3D tile
def draw_icon(draw, x, y, icon_name, s=1):
    wb = 7.0 * s   # bold primary stroke width
    wm = 6.4 * s   # balanced detail stroke width
    wr = 7.8 * s   # thick wheel / ring width
    if icon_name == "bike":
        circle(draw, x + 7.5 * s, y - 18.0 * s, 5.2 * s, k.WHITE)
        stroke(draw, [(x + 2.5 * s, y - 12.1 * s), (x - 7.5 * s, y - 0.8 * s),
                      (x + 1.3 * s, y + 4.2 * s), (x + 2.5 * s, y + 13.3 * s)], wm)
        stroke(draw, [(x + 2.5 * s, y - 12.1 * s), (x + 5.8 * s, y - 5 * s),
                      (x + 14.5 * s, y - 5.7 * s)], wm)
        ring(draw, x - 13.2 * s, y + 13.3 * s, 8.6 * s, wr)
        ring(draw, x + 16.0 * s, y + 8.5 * s, 8.6 * s, wr)
    elif icon_name == "palette":
        stroke(
            draw,
            [(x + 2 * s, y - 20.5 * s), (x - 10 * s, y - 17 * s), (x - 17 * s, y - 5 * s),
             (x - 14 * s, y + 8 * s), (x - 7 * s, y + 15.5 * s), (x, y + 17 * s),
             (x + 3.5 * s, y + 14 * s), (x + 0.5 * s, y + 8.5 * s), (x + 6 * s, y + 5.5 * s),
             (x + 13 * s, y + 5.5 * s), (x + 19 * s, y + 2 * s), (x + 20.5 * s, y - 6 * s),
             (x + 16 * s, y - 16 * s), (x + 10 * s, y - 20 * s), (x + 2 * s, y - 20.5 * s)],
            wm,
        )
        circle(draw, x - 6 * s, y - 5.5 * s, 4.4 * s, k.WHITE)
        circle(draw, x + 3.5 * s, y - 11 * s, 4.4 * s, k.WHITE)
        circle(draw, x + 11 * s, y - 4 * s, 4.6 * s, k.WHITE)
    elif icon_name == "code":
        stroke(draw, [(x - 9.4 * s, y - 6.8 * s), (x - 20.0 * s, y), (x - 9.4 * s, y + 6.8 * s)], wb)
        stroke(draw, [(x + 8.8 * s, y - 6.8 * s), (x + 20.0 * s, y), (x + 8.8 * s, y + 6.8 * s)], wb)
        stroke(draw, [(x - 0.6 * s, y - 16.5 * s), (x - 6.8 * s, y + 17.2 * s)], wb)
    elif icon_name == "calendar":
        draw.rounded_rectangle((x - 23 * s, y - 19 * s, x + 23 * s, y + 23 * s), radius=8 * s,
                               outline=k.WHITE, width=int(round(wm)))
        stroke(draw, [(x - 23 * s, y - 7 * s), (x + 23 * s, y - 7 * s)], wm)
        stroke(draw, [(x - 11 * s, y - 27 * s), (x - 11 * s, y - 16 * s)], wm)
        stroke(draw, [(x + 11 * s, y - 27 * s), (x + 11 * s, y - 16 * s)], wm)
        draw.rounded_rectangle((x - 15 * s, y + 3 * s, x - 6 * s, y + 12 * s),
                               radius=2 * s, fill=k.WHITE)
    elif icon_name == "check":
        ring(draw, x, y, 24 * s, wb)
        stroke(draw, [(x - 10 * s, y + 1 * s), (x - 3 * s, y + 9 * s), (x + 11 * s, y - 8 * s)], wb)
    elif icon_name == "people":
        ring(draw, x - 6 * s, y - 11 * s, 9 * s, wm)
        draw.arc((x - 24 * s, y + 2 * s, x + 12 * s, y + 38 * s), 180, 360,
                 fill=k.WHITE, width=int(round(wm)))
        draw.arc((x + 4 * s, y - 20 * s, x + 22 * s, y - 2 * s), 270, 90,
                 fill=k.WHITE, width=int(round(wm)))
        draw.arc((x + 6 * s, y + 3 * s, x + 28 * s, y + 30 * s), 270, 360,
                 fill=k.WHITE, width=int(round(wm)))
    elif icon_name == "compass":
        ring(draw, x, y, 24 * s, wb)
        stroke(draw, [(x + 11 * s, y - 11 * s), (x + 4 * s, y + 4 * s), (x - 11 * s, y + 11 * s),
                      (x - 4 * s, y - 4 * s), (x + 11 * s, y - 11 * s)], wm)
    elif icon_name == "pin":
        draw.arc((x - 17 * s, y - 26 * s, x + 17 * s, y + 8 * s), 150, 30,
                 fill=k.WHITE, width=int(round(wb)))
        stroke(draw, [(x - 15 * s, y - 1 * s), (x, y + 26 * s), (x + 15 * s, y - 1 * s)], wb)
        ring(draw, x, y - 9 * s, 6 * s, wm)
    elif icon_name == "bookmark":
        stroke(draw, [(x - 14 * s, y - 22 * s), (x + 14 * s, y - 22 * s), (x + 14 * s, y + 24 * s),
                      (x, y + 12 * s), (x - 14 * s, y + 24 * s), (x - 14 * s, y - 22 * s)], wb)
    elif icon_name == "leaf":
        stroke(draw, [(x - 18 * s, y + 18 * s), (x - 22 * s, y - 2 * s), (x - 8 * s, y - 16 * s),
                      (x + 18 * s, y - 18 * s), (x + 16 * s, y + 6 * s), (x + 2 * s, y + 20 * s),
                      (x - 18 * s, y + 18 * s)], wm)
        stroke(draw, [(x - 18 * s, y + 18 * s), (x + 8 * s, y - 8 * s)], wm)
    elif icon_name == "cup":
        stroke(draw, [(x - 16 * s, y - 4 * s), (x - 12 * s, y + 18 * s), (x + 8 * s, y + 18 * s),
                      (x + 12 * s, y - 4 * s), (x - 16 * s, y - 4 * s)], wm)
        draw.arc((x + 6 * s, y - 2 * s, x + 26 * s, y + 14 * s), 270, 90,
                 fill=k.WHITE, width=int(round(wm)))
        stroke(draw, [(x - 7 * s, y - 22 * s), (x - 7 * s, y - 12 * s)], wm)
        stroke(draw, [(x + 3 * s, y - 22 * s), (x + 3 * s, y - 12 * s)], wm)
    elif icon_name == "book":
        stroke(draw, [(x - 22 * s, y - 14 * s), (x - 2 * s, y - 10 * s), (x - 2 * s, y + 16 * s),
                      (x - 22 * s, y + 12 * s), (x - 22 * s, y - 14 * s)], wm)
        stroke(draw, [(x + 22 * s, y - 14 * s), (x + 2 * s, y - 10 * s), (x + 2 * s, y + 16 * s),
                      (x + 22 * s, y + 12 * s), (x + 22 * s, y - 14 * s)], wm)
    elif icon_name == "star":
        stroke(draw, [(x + 0, y - 24 * s), (x + 6 * s, y - 8 * s), (x + 23 * s, y - 7 * s),
                      (x + 10 * s, y + 3 * s), (x + 14 * s, y + 19 * s), (x + 0, y + 10 * s),
                      (x - 14 * s, y + 19 * s), (x - 10 * s, y + 3 * s), (x - 23 * s, y - 7 * s),
                      (x - 6 * s, y - 8 * s), (x + 0, y - 24 * s)], wm)
    elif icon_name == "temple":
        stroke(draw, [(x - 22 * s, y - 4 * s), (x, y - 22 * s), (x + 22 * s, y - 4 * s),
                      (x - 22 * s, y - 4 * s)], wm)
        stroke(draw, [(x - 14 * s, y + 2 * s), (x - 14 * s, y + 16 * s)], wm)
        stroke(draw, [(x, y + 2 * s), (x, y + 16 * s)], wm)
        stroke(draw, [(x + 14 * s, y + 2 * s), (x + 14 * s, y + 16 * s)], wm)
        stroke(draw, [(x - 24 * s, y + 22 * s), (x + 24 * s, y + 22 * s)], wm)
    elif icon_name == "music":
        ring(draw, x - 11.0 * s, y + 11 * s, 8.2 * s, wm)
        ring(draw, x + 10.2 * s, y + 8.5 * s, 8.2 * s, wm)
        stroke(draw, [(x - 6.2 * s, y + 9.5 * s), (x - 6.2 * s, y - 17 * s)], wm)
        stroke(draw, [(x + 14.2 * s, y + 6 * s), (x + 14.2 * s, y - 20.5 * s)], wm)
        stroke(draw, [(x - 5.5 * s, y - 18 * s), (x + 14.2 * s, y - 20.5 * s)], wm)
        stroke(draw, [(x - 4.5 * s, y - 10.5 * s), (x + 13.5 * s, y - 11.5 * s)], wm)


# 3D rounded icon tile with darker bottom edge (rendered at 3x for ultra-smooth edges)
def draw_tile(canvas, x, y, color, edge_color, icon_name, angle=0, scale=1.0):
    s = 3
    sheet = Image.new("RGBA", (220 * s, 220 * s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    draw.rounded_rectangle((61 * s, 72 * s, 159 * s, 162 * s), radius=34 * s, fill=edge_color)
    draw.rounded_rectangle((61 * s, 62 * s, 159 * s, 152 * s), radius=34 * s, fill=color)
    draw_icon(draw, 110 * s, 106 * s, icon_name, s)
    if angle != 0:
        sheet = sheet.rotate(angle, resample=Image.BICUBIC)
    side = int(220 * scale)
    sheet = sheet.resize((side, side), Image.LANCZOS)
    canvas.paste(sheet, (int(x - side // 2), int(y - side // 2)), sheet)


# 3D orange location pin with soft ground shadow and 3 colored dots inside
def draw_pin(canvas, x, y, r, shadow_color=SHADOW):
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((x - 0.72 * r, y + 1.88 * r, x + 0.72 * r, y + 2.18 * r), fill=shadow_color)
    for (offset, color) in [(0.16 * r, "#9E5F29"), (0, k.ORANGE)]:
        right_pts = []
        left_pts = []
        for (dx, dy) in PIN_CURVE:
            right_pts.append((x + dx * r, y + dy * r + offset))
            left_pts.append((x - dx * r, y + dy * r + offset))
        left_pts.reverse()
        circle(draw, x, y + offset, r, color)
        draw.polygon(right_pts + left_pts, fill=color)

    glare = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(glare).ellipse(
        (60 - 0.2 * r, 60 - 0.11 * r, 60 + 0.2 * r, 60 + 0.11 * r),
        fill=HIGHLIGHT,
    )
    glare = glare.rotate(35, resample=Image.BICUBIC)
    canvas.paste(glare, (int(x - 0.43 * r - 60), int(y - 0.48 * r - 60)), glare)

    circle(draw, x, y + 0.01 * r, 0.55 * r, k.WHITE)
    circle(draw, x, y - 0.22 * r, 0.16 * r, k.BLUE)
    circle(draw, x - 0.29 * r, y + 0.13 * r, 0.135 * r, k.MINT)
    circle(draw, x + 0.29 * r, y + 0.13 * r, 0.135 * r, k.PINK)


# Friendly cute character centered on head at (x, y)
def draw_person(canvas, x, y, color, band_color, skin, shadow_color=SHADOW, cute=False):
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((x - 38, y + 99, x + 38, y + 121), fill=shadow_color)
    draw.rounded_rectangle((x - 36, y + 28, x + 36, y + 119), radius=35, fill=band_color)
    draw.rounded_rectangle((x - 36, y + 28, x + 36, y + 96), radius=35, fill=color,
                           corners=(True, True, False, False))
    circle(draw, x, y, 28, skin)
    draw.chord((x - 28, y - 28, x + 28, y + 28), 203, 337, fill=HAIR)
    if cute:
        # Rosy cheeks & sparkling eyes
        circle(draw, x - 15, y + 9, 4.5, "#FF94B2")
        circle(draw, x + 15, y + 9, 4.5, "#FF94B2")
        circle(draw, x - 10, y + 2, 3.8, HAIR)
        circle(draw, x + 10, y + 2, 3.8, HAIR)
        circle(draw, x - 11.2, y + 0.8, 1.3, k.WHITE)
        circle(draw, x + 8.8, y + 0.8, 1.3, k.WHITE)
    else:
        circle(draw, x - 10, y + 3, 3.2, HAIR)
        circle(draw, x + 10, y + 3, 3.2, HAIR)
    draw.arc((x - 10, y + 4, x + 10, y + 18), 20, 160, fill=HAIR, width=3)


def draw_scaled_person(canvas, x, y, color, band_color, skin, scale,
                       shadow_color=SHADOW, cute=False):
    sheet = Image.new("RGBA", (260, 300), (0, 0, 0, 0))
    draw_person(sheet, 130, 60, color, band_color, skin, shadow_color, cute=cute)
    w = int(260 * scale)
    h = int(300 * scale)
    sheet = sheet.resize((w, h), Image.LANCZOS)
    canvas.paste(sheet, (int(x - 130 * scale), int(y - 60 * scale)), sheet)


# White rounded top sheet where page body begins (with subtle pastel corner hints)
def draw_bottom_sheet(canvas, top_y, radius=60):
    draw = ImageDraw.Draw(canvas)
    w, h = canvas.size
    draw.rounded_rectangle((0, top_y, w, h + 100), radius=radius,
                           fill=k.WHITE, corners=(True, True, False, False))
    circle(draw, 54, top_y + 42, 24, BG_BLUE_TINT)
    circle(draw, w - 58, top_y + 38, 18, BG_PEACH_TINT)


# ---------- Hero & Header Illustrations ----------

# Start page hero illustration (display 380 x 338, drawn 760 x 676)
def make_start_hero():
    img = Image.new("RGBA", (760, 676), k.BLUE)
    draw = ImageDraw.Draw(img)

    circle(draw, 82, 90, 89, k.BLUE_LIGHT)
    circle(draw, 716, 281, 78, k.BLUE_LIGHT)
    circle(draw, 91, 521, 49, k.BLUE_LIGHT)
    draw.text((40, 62), "ActiFind", font=load_font(40, True), fill=k.WHITE, anchor="lm")

    sparkle(draw, 232, 150, 14)
    sparkle(draw, 78, 308, 9)
    sparkle(draw, 530, 311, 14)

    draw_pin(img, 380, 235, 88)
    draw_tile(img, 114, 214, k.MINT, k.MINT_DARK, "bike", 9, 0.96)
    draw_tile(img, 166, 422, k.ORANGE, k.ORANGE_DARK, "palette", -6, 0.96)
    draw_tile(img, 642, 186, k.PINK, k.PINK_DARK, "code", -8, 0.96)
    draw_tile(img, 604, 405, k.MINT, k.MINT_DARK, "music", 7, 0.96)

    draw_person(img, 256, 480, k.ORANGE, BAND_1, SKIN_1, cute=True)
    draw_person(img, 503, 480, k.PINK, BAND_2, SKIN_2, cute=True)
    draw_bottom_sheet(img, 608, 68)
    return img


# Standard blue header (display 380 x 186, drawn 760 x 372)
def make_header(title, subtitle):
    img = Image.new("RGBA", (760, 372), k.BLUE)
    draw = ImageDraw.Draw(img)

    circle(draw, 10, 10, 120, k.BLUE_LIGHT)
    circle(draw, 738, 200, 76, k.BLUE_LIGHT)
    circle(draw, 72, 255, 38, k.BLUE_LIGHT)
    draw.text((48, 54), "ActiFind", font=load_font(26, True), fill=k.WHITE, anchor="lm")
    draw.text((48, 162), title, font=load_font(42, True), fill=k.WHITE, anchor="ls")
    draw.text((48, 222), subtitle, font=load_font(24), fill=SUBTITLE_TINT, anchor="ls")

    sparkle(draw, 520, 52, 10)
    sparkle(draw, 710, 182, 11)
    draw_pin(img, 636, 86, 62)
    draw_tile(img, 524, 266, k.MINT, k.MINT_DARK, "bike", 8, 0.76)
    draw_tile(img, 676, 272, k.ORANGE, k.ORANGE_DARK, "palette", -6, 0.76)
    draw_bottom_sheet(img, 314, 58)
    return img


# Special radar header for Nearby page (display 380 x 164, drawn 760 x 328)
def make_nearby_header(city_name):
    img = Image.new("RGBA", (760, 328), k.BLUE)
    draw = ImageDraw.Draw(img)

    cx, cy = 610, 148
    ring(draw, cx, cy, 180, 3, "#4A7EFF")
    ring(draw, cx, cy, 130, 3, "#5E8DFF")
    ring(draw, cx, cy, 80, 4, "#7BA2FF")
    circle(draw, 535, 92, 9, k.MINT)
    circle(draw, 692, 194, 9, k.PINK)
    circle(draw, 512, 214, 7, k.ORANGE)
    draw_pin(img, cx, cy - 30, 52)

    draw.text((48, 50), "ActiFind Radar", font=load_font(24, True), fill=SUBTITLE_TINT, anchor="lm")
    draw.text((48, 136), "Nearby", font=load_font(44, True), fill=k.WHITE, anchor="ls")
    draw.text((48, 194), f"Scanning around {city_name}", font=load_font(24),
              fill=SUBTITLE_TINT, anchor="ls")
    draw_bottom_sheet(img, 274, 54)
    return img


# 3-slide interactive Home Banner (display 342 x 122, drawn 684 x 244)
# Smooth 2x anti-aliased pill mask + bold & cute character/icon illustrations
def make_home_banner(slide_index=0, city="Surabaya"):
    slide_index = slide_index % 3
    if slide_index == 0:
        bg, accent, shadow = k.BLUE, k.BLUE_LIGHT, SHADOW
        line1 = "Discover New"
        line2 = "Communities"
        sub = f"Active groups across Indonesia & {city}"
    elif slide_index == 1:
        bg, accent, shadow = "#139D7D", "#2AD4AC", "#0E7A60"
        line1 = "Activities"
        line2 = f"Near {city}"
        sub = "Filter by distance from 1 km to 25 km"
    else:
        bg, accent, shadow = "#E87A24", "#FFAD66", "#B65B15"
        line1 = "Build Your"
        line2 = "Own Club"
        sub = "Host meetups, chat & share schedules"

    sheet = Image.new("RGBA", (684, 244), bg)
    draw = ImageDraw.Draw(sheet)

    # Soft decorative background bubbles
    circle(draw, 575, 224, 118, accent)
    circle(draw, 355, 18, 48, accent)
    circle(draw, 660, 42, 34, accent)
    sparkle(draw, 456, 48, 13)
    sparkle(draw, 648, 44, 10)
    sparkle(draw, 472, 198, 9)

    if slide_index == 0:
        draw_tile(sheet, 482, 132, k.MINT, k.MINT_DARK, "compass", -12, 0.62)
        draw_pin(sheet, 558, 76, 46, shadow)
        draw_scaled_person(sheet, 632, 148, k.PINK, BAND_2, SKIN_1, 0.74, shadow, cute=True)
    elif slide_index == 1:
        ring(draw, 552, 122, 82, 5, k.WHITE)
        ring(draw, 552, 122, 48, 5, k.WHITE)
        circle(draw, 484, 78, 9, k.ORANGE)
        circle(draw, 622, 74, 8, k.PINK)
        draw_pin(sheet, 552, 78, 42, shadow)
        draw_scaled_person(sheet, 634, 152, k.BLUE, k.BLUE_DARK, SKIN_2, 0.72, shadow, cute=True)
    else:
        draw_tile(sheet, 574, 58, k.PINK, k.PINK_DARK, "star", 8, 0.62)
        draw_scaled_person(sheet, 524, 146, k.MINT, BAND_3, SKIN_1, 0.74, shadow, cute=True)
        draw_scaled_person(sheet, 622, 146, k.BLUE, k.BLUE_DARK, SKIN_2, 0.74, shadow, cute=True)

    draw.text((36, 30), line1, font=load_font(38, True), fill=k.WHITE)
    draw.text((36, 76), line2, font=load_font(38, True), fill=k.WHITE)
    draw.text((36, 146), sub, font=load_font(21), fill=k.WHITE)

    # Crisp 2x supersampled rounded mask so edges are never jagged or clipped
    mask_2x = Image.new("L", (684 * 2, 244 * 2), 0)
    ImageDraw.Draw(mask_2x).rounded_rectangle(
        (0, 0, 684 * 2 - 1, 244 * 2 - 1), radius=48 * 2, fill=255
    )
    mask = mask_2x.resize((684, 244), Image.LANCZOS)

    out = Image.new("RGBA", (684, 244), (0, 0, 0, 0))
    out.paste(sheet, (0, 0), mask)
    return out


# ---------- Buttons, Icons, Badges, Popups ----------

# Round 3D arrow button on Start page (display 65 x 65, drawn 260 x 260 for smooth lines)
def make_arrow_button():
    img = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((8, 24, 250, 254), fill=k.BLUE_DARK)
    draw.ellipse((8, 8, 250, 238), fill=k.BLUE)
    stroke(draw, [(88, 122), (170, 122)], 13)
    stroke(draw, [(142, 94), (170, 122), (142, 150)], 13)
    return img


# Standalone 3D icon tile with generous safe padding so corners never clip (display size x size)
def make_icon_tile(color, edge_color, icon_name, size=48):
    sheet = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    draw_tile(sheet, 110, 110, color, edge_color, icon_name, 0, 1.0)
    crop = sheet.crop((44, 44, 176, 178))
    return crop.resize((size * 2, size * 2), Image.LANCZOS)


# Initials avatar circle (display size x size)
def make_avatar(initials_text, color, size=48):
    side = size * 2
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((2, 2, side - 3, side - 3), fill=color)
    draw.text((side / 2, side / 2), initials_text, font=load_font(int(side * 0.36), True),
              fill=k.WHITE, anchor="mm")
    return img


# Meaningful 3D circle icon for popups ("success", "error", "warning", "info")
def make_popup_icon(kind="info", size=56):
    side = size * 2
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    palette = {
        "success": (k.MINT, k.MINT_DARK),
        "error": (k.RED, k.RED_DARK),
        "warning": (k.ORANGE, k.ORANGE_DARK),
        "info": (k.BLUE, k.BLUE_DARK),
    }
    top_col, edge_col = palette.get(kind, (k.BLUE, k.BLUE_DARK))
    draw.ellipse((4, 12, side - 5, side - 3), fill=edge_col)
    draw.ellipse((4, 4, side - 5, side - 11), fill=top_col)

    cx = side / 2
    cy = (side - 8) / 2
    if kind == "success":
        stroke(draw, [(cx - 22, cy + 2), (cx - 6, cy + 18), (cx + 24, cy - 16)], 10, k.WHITE)
    elif kind == "error":
        stroke(draw, [(cx - 18, cy - 18), (cx + 18, cy + 18)], 10, k.WHITE)
        stroke(draw, [(cx + 18, cy - 18), (cx - 18, cy + 18)], 10, k.WHITE)
    elif kind == "warning":
        stroke(draw, [(cx, cy - 22), (cx, cy + 4)], 10, k.WHITE)
        circle(draw, cx, cy + 20, 6.0, k.WHITE)
    else:
        circle(draw, cx, cy - 18, 6.0, k.WHITE)
        stroke(draw, [(cx, cy - 4), (cx, cy + 22)], 10, k.WHITE)
    return img


# Bottom navigation icons (display 24 x 24, drawn 112 x 112 for bold & ultra-smooth strokes)
def make_nav_icon(name, active=False):
    color = k.BLUE if active else k.GRAY
    w = 10 if active else 9
    img = Image.new("RGBA", (112, 112), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if name == "home":
        stroke(draw, [(16, 56), (56, 20), (96, 56)], w, color)
        stroke(draw, [(26, 50), (26, 92), (86, 92), (86, 50)], w, color)
        stroke(draw, [(46, 92), (46, 70), (66, 70), (66, 92)], w, color)
    elif name == "explore":
        ring(draw, 56, 56, 40, w, color)
        draw.polygon([(74, 38), (64, 64), (38, 74), (48, 48)], outline=color, width=w - 1)
    elif name == "nearby":
        draw.arc((24, 16, 88, 80), 150, 30, fill=color, width=w)
        stroke(draw, [(28, 64), (56, 100), (84, 64)], w, color)
        ring(draw, 56, 48, 12, w - 1, color)
    elif name == "notifications":
        draw.arc((32, 20, 80, 68), 180, 360, fill=color, width=w)
        stroke(draw, [(32, 44), (32, 68), (20, 80)], w, color)
        stroke(draw, [(80, 44), (80, 68), (92, 80)], w, color)
        stroke(draw, [(20, 80), (92, 80)], w, color)
        draw.arc((44, 76, 68, 100), 0, 180, fill=color, width=w)
        stroke(draw, [(56, 12), (56, 20)], w, color)
    elif name == "me":
        ring(draw, 56, 34, 18, w, color)
        draw.arc((20, 62, 92, 134), 180, 360, fill=color, width=w)
    elif name == "wishlist":
        stroke(draw, [(32, 16), (80, 16), (80, 96), (56, 76), (32, 96), (32, 16)], w, color)
    elif name == "search":
        ring(draw, 48, 48, 28, w, color)
        stroke(draw, [(70, 70), (92, 92)], w, color)
    return img


# English category icon mapping: (icon_name, top_color, edge_color)
CATEGORY_ICONS = {
    "Sports": ("bike", k.MINT, k.MINT_DARK),
    "Technology": ("code", k.BLUE, k.BLUE_DARK),
    "Arts": ("palette", k.ORANGE, k.ORANGE_DARK),
    "Music": ("music", k.PINK, k.PINK_DARK),
    "Culture": ("temple", k.ORANGE, k.ORANGE_DARK),
    "Culinary": ("cup", k.PINK, k.PINK_DARK),
    "Environment": ("leaf", k.MINT, k.MINT_DARK),
    "Education": ("book", k.BLUE, k.BLUE_DARK),
    "Crafts": ("star", k.ORANGE, k.ORANGE_DARK),
}


def make_category_tile(category, size=48):
    if category in CATEGORY_ICONS:
        icon_name, color, edge = CATEGORY_ICONS[category]
    else:
        icon_name, color, edge = "people", k.BLUE, k.BLUE_DARK
    return make_icon_tile(color, edge, icon_name, size)


# Verified green check badge (display 20 x 20, drawn 88 x 88)
def make_verified_badge():
    img = Image.new("RGBA", (88, 88), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ring(draw, 44, 44, 36, 9, k.MINT)
    stroke(draw, [(26, 46), (40, 60), (62, 30)], 9, k.MINT)
    return img


# Round white overlay button for Detail header ("back", "heart", or "heart_filled")
def make_round_button(kind="back"):
    img = Image.new("RGBA", (156, 156), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((4, 4, 150, 150), fill=k.WHITE)
    if kind == "back":
        stroke(draw, [(52, 78), (104, 78)], 10, k.TEXT)
        stroke(draw, [(72, 58), (52, 78), (72, 98)], 10, k.TEXT)
    else:
        pts = [(78 + dx * 34, 76 + dy * 34) for (dx, dy) in HEART_POINTS]
        if kind == "heart_filled":
            draw.polygon(pts, fill=k.PINK)
        else:
            draw.line(pts + [pts[0]], fill=k.PINK, width=9, joint="curve")
    return img


# Schedule date tile: short weekday on top, big day number below
def make_date_tile(day_short, day_num, color, edge_color, size=48):
    sheet = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    draw.rounded_rectangle((61, 72, 159, 162), radius=34, fill=edge_color)
    draw.rounded_rectangle((61, 62, 159, 152), radius=34, fill=color)
    draw.text((110, 88), day_short, font=load_font(24, True), fill=k.WHITE, anchor="mm")
    draw.text((110, 122), str(day_num), font=load_font(44, True), fill=k.WHITE, anchor="mm")
    crop = sheet.crop((44, 44, 176, 178))
    return crop.resize((size * 2, size * 2), Image.LANCZOS)


# ---------- Unique Community Banners & Gallery Loader ----------

# Search for a community banner image inside banners/, assets/banners/, or direct path
def _locate_banner_file(community):
    candidates = []
    if community.banner_key != "" and community.banner_key != "-":
        if os.path.isfile(community.banner_key):
            return community.banner_key
        candidates.append(community.banner_key)
    if community.id not in candidates:
        candidates.append(community.id)

    folders = ["banners", os.path.join("assets", "banners")]
    exts = [".png", ".jpg", ".jpeg", ".webp"]
    for folder in folders:
        for name in candidates:
            direct = os.path.join(folder, name)
            if os.path.isfile(direct):
                return direct
            for ext in exts:
                full = os.path.join(folder, name + ext)
                if os.path.isfile(full):
                    return full
    return storage.find_banner_path(community.id, community.banner_key)


# Category color themes for procedural fallback banners: (bg, accent, shadow)
BANNER_THEMES = {
    "Sports": ("#17A589", "#2FD3B2", "#107762"),
    "Technology": ("#2F6BFF", "#6993FF", "#1D49B8"),
    "Arts": ("#F28B30", "#FFB36B", "#C06618"),
    "Music": ("#E85A8B", "#FF8FB6", "#B03963"),
    "Culture": ("#C96A2B", "#F29C5F", "#8F4517"),
    "Culinary": ("#D9536F", "#FF85A0", "#A1344D"),
    "Environment": ("#1D9A6C", "#4BC796", "#136E4C"),
    "Education": ("#3B66E8", "#7497FF", "#2344A8"),
    "Crafts": ("#D9822B", "#FBB064", "#A25B16"),
}


# Build the Detail page banner (display 380 x 190, drawn 760 x 380).
def make_detail_banner(community):
    banner_path = _locate_banner_file(community)
    if banner_path is not None:
        try:
            photo = Image.open(banner_path).convert("RGBA")
            fitted = ImageOps.fit(photo, (760, 380), method=Image.LANCZOS)
            scrim = Image.new("RGBA", (760, 120), (15, 22, 48, 70))
            fitted.alpha_composite(scrim, (0, 0))
            draw_bottom_sheet(fitted, 332, 58)
            return fitted
        except OSError:
            pass

    bg, accent, shadow = BANNER_THEMES.get(
        community.category, (k.BLUE, k.BLUE_LIGHT, SHADOW)
    )
    img = Image.new("RGBA", (760, 380), bg)
    draw = ImageDraw.Draw(img)

    seed = sum(ord(ch) for ch in community.id)
    left_x = 40 + (seed % 90)
    right_x = 670 + (seed % 60)
    circle(draw, right_x, 20, 145, accent)
    circle(draw, left_x, 210, 62, accent)
    sparkle(draw, 110 + (seed % 70), 120, 12)
    sparkle(draw, 630 - (seed % 60), 150, 11)

    icon_name, tile_col, tile_edge = CATEGORY_ICONS.get(
        community.category, ("people", k.BLUE, k.BLUE_DARK)
    )
    draw_tile(img, 175, 195, tile_col, tile_edge, icon_name, -8, 1.05)
    draw_scaled_person(img, 380, 168, k.MINT, BAND_3, SKIN_2, 1.12, shadow, cute=True)
    draw_scaled_person(img, 585, 196, k.PINK, BAND_2, SKIN_1, 0.96, shadow, cute=True)

    tag_text = f"{community.category}  •  {community.city}"
    draw.rounded_rectangle((220, 36, 540, 82), radius=23, fill=(255, 255, 255, 55))
    draw.text((380, 59), tag_text, font=load_font(22, True), fill=k.WHITE, anchor="mm")

    draw_bottom_sheet(img, 332, 58)
    return img


# Load a gallery photo safely; returns a clean category-tinted placeholder if missing
def load_gallery_image(image_path, category="Arts", size=(300, 140)):
    w, h = size
    if image_path != "" and image_path != "-" and os.path.isfile(image_path):
        try:
            photo = Image.open(image_path).convert("RGBA")
            fitted = ImageOps.fit(photo, (w * 2, h * 2), method=Image.LANCZOS)
            mask = Image.new("L", (w * 2, h * 2), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1),
                                                   radius=28, fill=255)
            out = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
            out.paste(fitted, (0, 0), mask)
            return out
        except OSError:
            pass

    bg, accent, _ = BANNER_THEMES.get(category, (k.BLUE, k.BLUE_LIGHT, SHADOW))
    sheet = Image.new("RGBA", (w * 2, h * 2), bg)
    draw = ImageDraw.Draw(sheet)
    circle(draw, w * 2 - 40, 30, 85, accent)
    circle(draw, 50, h * 2 - 20, 55, accent)
    icon_name, tile_col, tile_edge = CATEGORY_ICONS.get(
        category, ("people", k.BLUE, k.BLUE_DARK)
    )
    draw_tile(sheet, w, h, tile_col, tile_edge, icon_name, 0, 0.78)
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1),
                                           radius=28, fill=255)
    out = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    out.paste(sheet, (0, 0), mask)
    return out