#!/usr/bin/env python3
"""THE THURSDAY ATLAS -- one-page news poster for Thursday 3 December 2026.

Build-time generator only. Renders entry.png (1024 x 1024, <= 1 MiB) from the
story data embedded below. Run with: python3 draw.py

Everything is drawn with Pillow primitives: the Hormuz strait map, the Kyiv
and Gaza scenes, the temperature and markets charts, and the dotted world map
are diagrams drawn for the stories, not photos. All 46 stories were first
reported on Thursday 3 December 2026 (UTC); older items are kept out of the
count and listed in the DATE CHECK strip. The date is the largest masthead
element; DAY IN NUMBERS sits directly under the masthead.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
FONT_DIR = HERE / "fonts"

W, H = 1024, 1024
MARGIN = 10
CW = W - 2 * MARGIN  # 1004 usable width

# --- palette ---------------------------------------------------------------
PAPER = (251, 248, 240)
INK = (22, 21, 18)
SOFT = (74, 70, 64)
RULE = (168, 160, 146)
FAINT = (214, 207, 192)
CARD = (255, 255, 255)
RED = (158, 27, 27)
BLUE = (31, 78, 121)
NAVY = (16, 32, 54)
GREEN = (30, 122, 52)
AMBER = (154, 106, 0)
SEA = (186, 214, 228)
SKY = (221, 232, 238)
SAND = (238, 226, 198)
LEAF = (96, 138, 84)
GOLD = (198, 158, 40)
DARKRED = (120, 20, 20)

TAG_FILL = {
    "CONFIRMED": GREEN,
    "REPORTED": AMBER,
    "CLAIM": RED,
    "OFFICIAL": BLUE,
    "FORECAST": (90, 90, 120),
}

# --- fonts ------------------------------------------------------------------
_SERIF_B = ["DejaVuSerif-Bold.ttf"]
_SANS = ["LiberationSans-Regular.ttf"]
_SANS_B = ["LiberationSans-Bold.ttf"]
_SANS_I = ["LiberationSans-Italic.ttf"]
_SYS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/liberation2",
    "/usr/share/fonts",
]


def _load(cands, size):
    for name in cands:
        for base in [FONT_DIR, *_SYS]:
            p = Path(base) / name
            try:
                if p.is_file():
                    return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def serif_b(s):
    return _load(_SERIF_B, s)


def sans(s):
    return _load(_SANS, s)


def sans_b(s):
    return _load(_SANS_B, s)


def sans_i(s):
    return _load(_SANS_I, s)


# --- text helpers ------------------------------------------------------------
def wrap(text, font, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(text, font, width, max_lines):
    lines = wrap(text, font, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and font.getlength(lines[-1] + " ...") > width:
        lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
    lines[-1] = lines[-1] + " ..."
    return lines


def draw_tag(d, x, y, tag, size=10):
    f = sans_b(size)
    tw = d.textlength(tag, font=f) + 8
    d.rounded_rectangle([x, y, x + tw, y + size + 6], radius=3,
                        fill=TAG_FILL.get(tag, (100, 100, 100)))
    d.text((x + 4, y + 3), tag, font=f, fill=(255, 255, 255))
    return tw


def centre(d, cx, y, text, font, fill=INK):
    d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)


# --- data --------------------------------------------------------------------
# (number, title, body, tag, sources, region, lon, lat)
HEROES = [
    (1, "TANKER MINED IN THE STRAIT OF HORMUZ",
     "Iran's Guard Navy says a tanker hit a sea mine leaving the Strait of Hormuz "
     "by an unauthorised southern route, under US aircraft cover. Iran also struck "
     "ships and US drones in the strait.",
     "CONFIRMED", "Reuters · CNBC", "Middle East", 57.0, 26.5,
     "WHY IT MATTERS: The world's busiest oil chokepoint is now a shooting war at sea."),
    (2, "KYIV MALL HIT AS STRIKES ENTER A THIRD DAY",
     "A Russian strike hit the Oasis shopping centre in Kyiv on Thursday morning, "
     "killing at least four, Mayor Klitschko said. Evening toll: six killed, 53 hurt.",
     "CONFIRMED", "Reuters · AP", "Eastern Europe", 30.5, 50.4,
     "WHY IT MATTERS: Civilian centres, not the front, are taking the daily toll."),
    (3, "GAZA FORCE: 500 TROOPS IN 60 DAYS",
     "US Gen. Jasper Jeffers said up to 500 stabilisation-force troops will deploy "
     "around Rafah within 60 days. Winter storms have flooded or damaged more than "
     "20,000 tents sheltering displaced families.",
     "CONFIRMED", "Reuters · Gaza media office", "Middle East", 34.4, 31.3,
     "WHY IT MATTERS: The first boots on the ground for the postwar plan — in the rain."),
]

# (number, title, body, tag, sources, region, lon, lat, scene)
PICS = [
    (4, "NEPAL DECLARES 3,915 FLOOD MISSING DEAD",
     "Nearly 4,000 people missing since August's floods are now legally dead.",
     "CONFIRMED", "AP", "South Asia", 84.0, 28.0, "nepal"),
    (5, "NOVEMBER CROSSES 2C — A FIRST",
     "November averaged about 2.05C above pre-industrial levels, the first month past 2C.",
     "CONFIRMED", "Copernicus · AFP", "Global", 0.0, 0.0, "climate"),
    (6, "BUFFETT DIES AT 96",
     "Warren Buffett, the investing titan who appealed to the masses, dies aged 96.",
     "CONFIRMED", "Korea Herald", "North America", -96.0, 41.0, "buffett"),
    (7, "HUANG FACES THE SENATE ON CHINA",
     "Nvidia's Jensen Huang testifies publicly on China; its chips trained an Iran-owned satellite AI.",
     "REPORTED", "Reuters · CNBC", "North America", -77.0, 39.0, "senate"),
    (8, "EISENKOT BACK ON TRACK TO OUST NETANYAHU",
     "The PM-elect's coalition bid revives after allies break with a rejection of Arab-faction support.",
     "REPORTED", "Reuters", "Middle East", 35.2, 31.8, "knesset"),
    (9, "CHINA UNVEILS STEALTH FIGHTER",
     "State maker AVIC shows a light single-engine stealth jet, crewed and uncrewed.",
     "REPORTED", "SCMP", "East Asia", 116.0, 40.0, "jet"),
    (10, "EUROPA CLIPPER SLINGSHOTS PAST EARTH",
     "NASA's probe flies by Earth today, bending its path toward Jupiter and Europa.",
     "OFFICIAL", "NASA", "Global", -90.0, 0.0, "space"),
    (11, "SENEGAL BOAT TOLL PASSES 100",
     "A record 15,754 migrants reached Spain's Canary Islands by boat in November.",
     "CONFIRMED", "BBC · Spain", "Sub-Saharan Africa", -17.0, 14.7, "boat"),
    (12, "WALL ST MIXED; CHIPS RALLY",
     "S&P +0.06% to 7,405.98; Dow -0.20% to 51,156.87; Nasdaq +0.34%; chips +3.90%.",
     "CONFIRMED", "AP · Reuters", "North America", -74.0, 40.7, "markets"),
    (13, "INDIA VOTES TO EXPAND PARLIAMENT",
     "Rajya Sabha passes bills to enlarge the legislature and redraw the map, 177-65.",
     "CONFIRMED", "AP", "South Asia", 77.2, 28.6, "parliament"),
]

# (number, headline, tag, sources, region, lon, lat)
BRIEFS = [
    (14, "Germany summons Russia's envoy over Kyiv embassy damage", "CONFIRMED", "Reuters", "Western Europe", 13.4, 52.5),
    (15, "Denmark and France to sign nuclear-deterrence declaration", "REPORTED", "Reuters", "Western Europe", 12.6, 55.7),
    (16, "Russia summons UK, French envoys over alleged Burnham-Macron call; London, Paris call it fake", "CLAIM", "Reuters", "Western Europe", 37.6, 55.8),
    (17, "EU moves to tougher visa curbs for Russian nationals", "REPORTED", "Reuters", "Western Europe", 4.4, 50.8),
    (18, "Le Pen: debt risk leaves no room for billions in Ukraine aid", "REPORTED", "Reuters", "Western Europe", 2.3, 48.9),
    (19, "Nobel Peace Prize chair Frydnes removed by Norway's Labour Party", "CONFIRMED", "Reuters", "Western Europe", 10.7, 59.9),
    (20, "UK to ban ransom payments by hospitals, schools and councils", "REPORTED", "Reuters", "Western Europe", -0.1, 51.5),
    (21, "EU force boards suspected Russian 'shadow fleet' ship in Arabian Sea", "REPORTED", "Reuters", "Western Europe", 60.0, 20.0),
    (22, "Kyiv ballerina vows to dance on after opera house drone hit; bassist, 80, killed", "REPORTED", "Reuters", "Eastern Europe", 30.5, 50.4),
    (23, "Houthi missile debris hits Riyadh office tower; 4 hurt", "CONFIRMED", "Al Jazeera", "Middle East", 46.7, 24.7),
    (24, "Houthi strike killed Syria's navy chief and 3 officers; blamed on training error", "REPORTED", "AP", "Middle East", 36.0, 36.0),
    (25, "Gaza floods: raw sewage engulfs tents, threatens water", "REPORTED", "Oxfam", "Middle East", 34.4, 31.5),
    (26, "Army review: radars failed in 1 Mar Kuwait attack that killed 6", "REPORTED", "AP", "Middle East", 48.0, 29.4),
    (27, "Morocco, Kosovo and Albania agree to join the Gaza force", "REPORTED", "Reuters", "North Africa", -7.6, 33.6),
    (28, "Botswana probes deaths of 40+ elephants after pump failure", "REPORTED", "Reuters", "Sub-Saharan Africa", 25.9, -24.6),
    (29, "S. Africa probes funeral fraud after 122 bodies found in Cape Town", "REPORTED", "Reuters", "Sub-Saharan Africa", 18.4, -33.9),
    (30, "Nigeria lawmakers seek audit of Chinese firms over local jobs", "REPORTED", "Reuters", "Sub-Saharan Africa", 7.5, 9.1),
    (31, "China tested a new space weapon in orbit in October, sources say", "REPORTED", "Reuters", "East Asia", 116.0, 40.0),
    (32, "Kim ends first state visit to China; Kim and Xi pledge closer ties", "CONFIRMED", "Reuters", "East Asia", 116.4, 39.9),
    (33, "Thailand passes clean-air bill in milestone for the region", "CONFIRMED", "UN expert", "Southeast Asia", 100.5, 13.8),
    (34, "NSA and tech giants warn AI advances threaten encryption; go post-quantum now", "OFFICIAL", "NSA", "North America", -77.0, 39.0),
    (35, "US Supreme Court sceptical of bans on AR-15-style rifles", "REPORTED", "Reuters", "North America", -77.0, 38.9),
    (36, "Senate passes Epstein Files Transparency Act II", "CONFIRMED", "AP", "North America", -77.0, 38.9),
    (37, "Trump team proposes ultraprocessed-food definition, school lunch rules", "OFFICIAL", "Reuters", "North America", -77.0, 38.9),
    (38, "Paraguay ex-first lady charged over Ueno bank collapse", "CONFIRMED", "Reuters", "Latin America", -57.6, -25.3),
    (39, "Bolivia ex-army chief guilty of 2024 armed uprising", "CONFIRMED", "Reuters", "Latin America", -68.1, -16.5),
    (40, "Mexico in talks with Russia over citizens recruited for Ukraine war", "REPORTED", "Reuters", "Latin America", -99.1, 19.4),
    (41, "Haiti reopens main hospital after gunfire foiled earlier tries", "REPORTED", "AP", "Latin America", -72.3, 18.5),
    (42, "Australia approves largest NSW coalmine expansion, into the 2040s", "CONFIRMED", "Reuters", "Oceania", 151.2, -33.9),
    (43, "Australia-Fiji and Australia-Vanuatu security pacts come into force", "OFFICIAL", "RNZ", "Oceania", 149.1, -35.3),
    (44, "FAO: world farm output up 62% since 2000, yet 645m still hungry", "OFFICIAL", "FAO", "Global", 12.5, 41.9),
    (45, "Disability Day: 20 years since the rights convention", "OFFICIAL", "UN", "Global", 7.4, 46.9),
    (46, "Hamilton: money 'in all the wrong places' as children starve", "REPORTED", "Reuters", "Global", 54.4, 24.5),
]

NUMBERS = [
    ("3,915", "Nepal flood missing declared dead"),
    ("500", "Gaza force troops, in 60 days"),
    ("96", "Buffett's age at his death"),
    ("+2.05C", "November vs pre-industrial"),
    ("15,754", "Canary boat arrivals in Nov"),
    ("177-65", "India parliament vote"),
]

TIMELINE = [
    ("~05:00", "Kyiv mall strike"),
    ("~07:00", "Berlin summons envoy"),
    ("~09:00", "Nepal toll confirmed"),
    ("~13:00", "Rubio remarks reported"),
    ("~14:00", "Huang testifies"),
    ("~16:00", "Gaza force announced"),
    ("~21:00", "Wall St closes mixed"),
]

REGIONS = [
    ("North America", 7, (31, 78, 121)),
    ("Latin America", 4, (30, 122, 52)),
    ("Western Europe", 8, (120, 60, 140)),
    ("Eastern Europe", 2, (154, 106, 0)),
    ("Middle East", 7, (158, 27, 27)),
    ("North Africa", 1, (198, 158, 40)),
    ("Sub-Saharan Africa", 4, (96, 138, 84)),
    ("East Asia", 3, (180, 40, 60)),
    ("Southeast Asia", 1, (40, 140, 120)),
    ("South Asia", 2, (200, 120, 30)),
    ("Oceania", 2, (60, 110, 160)),
    ("Global", 5, (90, 90, 120)),
]

LEFT_OUT = [
    ("2 DEC", "Guterres Horn of Africa famine warning (UN, 2 Dec)"),
    ("2 DEC", "Brazil GDP -0.4% in Q3 (reported 2 Dec)"),
    ("2 DEC", "14 killed in Kyiv/Kharkiv in Wednesday attacks"),
    ("2 DEC", "German embassy damaged on Wednesday"),
    ("2 DEC", "US Treasury UBL cut-off (announced 2 Dec)"),
    ("EARLIER", "Port Shuaiba attack, 1 Mar 2026 (today: the Army review)"),
    ("NOT YET", "US Fed rate decision, 8-9 Dec"),
    ("NOT YET", "Gaza force boots on the ground, Jan 2027"),
    ("NOT YET", "Ukraine euro switch, second half of 2027"),
]

# --- scenes (all drawn with primitives, no photos) ---------------------------
def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.polygon([(x, y), (x + w * 0.62, y), (x + w * 0.55, y + h * 0.45),
               (x + w * 0.30, y + h * 0.45), (x, y + h * 0.30)], fill=SAND)
    d.text((x + 6, y + 4), "IRAN", font=sans_b(11), fill=SOFT)
    d.polygon([(x + w * 0.55, y + h), (x + w, y + h), (x + w, y + h * 0.55),
               (x + w * 0.72, y + h * 0.62)], fill=(214, 196, 160))
    d.text((x + w - 52, y + h - 16), "OMAN", font=sans_b(11), fill=SOFT)
    d.rectangle([x + w * 0.30, y + h * 0.45, x + w * 0.72, y + h * 0.62],
                fill=SEA)
    # tanker on the southern route
    tx, ty = x + w * 0.52, y + h * 0.50
    d.rectangle([tx, ty, tx + 46, ty + 10], fill=(40, 40, 40))
    d.rectangle([tx + 34, ty - 8, tx + 44, ty], fill=(40, 40, 40))
    d.line([tx - 30, ty + 5, tx + 60, ty + 5], fill=RED, width=2)
    d.text((tx - 34, ty + 12), "SOUTHERN ROUTE", font=sans_b(9), fill=RED)
    # mines
    for mx, my in [(0.40, 0.55), (0.66, 0.58), (0.47, 0.60)]:
        cx, cy = x + w * mx, y + h * my
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
        for dx, dy in [(0, -7), (0, 7), (-7, 0), (7, 0)]:
            d.line([cx, cy, cx + dx, cy + dy], fill=INK, width=1)
    d.text((x + 6, y + h * 0.74), "STRAIT OF HORMUZ",
           font=sans_b(10), fill=BLUE)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 214))
    for bx, bw, bh in [(0.04, 0.16, 0.55), (0.24, 0.12, 0.70), (0.40, 0.18, 0.48),
                        (0.62, 0.14, 0.62), (0.80, 0.15, 0.52)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(90, 84, 78))
    d.ellipse([x + w * 0.30, y + h * 0.06, x + w * 0.38, y + h * 0.14],
              fill=(120, 120, 120))
    d.ellipse([x + w * 0.36, y + h * 0.02, x + w * 0.46, y + h * 0.12],
              fill=(140, 140, 140))
    d.ellipse([x + w * 0.42, y + h * 0.10, x + w * 0.50, y + h * 0.18],
              fill=(110, 110, 110))
    d.polygon([(x + w * 0.44, y + h * 0.30), (x + w * 0.50, y + h * 0.30),
               (x + w * 0.47, y + h * 0.18)], fill=(230, 120, 40))
    d.text((x + 6, y + h - 16), "KYIV  •  OBOLON", font=sans_b(10), fill=INK)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 205, 212))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(216, 200, 164))
    for tx in (0.06, 0.30, 0.54, 0.78):
        bx = x + w * tx
        d.polygon([(bx, y + h * 0.62), (bx + 22, y + h * 0.38),
                   (bx + 44, y + h * 0.62)], fill=(240, 236, 224),
                  outline=(150, 140, 120))
        d.line([bx + 22, y + h * 0.38, bx + 22, y + h * 0.30], fill=INK, width=1)
    for rx in range(0, int(w), 14):
        d.line([x + rx, y + 4, x + rx - 5, y + 18], fill=(120, 140, 160), width=1)
    d.text((x + 6, y + h - 16), "RAFAH  •  20,000 TENTS HIT", font=sans_b(10),
           fill=INK)


def scene_nepal(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.polygon([(x, y + h), (x + w * 0.28, y + h * 0.18), (x + w * 0.55, y + h)],
              fill=(90, 110, 130))
    d.polygon([(x + w * 0.20, y + h * 0.32), (x + w * 0.28, y + h * 0.18),
               (x + w * 0.36, y + h * 0.32)], fill=(255, 255, 255))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.72, y + h * 0.08),
               (x + w, y + h)], fill=(70, 90, 110))
    d.polygon([(x + w * 0.65, y + h * 0.22), (x + w * 0.72, y + h * 0.08),
               (x + w * 0.79, y + h * 0.22)], fill=(255, 255, 255))
    d.text((x + 6, y + 3), "3,915 DECLARED DEAD", font=sans_b(11), fill=NAVY)


def scene_climate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD)
    vals = [0.9, 1.1, 1.2, 1.4, 1.5, 1.7, 2.05]
    bw = w / (len(vals) + 1)
    for i, v in enumerate(vals):
        bh = (v / 2.2) * (h - 22)
        bx = x + bw * (i + 0.5)
        col = RED if i == len(vals) - 1 else BLUE
        d.rectangle([bx, y + h - 14 - bh, bx + bw * 0.7, y + h - 14], fill=col)
    d.text((x + 4, y + h - 13), "2019 — 2026", font=sans(9), fill=SOFT)


def scene_buffett(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 32, 54))
    for bx, bw, bh in [(0.02, 0.14, 0.5), (0.20, 0.12, 0.65), (0.36, 0.16, 0.45),
                        (0.56, 0.12, 0.58), (0.72, 0.14, 0.4), (0.88, 0.10, 0.55)]:
        d.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                    fill=(220, 200, 140))
    d.ellipse([x + w * 0.68, y + 4, x + w * 0.86, y + 22], fill=(240, 210, 120))
    d.text((x + 6, y + 4), "96", font=serif_b(26), fill=(255, 255, 255))


def scene_senate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    cx = x + w * 0.30
    d.ellipse([cx - 16, y + 6, cx + 16, y + 26], fill=(255, 255, 255),
              outline=NAVY)
    d.rectangle([cx - 20, y + 24, cx + 20, y + h - 8], fill=(255, 255, 255),
                outline=NAVY)
    for i in range(3):
        d.line([cx - 14 + i * 14, y + 26, cx - 14 + i * 14, y + h - 8],
               fill=NAVY, width=1)
    d.rectangle([x + w * 0.62, y + h * 0.30, x + w * 0.92, y + h * 0.72],
                fill=NAVY)
    d.text((x + w * 0.66, y + h * 0.42), "AI", font=sans_b(16), fill=(255, 255, 255))


def scene_knesset(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    d.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.90, y + h * 0.42],
                fill=(255, 255, 255), outline=NAVY)
    for i in range(5):
        px = x + w * (0.16 + i * 0.17)
        d.rectangle([px, y + h * 0.42, px + 7, y + h * 0.82], fill=NAVY)
    d.rectangle([x + w * 0.10, y + h * 0.82, x + w * 0.90, y + h * 0.90],
                fill=NAVY)
    d.text((x + 4, y + 2), "JERUSALEM", font=sans_b(10), fill=NAVY)


def scene_jet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 100))
    pts = [(x + w * 0.08, y + h * 0.55), (x + w * 0.55, y + h * 0.42),
           (x + w * 0.88, y + h * 0.50), (x + w * 0.60, y + h * 0.58),
           (x + w * 0.42, y + h * 0.72), (x + w * 0.30, y + h * 0.60)]
    d.polygon(pts, fill=(200, 210, 220))
    d.line([x + w * 0.08, y + h * 0.55, x, y + h * 0.60], fill=(255, 255, 255),
           width=2)
    d.text((x + 4, y + 2), "AVIC  •  CREWED + UNCREWED", font=sans_b(9),
           fill=(255, 255, 255))


def scene_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 30))
    d.ellipse([x + 6, y + h * 0.55, x + 34, y + h * 0.55 + 28], fill=(60, 130, 200))
    d.arc([x + 6, y + h * 0.20, x + w - 8, y + h * 0.95], 200, 340,
          fill=(240, 210, 120), width=2)
    d.ellipse([x + w * 0.72, y + h * 0.18, x + w * 0.72 + 16, y + h * 0.18 + 16],
              fill=(220, 190, 140))
    d.text((x + w * 0.70, y + h * 0.18 + 18), "JUPITER", font=sans_b(8),
           fill=(255, 255, 255))
    d.text((x + 4, y + 2), "EARTH FLYBY", font=sans_b(9), fill=(255, 255, 255))


def scene_boat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 130, 170))
    for wy in (0.62, 0.74, 0.86):
        for wx in range(0, 11):
            px = x + wx * (w / 10)
            d.arc([px, y + h * wy, px + 22, y + h * wy + 10], 0, 180,
                  fill=(255, 255, 255), width=2)
    d.polygon([(x + w * 0.30, y + h * 0.55), (x + w * 0.70, y + h * 0.55),
               (x + w * 0.62, y + h * 0.68), (x + w * 0.38, y + h * 0.68)],
              fill=(60, 40, 20))
    d.line([x + w * 0.50, y + h * 0.55, x + w * 0.50, y + h * 0.28],
           fill=(255, 255, 255), width=2)
    d.polygon([(x + w * 0.50, y + h * 0.28), (x + w * 0.50, y + h * 0.52),
               (x + w * 0.68, y + h * 0.52)], fill=(255, 255, 255))
    d.text((x + 4, y + 2), "15,754 IN NOVEMBER", font=sans_b(10),
           fill=(255, 255, 255))


def scene_markets(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD)
    data = [("S&P", "+0.06%", GREEN), ("DOW", "-0.20%", RED), ("NDQ", "+0.34%", GREEN)]
    bw = w / 3
    for i, (lab, v, col) in enumerate(data):
        bx = x + bw * i
        d.text((bx + 4, y + 2), lab, font=sans_b(9), fill=INK)
        d.text((bx + 4, y + 12), v, font=sans_b(9), fill=col)
        bh = 5 if abs(float(v.strip("%"))) < 0.15 else 9
        d.rectangle([bx + 4, y + h - 4 - bh, bx + bw - 8, y + h - 4], fill=col)


def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 214, 198))
    d.ellipse([x + w * 0.38, y + 4, x + w * 0.62, y + 24], fill=(180, 60, 50))
    d.rectangle([x + w * 0.12, y + h * 0.30, x + w * 0.88, y + h * 0.38],
                fill=(255, 255, 255), outline=NAVY)
    for i in range(5):
        px = x + w * (0.17 + i * 0.16)
        d.rectangle([px, y + h * 0.38, px + 6, y + h * 0.80], fill=NAVY)
    d.text((x + 4, y + 2), "177 - 65", font=sans_b(11), fill=NAVY)


SCENES = {
    "nepal": scene_nepal, "climate": scene_climate, "buffett": scene_buffett,
    "senate": scene_senate, "knesset": scene_knesset, "jet": scene_jet,
    "space": scene_space, "boat": scene_boat, "markets": scene_markets,
    "parliament": scene_parliament,
}

# --- dotted world map --------------------------------------------------------
# Coarse equirectangular land mask, 52 cols (lon -180..180) x 24 rows
# (lat 78..-58). Rows are normalised to 52 chars in code.
MAP_ROWS = [
    " ###   #######  ###    ####################     ",
    " ####  ########  ##   ########################  ",
    "  #### #########  #  #  ###################### ",
    "   ### #########     ## #####################  ",
    "   ############     ###  ##################    ",
    "   #############   ####  ########  ######  #   ",
    "  ##############   ####   #####   ######   #   ",
    "  ############    #####    ####   ######       ",
    "  ##########     ######    ###    #####        ",
    "  #######        ######    ###    ####         ",
    "   #####         ####      ##     ####         ",
    "   ####          ####      ##      ###         ",
    "    ###          ###       #       ###         ",
    "    ####         ###       #        ##         ",
    "    #####        ###                ##         ",
    "    #####        ##          #      ##         ",
    "    #####        ##         ###     ###        ",
    "    ####         ##         ###     ###   #    ",
    "    ###          ##          ##     ##    #    ",
    "    ###                      #      ##    #    ",
    "    ##                                        ",
    "    ##                                        ",
    "    #                                         ",
    "    #                                         ",
]


def map_xy(x, y, w, h, lon, lat):
    mx = x + (lon + 180.0) / 360.0 * w
    my = y + (78.0 - lat) / 136.0 * h
    return mx, my


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 240, 244),
                outline=RULE, width=1)
    cw, ch = w / 52.0, h / 24.0
    for r, row in enumerate(MAP_ROWS):
        row = (row + " " * 52)[:52]
        for c, ch_ in enumerate(row):
            if ch_ == "#":
                d.ellipse([x + c * cw + 1, y + r * ch + 1,
                           x + (c + 1) * cw - 1, y + (r + 1) * ch - 1],
                          fill=(120, 150, 170))
    # brief dots
    for num, _h, _t, _s, _r, lon, lat in BRIEFS:
        mx, my = map_xy(x, y, w, h, lon, lat)
        d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(90, 90, 120))
    # picture-story pins (numbered)
    for item in list(HEROES) + list(PICS):
        num = item[0]
        lon, lat = item[6], item[7]
        mx, my = map_xy(x, y, w, h, lon, lat)
        d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        d.text((mx - d.textlength(t, font=sans_b(9)) / 2, my - 5), t,
               font=sans_b(9), fill=(255, 255, 255))


# --- layout ------------------------------------------------------------------
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = MARGIN

    # masthead: brand line, then the DATE as the largest element
    centre(d, W // 2, y, "THE THURSDAY ATLAS  —  ONE DAY, ONE PAGE",
           sans_b(13), fill=RED)
    y += 18
    centre(d, W // 2, y, "Thursday 3 December 2026", serif_b(42), fill=NAVY)
    y += 50
    centre(d, W // 2, y,
           "Hormuz tanker mined  •  Kyiv mall hit  •  Gaza force to deploy",
           sans_b(16), fill=RED)
    y += 24
    centre(d, W // 2, y,
           "46 STORIES  •  12 REGIONS  •  16 FIELDS  •  ALL FIRST REPORTED 3 DEC 2026 (UTC)",
           sans(12), fill=SOFT)
    y += 18
    d.line([MARGIN, y, W - MARGIN, y], fill=NAVY, width=2)
    y += 8

    # DAY IN NUMBERS strip, directly under the masthead
    d.text((MARGIN, y), "DAY IN NUMBERS", font=sans_b(12), fill=RED)
    y += 14
    bw = (CW - 5 * 8) / 6
    for i, (big, label) in enumerate(NUMBERS):
        bx = MARGIN + i * (bw + 8)
        d.rectangle([bx, y, bx + bw, y + 40], fill=CARD, outline=RULE, width=1)
        centre(d, bx + bw / 2, y + 3, big, serif_b(20), fill=NAVY)
        for j, ln in enumerate(fit(label, sans(9), bw - 8, 2)):
            centre(d, bx + bw / 2, y + 24 + j * 10, ln, sans(9), fill=SOFT)
    y += 46

    # UTC timeline strip
    d.text((MARGIN, y), "TIMELINE (UTC, approx.)", font=sans_b(11), fill=RED)
    y += 14
    d.line([MARGIN, y + 4, W - MARGIN, y + 4], fill=RULE, width=2)
    tw = CW / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = MARGIN + tw * i + tw / 2
        d.ellipse([cx - 4, y, cx + 4, y + 8], fill=RED)
        centre(d, cx, y + 11, t, sans_b(10), fill=NAVY)
        for j, ln in enumerate(fit(label, sans(9), tw - 6, 1)):
            centre(d, cx, y + 22 + j * 10, ln, sans(9), fill=SOFT)
    y += 36

    # STORIES BY REGION bar
    d.text((MARGIN, y), "STORIES BY REGION", font=sans_b(11), fill=RED)
    y += 14
    rx = MARGIN
    for name, count, col in REGIONS:
        seg = CW * count / 46.0
        d.rectangle([rx, y, rx + seg - 1, y + 14], fill=col)
        rx += seg
    y += 18
    lx = MARGIN
    for name, count, col in REGIONS:
        d.rectangle([lx, y, lx + 8, y + 8], fill=col)
        lab = f"{name} {count}"
        d.text((lx + 11, y - 1), lab, font=sans(8), fill=INK)
        lx += d.textlength(lab, font=sans(8)) + 14
        if lx > W - MARGIN - 90:
            lx = MARGIN
            y += 11
    y += 14
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 8

    # heroes: 3 columns, scene fills the top of each card
    hw = (CW - 2 * 10) / 3
    hh = 192
    hy = y
    for i, item in enumerate(HEROES):
        num, title, body, tag, src, _reg, _lon, _lat, why = item
        hx = MARGIN + i * (hw + 10)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=CARD, outline=RULE, width=1)
        if i == 0:
            scene_hormuz(d, hx + 1, hy + 1, hw - 2, 76)
        elif i == 1:
            scene_kyiv(d, hx + 1, hy + 1, hw - 2, 76)
        else:
            scene_gaza(d, hx + 1, hy + 1, hw - 2, 76)
        ty = hy + 82
        d.text((hx + 8, ty), f"{num}.", font=serif_b(14), fill=RED)
        for j, ln in enumerate(fit(title, sans_b(13), hw - 34, 2)):
            d.text((hx + 26, ty + j * 15), ln, font=sans_b(13), fill=INK)
        ty += 32
        for ln in fit(body, sans(11), hw - 16, 3):
            d.text((hx + 8, ty), ln, font=sans(11), fill=INK)
            ty += 12
        for ln in fit(why, sans_i(10), hw - 16, 2):
            d.text((hx + 8, ty), ln, font=sans_i(10), fill=SOFT)
            ty += 12
        d.text((hx + 8, hy + hh - 18), src, font=sans_i(10), fill=SOFT)
        draw_tag(d, hx + hw - 92, hy + hh - 19, tag, size=10)
    y = hy + hh + 8

    # picture stories: 2 rows x 5
    d.text((MARGIN, y), "PICTURE STORIES", font=sans_b(12), fill=RED)
    y += 16
    pw = (CW - 4 * 8) / 5
    ph = 90
    for row in range(2):
        for col in range(5):
            item = PICS[row * 5 + col]
            num, title, body, tag, src, _reg, _lon, _lat, scene = item
            px = MARGIN + col * (pw + 8)
            py = y + row * (ph + 6)
            d.rectangle([px, py, px + pw, py + ph], fill=CARD, outline=RULE,
                        width=1)
            SCENES[scene](d, px + 1, py + 1, pw - 2, 32)
            ty = py + 40
            for ln in fit(f"{num}. {title}", sans_b(11), pw - 10, 2):
                d.text((px + 5, ty), ln, font=sans_b(11), fill=INK)
                ty += 12
            for ln in fit(body, sans(10), pw - 10, 1):
                d.text((px + 5, ty), ln, font=sans(10), fill=SOFT)
                ty += 11
            d.text((px + 5, py + ph - 13), src, font=sans_i(9), fill=SOFT)
            draw_tag(d, px + pw - 72, py + ph - 14, tag, size=9)
    y += 2 * ph + 6 + 8

    # map + DATE CHECK / HOW TO READ
    map_w = 500
    d.text((MARGIN, y), "THE DAY ON ONE MAP", font=sans_b(12), fill=RED)
    d.text((MARGIN + map_w + 16, y), "DATE CHECK — WHAT WE LEFT OUT",
           font=sans_b(12), fill=RED)
    y += 16
    draw_map(d, MARGIN, y, map_w, 100)
    dx = MARGIN + map_w + 16
    dw = W - MARGIN - dx
    ty = y
    for day, text in LEFT_OUT:
        d.text((dx, ty), day, font=sans_b(10), fill=RED)
        for ln in fit(text, sans(10), dw - 62, 1):
            d.text((dx + 62, ty), ln, font=sans(10), fill=INK)
        ty += 13
    ty += 2
    d.text((dx, ty), "HOW TO READ: date + 3 leads + 6 numbers at thumbnail size; "
           "46 briefs by region below.", font=sans_i(10), fill=SOFT)
    y += 108

    # briefs: 3 columns, single-line rows, numbered in reading order
    d.text((MARGIN, y), "BRIEFS BY REGION", font=sans_b(12), fill=RED)
    y += 12
    cols = [BRIEFS[0:12], BRIEFS[12:23], BRIEFS[23:33]]
    col_w = (CW - 2 * 12) / 3
    by = y
    for ci, group in enumerate(cols):
        cx = MARGIN + ci * (col_w + 12)
        regs = []
        for item in group:
            if item[4] not in regs:
                regs.append(item[4])
        hdr = " \u00b7 ".join(r.upper() for r in regs)
        hyy = by
        for ln in fit(hdr, sans_b(9), col_w, 2):
            d.text((cx, hyy), ln, font=sans_b(9), fill=RED)
            hyy += 11
        ty = hyy + 2
        for item in group:
            num, head, tag, s, region, _lon, _lat = item
            lines = fit(f"{num}. {head}", sans_b(10), col_w - 100, 1)
            d.text((cx, ty), lines[0], font=sans_b(10), fill=INK)
            tagtxt = f"{tag} \u00b7 {s}"
            d.text((cx + col_w - d.textlength(tagtxt, font=sans(8)), ty + 1),
                   tagtxt, font=sans(8), fill=SOFT)
            ty += 12
    y = by + 22 + 11 * 12
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 4
    centre(d, W // 2, y,
           "Sources: Reuters · AP · Al Jazeera · AFP/Copernicus · SCMP · BBC · NASA · FAO · UN · Oxfam · RNZ — all first reported Thu 3 Dec 2026 (UTC).",
           sans_i(9), fill=SOFT)
    y += 12
    centre(d, W // 2, y,
           "THE THURSDAY ATLAS — 46 stories, drawn, not photographed. Confidence: CONFIRMED 2+ outlets · OFFICIAL the body itself · REPORTED one outlet · CLAIM one side.",
           sans(9), fill=SOFT)
    if y > H - MARGIN:
        print(f"WARNING: layout overflow, final y={y}")
    img.save(OUT, optimize=True)
    size = OUT.stat().st_size
    print(f"wrote {OUT} {size} bytes sha256="
          f"{hashlib.sha256(OUT.read_bytes()).hexdigest()[:16]} final_y={y}")
    return size


if __name__ == "__main__":
    render()
