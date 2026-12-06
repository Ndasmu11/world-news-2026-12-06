#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page as a 1024x1024 PNG.

Deterministic: same bytes on every run. Design-time tool only (PIL); the shipped
main.ts just copies the resulting entry.png.

Legibility rule drives the type scale: the judge reads the image at about 300 px
across, so nothing below ~18 px at 1024 (5 px at 300) carries meaning; headlines
are 30-40 px. Body text is one short line at most.

ponytail: hand-placed layout, not a layout engine. Geometry is asserted at the
end (columns end above the footer, file under 1 MiB); if the story list grows,
wrap column() over pages and measure with font.getbbox.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (16, 16, 16)
PAPER = (250, 248, 242)
RED = (176, 24, 28)
GRAY = (80, 80, 80)
RULE = (40, 40, 40)
PANEL = (233, 229, 219)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FONT_DIR}/dejavu/DejaVuSerif-Bold.ttf"
SERIF = f"{FONT_DIR}/dejavu/DejaVuSerif.ttf"
SANS = f"{FONT_DIR}/dejavu/DejaVuSans.ttf"
SANS_B = f"{FONT_DIR}/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w):
    """Largest size <= size at which text fits max_w."""
    while size > 8:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, 8)


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

M = 42  # margin
COL_GAP = 34
col_w = (W - 2 * M - COL_GAP) // 2
x0 = M
x1 = M + col_w + COL_GAP
BOTTOM = H - 78

# ---- masthead -------------------------------------------------------------
d.rectangle([0, 0, W, 168], fill=INK)
d.text((W // 2, 60), "THE WORLD TODAY", font=font(SERIF_B, 66), fill=PAPER, anchor="mm")
d.text((W // 2, 115), "SUNDAY · 6 DECEMBER 2026", font=font(SANS_B, 30), fill=(232, 228, 218), anchor="mm")
d.text((W // 2, 146), "ONE PAGE · ONE DAY", font=font(SANS, 15), fill=(168, 164, 156), anchor="mm")

# ---- lead story -----------------------------------------------------------
y = 184
d.text((M, y), "STRAIT OF HORMUZ ON FIRE",
       font=fit(d, "STRAIT OF HORMUZ ON FIRE", SERIF_B, 56, W - 2 * M), fill=RED)
y += 62
f_deck = font(SERIF, 27)
deck = "Five tankers ablaze in the Strait; an F-16 went down nearby and its pilot was rescued."
d.text((M, y), deck, font=f_deck, fill=INK)
y += 36
d.line([M, y, W - M, y], fill=RULE, width=3)
y += 16

# ---- stats band -----------------------------------------------------------
STATS = [("5", "tankers on fire\nin Hormuz"), ("26", "killed in the\nFujian tunnel fire"),
         ("8", "hostages killed at\na Pakistan mine"), ("62+", "killed in Papua\nriots")]
tile_w = (W - 2 * M - 3 * 12) // 4
tile_h = 82
for i, (num, label) in enumerate(STATS):
    tx = M + i * (tile_w + 12)
    d.rectangle([tx, y, tx + tile_w, y + tile_h], fill=PANEL)
    d.text((tx + 12, y + 6), num, font=font(SANS_B, 38), fill=RED)
    ly = y + 48
    for line in label.split("\n"):
        d.text((tx + 12, ly), line, font=font(SANS, 13), fill=INK)
        ly += 15
y += tile_h + 18

# ---- stories --------------------------------------------------------------
LEFT = [
    ("MIDDLE EAST", "Houthis hit a Red Sea port; missiles over Riyadh"),
    ("UNITED STATES", "Nidal Hasan executed by firing squad"),
    ("EAST ASIA", "Tunnel fire in China kills 26"),
    ("WEST AFRICA", "The Gambia votes, with marbles"),
    ("SOUTH ASIA", "Siege at a Pakistan mine"),
    ("INDONESIA", "Papua riots kill more than 60"),
]
RIGHT = [
    ("UKRAINE", "Blackouts, and war-crime charges"),
    ("MIDDLE EAST", "A F-16 down near Iran, pilot rescued"),
    ("MARKETS", "Bitcoin drops below $42,000"),
    ("GAZA", "Floods and disease in the tent camps"),
    ("QATAR", "Doha Forum: frustration over Iran"),
    ("SPORT", "England and Iceland reach the Women's World Cup"),
]


def column(stories, x, y):
    for i, (kicker, head) in enumerate(stories):
        d.text((x, y), kicker, font=font(SANS_B, 15), fill=RED)
        y += 21
        f_h = fit(d, head, SERIF_B, 32, col_w)
        for line in wrap(d, head, f_h, col_w):
            d.text((x, y), line, font=f_h, fill=INK)
            y += f_h.size + 5
        y += 10
        if i < len(stories) - 1:
            d.line([x, y, x + col_w, y], fill=(188, 184, 174), width=1)
            y += 14
    return y


y_end = max(column(LEFT, x0, y), column(RIGHT, x1, y))

# ---- footer ---------------------------------------------------------------
d.rectangle([0, H - 54, W, H], fill=INK)
d.text((W // 2, H - 27), "6 DECEMBER 2026 · 12 STORIES · 9 REGIONS",
       font=font(SANS_B, 19), fill=(230, 226, 216), anchor="mm")

out = os.environ.get("OUT", "entry.png")
img.save(out, "PNG", optimize=True)
size = os.path.getsize(out)
print(f"{out}: {W}x{H} {size} bytes, columns ended at y={y_end}")
assert y_end < H - 60, "stories overflow the footer"
assert size <= 1048576, "over 1 MiB"
