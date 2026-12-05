#!/usr/bin/env python3
"""news-image-20261205 — "THE WORLD", a one-page front page summing up
Saturday 5 December 2026 in a single 1024x1024 PNG.

Drawn entirely with PIL primitives. Deterministic: fixed seed, no network,
no timestamps in the image. Writes /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png when set).
"""
import glob
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 22                      # outer margin
SEED = 20261205
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# ---------------------------------------------------------------- palette
PAPER = (248, 243, 232)
INK = (22, 22, 24)
SOFT = (64, 62, 55)
FAINT = (120, 116, 104)
RED = (172, 32, 32)
NAVY = (26, 46, 86)
BLUE = (32, 92, 158)
GOLD = (176, 132, 40)
RULE = (150, 144, 128)
LIGHT = (233, 227, 212)
OCEAN = (214, 228, 236)
LAND = (206, 198, 172)
LAND_LINE = (122, 116, 98)

# ---------------------------------------------------------------- fonts
def _find_font(name):
    for cand in ("/usr/share/fonts/truetype/dejavu/" + name,
                 "/usr/share/fonts/dejavu/" + name,
                 "/usr/share/fonts/truetype/liberation/" + name):
        if os.path.exists(cand):
            return cand
    hits = sorted(glob.glob("/usr/share/fonts/**/" + name, recursive=True))
    return hits[0] if hits else None


def _font(name, size):
    path = _find_font(name)
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


SERIF_B = lambda s: _font("DejaVuSerif-Bold.ttf", s)     # masthead
SANS = lambda s: _font("DejaVuSans.ttf", s)
SANS_B = lambda s: _font("DejaVuSans-Bold.ttf", s)

# ---------------------------------------------------------------- text utils
def tw(d, s, f):
    return d.textlength(s, font=f)


def trunc(d, s, f, maxw, ell="\u2026"):
    if d.textlength(s, font=f) <= maxw:
        return s
    while s and d.textlength(s + ell, font=f) > maxw:
        s = s[:-1]
    return s + ell


def wrap(d, s, f, maxw):
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def centre(d, s, f, cx, y, fill):
    d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


# ---------------------------------------------------------------- data
# (headline, summary, source, mark)  mark: \u25cf confirmed, \u25d0 developing
NA = [
    ("MEASLES SURGE", "6,943 US cases in 2026, 3\u00d7 2025 total", "CDC", "\u25cf"),
    ("KENNEDY CENTER", "Judge lets Trump close it, not demolish", "AP", "\u25cf"),
    ("EPSTEIN FILES", "Senate lets victims sue for the files", "AP", "\u25cf"),
    ("BOLTON JAILED", "Ex-Trump aide gets 6 months for files", "AP", "\u25cf"),
    ("FLU SURGING", "Holiday crowds fuel a US flu wave", "AP", "\u25d0"),
    ("FORT HOOD", "Court won't stop attacker's execution", "AP", "\u25cf"),
    ("G20 IN FLORIDA", "Trump: Putin unlikely to attend G20", "Reuters", "\u25cf"),
    ("WILDLIFE CROSSING", "Huge crossing opens over LA freeway", "AP", "\u25cf"),
    ("TEXAS STANDOFF", "4 deputies hurt, suspect dead in Houston", "AP", "\u25cf"),
]
SA = [
    ("CUBA AIRSPACE", "Havana condemns 'flagrant' jet flyover", "AP", "\u25cf"),
    ("HAITI HOSPITAL", "New public hospital opens, beating gangs", "AP", "\u25cf"),
    ("HUMAN ZOO", "After 134 years, 6 dead head home", "AFP", "\u25cf"),
]
EU = [
    ("SAROV BLAST", "5 dead at Russia's top nuclear centre", "AP", "\u25cf"),
    ("KYIV STRIKES", "25 killed; German embassy hit", "Reuters", "\u25cf"),
    ("UK\u2013FRANCE DENY CALL", "No leaders' call; envoys summoned", "Reuters", "\u25cf"),
    ("CHESS GAME 9", "Gukesh draws; Sindarov leads 5.5\u20133.5", "FIDE", "\u25cf"),
    ("ZELENSKYY PLEA", "Kyiv wants interceptors, hits arms plant", "Reuters", "\u25cf"),
    ("SHADOW FLEET", "Leaders meet in Paris to target fleet", "AFP", "\u25cf"),
    ("RUSSELL BRAND", "Actor appeals rape conviction", "BBC", "\u25cf"),
    ("CYBER DEFENCES", "Europe boosts cyber security", "Reuters", "\u25d0"),
    ("VATICAN REPORT", "Many nuns, friars abused by superiors", "AP", "\u25cf"),
]
ME = [
    ("HORMUZ DRONE", "US destroys 2nd Iranian sea drone", "CENTCOM", "\u25cf"),
    ("GAZA FLOODS", "Floods kill child; UN alarm in West Bank", "Al Jazeera", "\u25cf"),
    ("SYRIA DEBTS", "Damascus won't pay Assad-era debts", "Reuters", "\u25cf"),
    ("UN WATER SUMMIT", "Abu Dhabi judged on 'what we do'", "Xinhua", "\u25cf"),
]
AF = [
    ("EBOLA OUTBREAK", "12,500+ cases, 6,166 deaths", "Africa CDC", "\u25cf"),
    ("SUDAN DRONE", "UN condemns strike on guesthouse", "UN", "\u25cf"),
    ("CHEETAH CUBS", "Botswana-born cheetah births four cubs", "The Hindu", "\u25cf"),
]
SASIA = [
    ("RBI RATE HIKE", "India raises repo rate to 6%", "Reuters", "\u25cf"),
    ("OLYMPIC CHIEF", "Gagan Narang takes Olympic body helm", "The Hindu", "\u25cf"),
    ("INDIA BILLS", "Rajya Sabha passes two key bills", "The Hindu", "\u25cf"),
    ("HASINA RETURN", "Ex-PM plans December return to Dhaka", "The Hindu", "\u25d0"),
]
EASIA = [
    ("KIM RETURNS", "Kim back after first China state visit", "Xinhua", "\u25cf"),
    ("JOSHUA WONG", "HK activist appeals 10-year sentence", "AP", "\u25cf"),
    ("JAPAN MARRIAGE", "Court recognises overseas gay marriage", "AP", "\u25cf"),
    ("CHINA JAILS", "US researcher jailed before summit", "AP", "\u25cf"),
    ("SOUTH KOREA", "Ex-president's term cut over drones", "AP", "\u25cf"),
    ("OKINAWA RULES", "US sets new off-base rules after murder", "AP", "\u25cf"),
    ("TESLA FSD", "Full Self-Driving launches in China", "Reuters", "\u25cf"),
    ("TSMC $100BN", "Trump hails AI lead; TSMC pledges $100bn", "Reuters", "\u25cf"),
]
SEASIA = [
    ("DUTERTE TESTIFIES", "VP defends accounts at trial", "Manila Times", "\u25cf"),
    ("DUTERTE TRIAL", "VP blasts 'persecution' at trial", "Manila Times", "\u25cf"),
]
OCEANIA = [
    ("PAPUA UNREST", "62 killed in riots \u2014 see lead story", "Al Jazeera", "\u25cf"),
    ("EL NI\u00d1O RECORD", "Strongest El Ni\u00f1o on record, into 2027", "WMO", "\u25cf"),
]

# grid rows: (region name, accent colour, icon key, stories)
REGIONS = [
    [("NORTH AMERICA", NAVY, "capitol", NA),
     ("SOUTH AMERICA", (46, 110, 60), "mountain", SA),
     ("EUROPE", BLUE, "chess", EU)],
    [("MIDDLE EAST", (146, 74, 32), "mosque", ME),
     ("AFRICA", (176, 110, 30), "acacia", AF),
     ("SOUTH ASIA", (110, 60, 130), "lotus", SASIA)],
    [("EAST ASIA", RED, "pagoda", EASIA),
     ("SOUTHEAST ASIA", (20, 120, 110), "palm", SEASIA),
     ("OCEANIA / PACIFIC", (40, 100, 140), "wave", OCEANIA)],
]

NUMBERS = [
    ("62", "killed in Papua riots"),
    ("12,500+", "Ebola cases, 6,166 dead"),
    ("6,943", "US measles cases in 2026"),
    ("3.2%", "OECD growth forecast"),
    ("5.5\u20133.5", "chess lead, Sindarov"),
    ("25", "killed in Kyiv strikes"),
    ("$100bn", "TSMC pledge to the US"),
]

# (UTC hour, minute, event) — times approximate, as reported through the day
TIMELINE = [
    (1, 0, "Kyiv strikes toll"),
    (3, 0, "Papua toll put at 62"),
    (6, 0, "Ebola passes 12,500"),
    (8, 30, "RBI hikes rate to 6%"),
    (10, 0, "Lagarde wins WEF chair"),
    (12, 0, "Chess Game 9 drawn"),
    (14, 0, "Epstein bill passes"),
    (16, 0, "Bitcoin slides ~14%"),
    (18, 0, "AI principles unveiled"),
    (20, 0, "Christmas Tree lit"),
    (22, 0, "Spotify musical twins"),
]

# (lon, lat, label or None, label dx, label dy)
MAP_DOTS = [
    (-95, 39, "USA", 5, -5), (-118, 34, None, 0, 0), (-82, 23, "Cuba", 5, 4),
    (-72, 18, None, 0, 0), (-48, -15, None, 0, 0), (30, 50, "Kyiv", 5, -12),
    (2, 49, "Paris", -38, -5), (0, 51, None, 0, 0),
    (6, 46, None, 0, 0), (43, 55, None, 0, 0), (56, 26, None, 0, 0),
    (34, 31, "Gaza", 5, 4), (54, 24, None, 0, 0), (23, -2, None, 0, 0),
    (8, 9, None, 0, 0), (77, 29, "Delhi", 5, -12),
    (90, 24, None, 0, 0), (116, 40, "Beijing", -32, -12), (121, 15, "Manila", 5, 4),
    (127, 37, None, 0, 0), (140, 36, None, 0, 0), (114, 22, None, 0, 0),
    (126, 26, None, 0, 0), (126, 39, None, 0, 0), (140, -4, None, 0, 0),
]

# rough continent outlines in (lon, lat)
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-30, 68), (-25, 76), (-45, 80), (-60, 76)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-50, -30),
     (-58, -38), (-65, -45), (-70, -52), (-73, -40), (-80, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (18, 56),
     (21, 55), (24, 59), (30, 60), (30, 70), (20, 70), (12, 65), (5, 60),
     (-5, 58), (-10, 52), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -28), (12, -18), (9, -1), (-8, 4)],
    [(30, 70), (40, 68), (60, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (160, 70), (178, 66), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 40), (130, 33), (127, 35), (122, 30), (120, 22), (110, 20),
     (105, 10), (100, 8), (98, 15), (92, 16), (88, 22), (80, 13), (77, 8),
     (72, 20), (66, 25), (60, 25), (57, 26), (52, 26), (48, 30), (44, 29),
     (40, 31), (36, 36), (30, 36), (27, 40), (23, 40), (20, 45), (25, 50),
     (30, 55)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (146, -19),
     (142, -11), (137, -12), (132, -12), (126, -14), (122, -17)],
    [(131, -1), (138, -2), (141, -3), (147, -6), (150, -10), (146, -8),
     (141, -8), (136, -4)],
    [(167, -45), (174, -41), (178, -38)],
]


# ---------------------------------------------------------------- drawn art
def draw_icon(d, key, x, y, s, col):
    """Small thematic icon inside a s x s box at (x, y)."""
    if key == "capitol":  # dome + columns
        d.pieslice([x + s * 0.22, y + s * 0.08, x + s * 0.78, y + s * 0.55],
                   180, 360, fill=col)
        d.rectangle([x + s * 0.18, y + s * 0.52, x + s * 0.82, y + s * 0.58], fill=col)
        for i in range(4):
            cx = x + s * (0.26 + i * 0.16)
            d.rectangle([cx, y + s * 0.58, cx + s * 0.05, y + s * 0.86], fill=col)
        d.rectangle([x + s * 0.14, y + s * 0.86, x + s * 0.86, y + s * 0.92], fill=col)
        d.line([x + s * 0.5, y + s * 0.02, x + s * 0.5, y + s * 0.1], fill=col, width=2)
    elif key == "mountain":  # peaks + sun
        d.polygon([(x, y + s * 0.9), (x + s * 0.35, y + s * 0.3),
                   (x + s * 0.55, y + s * 0.6), (x + s * 0.75, y + s * 0.25),
                   (x + s, y + s * 0.9)], fill=col)
        d.ellipse([x + s * 0.68, y + s * 0.02, x + s * 0.9, y + s * 0.24], fill=GOLD)
        d.ellipse([x + s * 0.28, y + s * 0.3, x + s * 0.4, y + s * 0.42], fill=PAPER)
    elif key == "chess":  # 4x4 board + piece
        cell = s / 4
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    d.rectangle([x + c * cell, y + r * cell,
                                 x + (c + 1) * cell, y + (r + 1) * cell], fill=col)
        d.ellipse([x + s * 0.55, y + s * 0.05, x + s * 0.8, y + s * 0.3], fill=RED)
        d.rectangle([x + s * 0.58, y + s * 0.22, x + s * 0.77, y + s * 0.42], fill=RED)
    elif key == "mosque":  # dome + minaret
        d.pieslice([x + s * 0.2, y + s * 0.25, x + s * 0.62, y + s * 0.68],
                   180, 360, fill=col)
        d.rectangle([x + s * 0.2, y + s * 0.62, x + s * 0.62, y + s * 0.9], fill=col)
        d.rectangle([x + s * 0.72, y + s * 0.08, x + s * 0.8, y + s * 0.9], fill=col)
        d.polygon([(x + s * 0.68, y + s * 0.1), (x + s * 0.76, y - s * 0.04),
                   (x + s * 0.84, y + s * 0.1)], fill=col)
        d.line([x + s * 0.41, y + s * 0.1, x + s * 0.41, y + s * 0.26], fill=col, width=2)
    elif key == "acacia":  # flat-top tree
        d.polygon([(x + s * 0.05, y + s * 0.32), (x + s * 0.95, y + s * 0.32),
                   (x + s * 0.8, y + s * 0.14), (x + s * 0.2, y + s * 0.14)], fill=col)
        d.polygon([(x + s * 0.46, y + s * 0.32), (x + s * 0.54, y + s * 0.32),
                   (x + s * 0.6, y + s * 0.9), (x + s * 0.4, y + s * 0.9)], fill=col)
        d.ellipse([x + s * 0.7, y + s * 0.02, x + s * 0.92, y + s * 0.24], fill=GOLD)
    elif key == "lotus":  # petals
        for dx, ang in ((-0.34, -30), (-0.17, -14), (0, 0), (0.17, 14), (0.34, 30)):
            cx = x + s * 0.5 + dx * s
            d.pieslice([cx - s * 0.1, y + s * 0.15, cx + s * 0.1, y + s * 0.75],
                       270 - 40 + ang, 270 + 40 + ang, fill=col)
        d.arc([x + s * 0.08, y + s * 0.62, x + s * 0.92, y + s * 0.95],
              0, 180, fill=col, width=2)
    elif key == "pagoda":  # stacked roofs
        for i, wdt in enumerate((0.9, 0.74, 0.58)):
            yy = y + s * (0.18 + i * 0.26)
            d.polygon([(x + s * (0.5 - wdt / 2), yy + s * 0.14),
                       (x + s * 0.5, yy),
                       (x + s * (0.5 + wdt / 2), yy + s * 0.14),
                       (x + s * (0.5 + wdt / 2 - 0.06), yy + s * 0.2),
                       (x + s * (0.5 - wdt / 2 + 0.06), yy + s * 0.2)], fill=col)
            d.rectangle([x + s * 0.42, yy + s * 0.2, x + s * 0.58, yy + s * 0.28],
                        fill=col)
        d.rectangle([x + s * 0.3, y + s * 0.9, x + s * 0.7, y + s * 0.96], fill=col)
    elif key == "palm":  # palm tree
        d.line([x + s * 0.5, y + s * 0.35, x + s * 0.44, y + s * 0.92],
               fill=col, width=3)
        for dx, dy in ((-0.36, -0.05), (-0.28, 0.12), (0.28, 0.12), (0.36, -0.05),
                       (-0.2, -0.18), (0.2, -0.18)):
            d.arc([x + s * (0.5 + dx - 0.18), y + s * (0.2 + dy - 0.12),
                   x + s * (0.5 + dx + 0.18), y + s * (0.2 + dy + 0.12)],
                  200 if dx < 0 else 340, 200 + 140 if dx < 0 else 340 + 140,
                  fill=col, width=2)
        d.ellipse([x + s * 0.72, y + s * 0.05, x + s * 0.94, y + s * 0.27], fill=GOLD)
    elif key == "wave":  # sun over waves
        d.ellipse([x + s * 0.3, y + s * 0.06, x + s * 0.7, y + s * 0.46], fill=GOLD)
        for i, yy in enumerate((0.58, 0.72, 0.86)):
            d.arc([x + s * 0.05, y + s * yy, x + s * (0.45 + 0.12 * i),
                   y + s * (yy + 0.22)], 0, 180, fill=col, width=2)
            d.arc([x + s * (0.5 + 0.12 * i), y + s * yy, x + s * 0.95,
                   y + s * (yy + 0.22)], 0, 180, fill=col, width=2)


def draw_spot(d, key, x, y, s):
    """One of four small spot illustrations, s x s at (x, y)."""
    if key == "satellite":
        d.rectangle([x + s * 0.36, y + s * 0.4, x + s * 0.64, y + s * 0.6], fill=NAVY)
        d.rectangle([x + s * 0.06, y + s * 0.42, x + s * 0.32, y + s * 0.58], fill=BLUE)
        d.rectangle([x + s * 0.68, y + s * 0.42, x + s * 0.94, y + s * 0.58], fill=BLUE)
        d.line([x + s * 0.5, y + s * 0.4, x + s * 0.72, y + s * 0.14], fill=NAVY, width=2)
        d.ellipse([x + s * 0.68, y + s * 0.06, x + s * 0.82, y + s * 0.2], fill=GOLD)
        for sx, sy in ((0.12, 0.2), (0.88, 0.82), (0.2, 0.86)):
            d.ellipse([x + s * sx, y + s * sy, x + s * sx + 2, y + s * sy + 2], fill=GOLD)
    elif key == "drone":
        d.ellipse([x + s * 0.32, y + s * 0.4, x + s * 0.68, y + s * 0.62], fill=INK)
        for cx, cy in ((0.14, 0.2), (0.86, 0.2), (0.14, 0.8), (0.86, 0.8)):
            d.line([x + s * 0.5, y + s * 0.5, x + s * cx, y + s * cy], fill=INK, width=2)
            d.ellipse([x + s * (cx - 0.11), y + s * (cy - 0.06),
                       x + s * (cx + 0.11), y + s * (cy + 0.06)], outline=INK, width=2)
        d.ellipse([x + s * 0.44, y + s * 0.44, x + s * 0.56, y + s * 0.56], fill=RED)
    elif key == "dove":
        d.ellipse([x + s * 0.16, y + s * 0.42, x + s * 0.66, y + s * 0.72], fill=(250, 250, 248))
        d.ellipse([x + s * 0.6, y + s * 0.26, x + s * 0.8, y + s * 0.46], fill=(250, 250, 248))
        d.polygon([(x + s * 0.78, y + s * 0.36), (x + s * 0.94, y + s * 0.4),
                   (x + s * 0.78, y + s * 0.44)], fill=GOLD)
        d.pieslice([x + s * 0.28, y + s * 0.3, x + s * 0.62, y + s * 0.66],
                   300, 60, fill=(210, 208, 200))
        d.line([x + s * 0.72, y + s * 0.62, x + s * 0.9, y + s * 0.78], fill=(46, 110, 60), width=2)
        d.ellipse([x + s * 0.82, y + s * 0.66, x + s * 0.9, y + s * 0.74], fill=(46, 110, 60))
        d.point((x + s * 0.72, y + s * 0.34), fill=INK)
    elif key == "coin":  # bitcoin-style coin with a plain B
        d.ellipse([x + s * 0.1, y + s * 0.1, x + s * 0.9, y + s * 0.9], fill=GOLD)
        d.ellipse([x + s * 0.2, y + s * 0.2, x + s * 0.8, y + s * 0.8],
                  outline=(140, 100, 20), width=2)
        d.text((x + s * 0.36, y + s * 0.24), "B", font=SANS_B(int(s * 0.5)),
               fill=(120, 84, 10))


def draw_lead_scene(d, x0, y0, x1, y1, rng):
    """Papua unrest scene: dusk sky, town skyline, crowd, smoke, flag."""
    w, h = x1 - x0, y1 - y0
    # dusk sky bands
    bands = [(226, 178, 110), (214, 158, 96), (196, 128, 84), (168, 104, 78)]
    for i, col in enumerate(bands):
        d.rectangle([x0, y0 + i * h // 4, x1, y0 + (i + 1) * h // 4], fill=col)
    # low sun
    d.ellipse([x0 + w * 0.68, y0 + h * 0.08, x0 + w * 0.82, y0 + h * 0.3], fill=(244, 214, 140))
    # smoke plumes
    for cx, cy, r in ((0.2, 0.3, 16), (0.26, 0.2, 20), (0.55, 0.34, 14), (0.6, 0.22, 18)):
        d.ellipse([x0 + w * cx - r, y0 + h * cy - r * 0.6,
                   x0 + w * cx + r, y0 + h * cy + r * 0.6], fill=(120, 112, 108))
    # skyline
    base = y0 + h * 0.62
    bx = x0
    while bx < x1 - 8:
        bw = rng.choice([18, 24, 30, 36])
        bh = rng.choice([22, 30, 38, 46])
        d.rectangle([bx, base - bh, bx + bw, base + h * 0.38], fill=(52, 48, 52))
        for wy in range(3):
            for wx in range(max(1, bw // 12)):
                if rng.random() < 0.5:
                    d.rectangle([bx + 4 + wx * 11, base - bh + 5 + wy * 10,
                                 bx + 8 + wx * 11, base - bh + 9 + wy * 10],
                                fill=(244, 200, 90))
        bx += bw + rng.choice([2, 4, 6])
    # flag on a pole
    d.line([x0 + w * 0.86, y0 + h * 0.3, x0 + w * 0.86, y0 + h * 0.62], fill=INK, width=2)
    d.polygon([(x0 + w * 0.86, y0 + h * 0.3), (x0 + w * 0.99, y0 + h * 0.36),
               (x0 + w * 0.86, y0 + h * 0.42)], fill=RED)
    # crowd silhouettes along the street
    cy0 = y0 + h * 0.86
    for i in range(16):
        cx = x0 + 8 + i * (w - 16) / 15 + rng.choice([-2, 0, 2])
        hh = rng.choice([12, 14, 16])
        d.ellipse([cx - 3, cy0 - hh, cx + 3, cy0 - hh + 6], fill=INK)
        d.line([cx, cy0 - hh + 6, cx, cy0], fill=INK, width=3)
        if rng.random() < 0.4:  # raised arm / placard
            d.line([cx, cy0 - hh + 8, cx + 6, cy0 - hh - 2], fill=INK, width=2)
            d.rectangle([cx + 5, cy0 - hh - 8, cx + 13, cy0 - hh - 2],
                        outline=INK, width=1)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=1)


# ---------------------------------------------------------------- layout
COL_GAP = 12
PITCH = 24          # vertical pitch per region story
HDR_H = 22          # region header height


def draw_masthead(d):
    d.rectangle([0, 0, W, 4], fill=INK)
    # corner notes
    f_small = SANS_B(10)
    d.text((M, 14), "ONE PAGE \u00b7 ONE DAY", font=f_small, fill=FAINT)
    r = "EST. 2026 \u00b7 No. 339"
    d.text((W - M - d.textlength(r, font=f_small), 14), r, font=f_small, fill=FAINT)
    centre(d, "THE WORLD", SERIF_B(54), W // 2, 4, INK)
    centre(d, "SATURDAY 5 DECEMBER 2026", SANS_B(15), W // 2, 62, RED)
    centre(d, "DATE-CHECKED 05/12/2026  \u00b7  EVERY STORY SOURCED  \u00b7  v2",
           SANS(9), W // 2, 80, FAINT)
    d.rectangle([M, 92, W - M, 95], fill=INK)
    d.rectangle([M, 97, W - M, 98], fill=INK)


def draw_numbers(d, y):
    f_num, f_lab = SANS_B(17), SANS(9)
    total = W - 2 * M
    bw = (total - 6 * 4) // 7
    for i, (num, lab) in enumerate(NUMBERS):
        x0 = M + i * (bw + 4)
        d.rectangle([x0, y, x0 + bw, y + 38], outline=RULE, width=1)
        d.rectangle([x0, y, x0 + bw, y + 3], fill=RED)
        centre(d, num, f_num, x0 + bw // 2, y + 7, NAVY)
        centre(d, lab, f_lab, x0 + bw // 2, y + 26, SOFT)
    return y + 38


def draw_lead(d, y, rng):
    y1 = y + 120
    # text column
    tx, twd = M, 640
    d.text((tx, y + 2), "LEAD STORY \u2014 INDONESIA", font=SANS_B(11), fill=RED)
    d.text((tx, y + 18), "62 KILLED AS RIOTS", font=SANS_B(26), fill=INK)
    d.text((tx, y + 46), "SWEEP PAPUA", font=SANS_B(26), fill=INK)
    body = ("At least 62 people were killed in violent incidents across "
            "Indonesia's Papua region this week, police said on Friday, "
            "as riots over self-rule flared after the independence "
            "anniversary.")
    f_body = SANS(12)
    yy = y + 78
    for line in wrap(d, body, f_body, twd)[:2]:
        d.text((tx, yy), line, font=f_body, fill=SOFT)
        yy += 15
    d.text((tx, y + 106), "Al Jazeera / AP  \u25cf confirmed",
           font=SANS(10), fill=FAINT)
    # scene column
    draw_lead_scene(d, M + 668, y + 2, W - M, y1, rng)
    return y1 + 4


def draw_regions(d, y0):
    col_w = (W - 2 * M - 2 * COL_GAP) // 3
    f_hdr, f_hl, f_sm = SANS_B(14), SANS_B(12), SANS(11)
    y = y0
    for row in REGIONS:
        heights = [HDR_H + len(stories) * PITCH + 6 for _, _, _, stories in row]
        row_h = max(heights)
        for ci, (name, colour, icon, stories) in enumerate(row):
            bx = M + ci * (col_w + COL_GAP)
            draw_icon(d, icon, bx, y, 18, colour)
            d.text((bx + 22, y + 2), name, font=f_hdr, fill=colour)
            d.rectangle([bx, y + 20, bx + col_w, y + 21], fill=colour)
            yy = y + HDR_H + 4
            for hl, sm, src, mark in stories:
                d.text((bx + 2, yy), trunc(d, hl, f_hl, col_w - 4),
                       font=f_hl, fill=INK)
                line = sm + "  \u00b7  " + src + " " + mark
                d.text((bx + 2, yy + 12), trunc(d, line, f_sm, col_w - 4),
                       font=f_sm, fill=SOFT)
                yy += PITCH
        y += row_h + 6
    return y


def draw_map_panel(d, x0, y0, x1, y1, rng):
    d.text((x0, y0), "THE WORLD TODAY \u2014 WHERE IT HAPPENED",
           font=SANS_B(11), fill=NAVY)
    mx, my = x0, y0 + 18
    band_h = 34
    mb = y1 - band_h          # bottom of the ocean box; legend band below it
    mw, mh = x1 - x0, mb - my
    d.rectangle([mx, my, x1, mb], fill=OCEAN, outline=RULE, width=1)

    def proj(lon, lat):
        px = mx + (lon + 180) / 360.0 * mw
        py = my + (78 - lat) / 138.0 * mh
        return px, py

    # ocean stipple (deterministic)
    for _ in range(500):
        sx = rng.uniform(mx + 4, x1 - 4)
        sy = rng.uniform(my + 4, mb - 4)
        d.point((sx, sy), fill=(170, 190, 205))
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = proj(lon, 78)
        d.line([gx, my, gx, mb], fill=(190, 205, 215), width=1)
    for lat in (60, 30, 0, -30):
        _, gy = proj(0, lat)
        d.line([mx, gy, x1, gy], fill=(190, 205, 215), width=1)
    # dots
    f_lab = SANS_B(9)
    for lon, lat, lab, dx, dy in MAP_DOTS:
        px, py = proj(lon, lat)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED, outline=(255, 255, 255))
        if lab:
            d.text((px + dx, py + dy), lab, font=f_lab, fill=INK)
    # spot illustrations in the legend band along the bottom edge
    spots = [("satellite", "SATELLITE"), ("drone", "DRONE"),
             ("dove", "DOVE"), ("coin", "BITCOIN")]
    sx = x1 - 4 * 62
    for key, cap in spots:
        draw_spot(d, key, sx, y1 - 30, 26)
        d.text((sx - 2, y1 - 3), cap, font=SANS(7), fill=FAINT)
        sx += 62


def draw_timeline(d, x0, y0, x1, y1):
    d.text((x0, y0), "THE DAY IN UTC \u2014 TIMES APPROXIMATE",
           font=SANS_B(11), fill=NAVY)
    d.rectangle([x0, y0 + 16, x1, y0 + 17], fill=RULE)
    f_t, f_e = SANS_B(10), SANS(10)
    col_w = (x1 - x0 - 8) // 2
    for i, (hh, mm, ev) in enumerate(TIMELINE):
        col = i % 2
        row = i // 2
        ex = x0 + col * (col_w + 8)
        ey = y0 + 22 + row * 14
        d.text((ex, ey), "%02d:%02d" % (hh, mm), font=f_t, fill=RED)
        d.text((ex + 34, ey), trunc(d, ev, f_e, col_w - 36), font=f_e, fill=SOFT)


def draw_footer(d, y):
    d.rectangle([M, y, W - M, y + 1], fill=INK)
    centre(d, "Sources: Xinhua \u00b7 AP \u00b7 AFP \u00b7 Al Jazeera \u00b7 Reuters \u00b7 "
              "BBC \u00b7 The Hindu \u00b7 Manila Times \u00b7 Africa CDC \u00b7 FIDE \u00b7 UN",
           SANS(10), W // 2, y + 6, SOFT)
    centre(d, "All stories dated Saturday 5 December 2026  \u00b7  Drawn with PIL, "
              "no network, deterministic  \u00b7  entry.png 1024 \u00d7 1024",
           SANS(9), W // 2, y + 20, FAINT)


def add_texture(img, rng, count):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for _ in range(count):
        x = rng.randrange(W)
        y = rng.randrange(H)
        a = rng.randint(5, 16)
        od.point((x, y), fill=(70, 58, 36, a))
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")


def build():
    rng = random.Random(SEED)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=INK, width=2)

    draw_masthead(d)
    y = draw_numbers(d, 104)
    y = draw_lead(d, y + 6, rng)
    y = draw_regions(d, y + 4)
    map_y0 = y + 2
    map_y1 = 980
    draw_map_panel(d, M, map_y0, M + 626, map_y1, rng)
    draw_timeline(d, M + 638, map_y0, W - M, map_y1)
    draw_footer(d, 986)
    img = add_texture(img, rng, 45000)
    return img


def main():
    img = build()
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "entry.png")
    img.save(path, "PNG")
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
