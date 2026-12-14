# illustrations.py - Pillow-drawn illustrations and community banner loader for ActiFind.
# Most illustrations are rendered at 2x resolution so CTkImage downscales them smoothly.
import os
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
    draw.ellipse((x - r, y - r, x + r, y + r), outline=color, width=width)


def stroke(draw, points, width, color=k.WHITE):
    draw.line(points, fill=color, width=width, joint="curve")
    for (x, y) in points:
        circle(draw, x, y, width / 2, color)


def sparkle(draw, x, y, r, color=k.WHITE):
    d = r / 3
    pts = [
        (x, y - r), (x + d, y - d), (x + r, y), (x + d, y + d),
        (x, y + r), (x - d, y + d), (x - r, y), (x - d, y - d),
    ]
    draw.polygon(pts, fill=color)


# White icon drawn centered at (x, y) inside a 3D tile
def draw_icon(draw, x, y, icon_name):
    if icon_name == "bike":
        circle(draw, x + 7.5, y - 17.7, 4.3, k.WHITE)
        stroke(draw, [(x + 2.5, y - 12.1), (x - 7.5, y - 0.8),
                      (x + 1.3, y + 4.2), (x + 2.5, y + 13.3)], 4)
        stroke(draw, [(x + 2.5, y - 12.1), (x + 5.8, y - 5), (x + 14.2, y - 5.7)], 4)
        ring(draw, x - 12.9, y + 13.3, 8.3, 5)
        ring(draw, x + 15.8, y + 8.5, 8.3, 5)
    elif icon_name == "palette":
        draw.line(
            [(x + 2, y - 20.5), (x - 10, y - 17), (x - 17, y - 5), (x - 14, y + 8),
             (x - 7, y + 15.5), (x, y + 17), (x + 3.5, y + 14), (x + 0.5, y + 8.5),
             (x + 6, y + 5.5), (x + 13, y + 5.5), (x + 19, y + 2), (x + 20.5, y - 6),
             (x + 16, y - 16), (x + 10, y - 20), (x + 2, y - 20.5)],
            fill=k.WHITE, width=4, joint="curve",
        )
        circle(draw, x - 6, y - 5.5, 3.8, k.WHITE)
        circle(draw, x + 3.5, y - 11, 3.8, k.WHITE)
        circle(draw, x + 11, y - 4, 4, k.WHITE)
    elif icon_name == "code":
        stroke(draw, [(x - 9.4, y - 6.2), (x - 19.6, y), (x - 9.4, y + 6.2)], 4)
        stroke(draw, [(x + 8.8, y - 6.2), (x + 19.6, y), (x + 8.8, y + 6.2)], 4)
        stroke(draw, [(x - 0.8, y - 16.1), (x - 6.7, y + 16.9)], 4)
    elif icon_name == "calendar":
        draw.rounded_rectangle((x - 23, y - 19, x + 23, y + 23), radius=8,
                               outline=k.WHITE, width=4)
        stroke(draw, [(x - 23, y - 7), (x + 23, y - 7)], 4)
        stroke(draw, [(x - 11, y - 27), (x - 11, y - 16)], 4)
        stroke(draw, [(x + 11, y - 27), (x + 11, y - 16)], 4)
        draw.rectangle((x - 15, y + 4, x - 8, y + 11), fill=k.WHITE)
    elif icon_name == "check":
        ring(draw, x, y, 24, 4)
        stroke(draw, [(x - 10, y + 1), (x - 3, y + 9), (x + 11, y - 8)], 4)
    elif icon_name == "people":
        ring(draw, x - 6, y - 11, 9, 4)
        draw.arc((x - 24, y + 2, x + 12, y + 38), 180, 360, fill=k.WHITE, width=4)
        draw.arc((x + 4, y - 20, x + 22, y - 2), 270, 90, fill=k.WHITE, width=4)
        draw.arc((x + 6, y + 3, x + 28, y + 30), 270, 360, fill=k.WHITE, width=4)
    elif icon_name == "compass":
        ring(draw, x, y, 24, 4)
        stroke(draw, [(x + 11, y - 11), (x + 4, y + 4), (x - 11, y + 11),
                      (x - 4, y - 4), (x + 11, y - 11)], 4)
    elif icon_name == "pin":
        draw.arc((x - 17, y - 26, x + 17, y + 8), 150, 30, fill=k.WHITE, width=4)
        stroke(draw, [(x - 15, y - 1), (x, y + 26), (x + 15, y - 1)], 4)
        ring(draw, x, y - 9, 6, 4)
    elif icon_name == "bookmark":
        stroke(draw, [(x - 14, y - 22), (x + 14, y - 22), (x + 14, y + 24),
                      (x, y + 12), (x - 14, y + 24), (x - 14, y - 22)], 4)
    elif icon_name == "leaf":
        stroke(draw, [(x - 18, y + 18), (x - 22, y - 2), (x - 8, y - 16),
                      (x + 18, y - 18), (x + 16, y + 6), (x + 2, y + 20),
                      (x - 18, y + 18)], 4)
        stroke(draw, [(x - 18, y + 18), (x + 8, y - 8)], 4)
    elif icon_name == "cup":
        stroke(draw, [(x - 16, y - 4), (x - 12, y + 18), (x + 8, y + 18),
                      (x + 12, y - 4), (x - 16, y - 4)], 4)
        draw.arc((x + 6, y - 2, x + 26, y + 14), 270, 90, fill=k.WHITE, width=4)
        stroke(draw, [(x - 7, y - 22), (x - 7, y - 12)], 4)
        stroke(draw, [(x + 3, y - 22), (x + 3, y - 12)], 4)
    elif icon_name == "book":
        stroke(draw, [(x - 22, y - 14), (x - 2, y - 10), (x - 2, y + 16),
                      (x - 22, y + 12), (x - 22, y - 14)], 4)
        stroke(draw, [(x + 22, y - 14), (x + 2, y - 10), (x + 2, y + 16),
                      (x + 22, y + 12), (x + 22, y - 14)], 4)
    elif icon_name == "star":
        stroke(draw, [(x + 0, y - 24), (x + 6, y - 8), (x + 23, y - 7),
                      (x + 10, y + 3), (x + 14, y + 19), (x + 0, y + 10),
                      (x - 14, y + 19), (x - 10, y + 3), (x - 23, y - 7),
                      (x - 6, y - 8), (x + 0, y - 24)], 4)
    elif icon_name == "temple":
        stroke(draw, [(x - 22, y - 4), (x, y - 22), (x + 22, y - 4), (x - 22, y - 4)], 4)
        stroke(draw, [(x - 14, y + 2), (x - 14, y + 16)], 4)
        stroke(draw, [(x, y + 2), (x, y + 16)], 4)
        stroke(draw, [(x + 14, y + 2), (x + 14, y + 16)], 4)
        stroke(draw, [(x - 24, y + 22), (x + 24, y + 22)], 4)
    elif icon_name == "music":
        ring(draw, x - 10.5, y + 11, 8, 4)
        ring(draw, x + 10, y + 8.5, 8, 4)
        stroke(draw, [(x - 6.2, y + 9.5), (x - 6.2, y - 17)], 4)
        stroke(draw, [(x + 13.5, y + 6), (x + 13.5, y - 20.5)], 4)
        stroke(draw, [(x - 5.5, y - 18), (x + 13.5, y - 20.5)], 4)
        stroke(draw, [(x - 4.5, y - 10.5), (x + 13, y - 11.5)], 4)


# 3D rounded icon tile with darker bottom edge
def draw_tile(canvas, x, y, color, edge_color, icon_name, angle=0, scale=1.0):
    sheet = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    draw.rounded_rectangle((61, 72, 159, 162), radius=34, fill=edge_color)
    draw.rounded_rectangle((61, 62, 159, 152), radius=34, fill=color)
    draw_icon(draw, 110, 106, icon_name)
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


# Simple friendly character centered on head at (x, y)
def draw_person(canvas, x, y, color, band_color, skin, shadow_color=SHADOW):
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((x - 38, y + 99, x + 38, y + 121), fill=shadow_color)
    draw.rounded_rectangle((x - 36, y + 28, x + 36, y + 119), radius=36, fill=band_color)
    draw.rounded_rectangle((x - 36, y + 28, x + 36, y + 96), radius=36, fill=color,
                           corners=(True, True, False, False))
    circle(draw, x, y, 28, skin)
    draw.chord((x - 28, y - 28, x + 28, y + 28), 203, 337, fill=HAIR)
    circle(draw, x - 10, y + 3, 3.2, HAIR)
    circle(draw, x + 10, y + 3, 3.2, HAIR)
    draw.arc((x - 10, y + 4, x + 10, y + 18), 20, 160, fill=HAIR, width=3)


def draw_scaled_person(canvas, x, y, color, band_color, skin, scale, shadow_color=SHADOW):
    sheet = Image.new("RGBA", (260, 300), (0, 0, 0, 0))
    draw_person(sheet, 130, 60, color, band_color, skin, shadow_color)
    w = int(260 * scale)
    h = int(300 * scale)
    sheet = sheet.resize((w, h), Image.LANCZOS)
    canvas.paste(sheet, (int(x - 130 * scale), int(y - 60 * scale)), sheet)


# White rounded top sheet where page body begins
def draw_bottom_sheet(canvas, top_y, radius=60):
    draw = ImageDraw.Draw(canvas)
    w, h = canvas.size
    draw.rounded_rectangle((0, top_y, w, h + 100), radius=radius,
                           fill=k.WHITE, corners=(True, True, False, False))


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

    draw_person(img, 256, 480, k.ORANGE, BAND_1, SKIN_1)
    draw_person(img, 503, 480, k.PINK, BAND_2, SKIN_2)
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

    # Radar rings centered around the right-side pin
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
    circle(draw, 575, 235, 95, accent)
    circle(draw, 355, 22, 46, accent)
    sparkle(draw, 465, 58, 10)
    sparkle(draw, 646, 52, 8)

    if slide_index == 0:
        draw_pin(sheet, 578, 86, 38, shadow)
    elif slide_index == 1:
        ring(draw, 576, 122, 68, 4, k.WHITE)
        ring(draw, 576, 122, 38, 4, k.WHITE)
        draw_tile(sheet, 576, 122, k.BLUE, k.BLUE_DARK, "pin", 0, 0.68)
    else:
        draw_tile(sheet, 576, 122, k.PINK, k.PINK_DARK, "people", -6, 0.80)

    draw.text((38, 30), line1, font=load_font(38, True), fill=k.WHITE)
    draw.text((38, 76), line2, font=load_font(38, True), fill=k.WHITE)
    draw.text((38, 142), sub, font=load_font(22), fill=k.WHITE)

    mask = Image.new("L", (684, 244), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 683, 243), radius=48, fill=255)
    out = Image.new("RGBA", (684, 244), (0, 0, 0, 0))
    out.paste(sheet, (0, 0), mask)
    return out


# ---------- Buttons, Icons, Badges, Popups ----------

# Round 3D arrow button on Start page (display 65 x 65, drawn 130 x 130)
def make_arrow_button():
    img = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((4, 12, 125, 127), fill=k.BLUE_DARK)
    draw.ellipse((4, 4, 125, 119), fill=k.BLUE)
    stroke(draw, [(45, 61), (84, 61)], 5)
    stroke(draw, [(72, 48), (84, 61), (72, 74)], 5)
    return img


# Standalone 3D icon tile with safe padding (display size x size)
def make_icon_tile(color, edge_color, icon_name, size=48):
    sheet = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    draw_tile(sheet, 110, 110, color, edge_color, icon_name, 0, 1.0)
    crop = sheet.crop((56, 56, 164, 166))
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
        stroke(draw, [(cx - 22, cy + 2), (cx - 6, cy + 18), (cx + 24, cy - 16)], 9, k.WHITE)
    elif kind == "error":
        stroke(draw, [(cx - 18, cy - 18), (cx + 18, cy + 18)], 9, k.WHITE)
        stroke(draw, [(cx + 18, cy - 18), (cx - 18, cy + 18)], 9, k.WHITE)
    elif kind == "warning":
        stroke(draw, [(cx, cy - 22), (cx, cy + 4)], 9, k.WHITE)
        circle(draw, cx, cy + 20, 5.5, k.WHITE)
    else:
        circle(draw, cx, cy - 18, 5.5, k.WHITE)
        stroke(draw, [(cx, cy - 4), (cx, cy + 22)], 9, k.WHITE)
    return img


# Bottom navigation icons (display 24 x 24, drawn 56 x 56)
def make_nav_icon(name, active=False):
    color = k.BLUE if active else k.GRAY
    img = Image.new("RGBA", (56, 56), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if name == "home":
        stroke(draw, [(8, 28), (28, 10), (48, 28)], 4, color)
        stroke(draw, [(13, 25), (13, 46), (43, 46), (43, 25)], 4, color)
        stroke(draw, [(23, 46), (23, 35), (33, 35), (33, 46)], 4, color)
    elif name == "explore":
        ring(draw, 28, 28, 20, 4, color)
        draw.polygon([(37, 19), (32, 32), (19, 37), (24, 24)], outline=color, width=3)
    elif name == "nearby":
        draw.arc((12, 8, 44, 40), 150, 30, fill=color, width=4)
        stroke(draw, [(14, 32), (28, 50), (42, 32)], 4, color)
        ring(draw, 28, 24, 6, 3, color)
    elif name == "notifications":
        draw.arc((16, 10, 40, 34), 180, 360, fill=color, width=4)
        stroke(draw, [(16, 22), (16, 34), (10, 40)], 4, color)
        stroke(draw, [(40, 22), (40, 34), (46, 40)], 4, color)
        stroke(draw, [(10, 40), (46, 40)], 4, color)
        draw.arc((22, 38, 34, 50), 0, 180, fill=color, width=4)
        stroke(draw, [(28, 6), (28, 10)], 4, color)
    elif name == "me":
        ring(draw, 28, 17, 9, 4, color)
        draw.arc((10, 31, 46, 67), 180, 360, fill=color, width=4)
    elif name == "wishlist":
        stroke(draw, [(16, 8), (40, 8), (40, 48), (28, 38), (16, 48), (16, 8)], 4, color)
    elif name == "search":
        ring(draw, 24, 24, 14, 4, color)
        stroke(draw, [(35, 35), (46, 46)], 4, color)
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


# Verified green check badge (display 20 x 20)
def make_verified_badge():
    img = Image.new("RGBA", (44, 44), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ring(draw, 22, 22, 18, 4, k.MINT)
    stroke(draw, [(13, 23), (20, 30), (31, 15)], 4, k.MINT)
    return img


# Round white overlay button for Detail header ("back", "heart", or "heart_filled")
def make_round_button(kind="back"):
    img = Image.new("RGBA", (78, 78), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((2, 2, 75, 75), fill=k.WHITE)
    if kind == "back":
        stroke(draw, [(26, 39), (52, 39)], 4, k.TEXT)
        stroke(draw, [(36, 29), (26, 39), (36, 49)], 4, k.TEXT)
    else:
        pts = [(39 + dx * 17, 38 + dy * 17) for (dx, dy) in HEART_POINTS]
        if kind == "heart_filled":
            draw.polygon(pts, fill=k.PINK)
        else:
            draw.line(pts + [pts[0]], fill=k.PINK, width=4, joint="curve")
    return img


# Schedule date tile: short weekday on top, big day number below
def make_date_tile(day_short, day_num, color, edge_color, size=48):
    sheet = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    draw.rounded_rectangle((61, 72, 159, 162), radius=34, fill=edge_color)
    draw.rounded_rectangle((61, 62, 159, 152), radius=34, fill=color)
    draw.text((110, 88), day_short, font=load_font(24, True), fill=k.WHITE, anchor="mm")
    draw.text((110, 122), str(day_num), font=load_font(44, True), fill=k.WHITE, anchor="mm")
    crop = sheet.crop((56, 56, 164, 166))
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
# Uses custom image from banners/ if available, else generates a unique category banner.
def make_detail_banner(community):
    banner_path = _locate_banner_file(community)
    if banner_path is not None:
        try:
            photo = Image.open(banner_path).convert("RGBA")
            fitted = ImageOps.fit(photo, (760, 380), method=Image.LANCZOS)
            # Subtle dark top scrim so the white Back and Heart buttons stay readable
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

    # Deterministic variation based on community ID so each community looks distinct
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
    draw_scaled_person(img, 380, 168, k.MINT, BAND_3, SKIN_2, 1.12, shadow)
    draw_scaled_person(img, 585, 196, k.PINK, BAND_2, SKIN_1, 0.96, shadow)

    # Category & city pill tag near top center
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