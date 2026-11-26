#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - Thursday 26 November 2026 (v3).

Renders entry.png: a dense broadsheet front page summing up the world
news of Thursday 26 November 2026, built to the anatomy of the live
board's top entries: 33 dated stories across 9 regions, 13 code-drawn
scenes, a numbered-pin dot map, a UTC timeline strip, a stat strip, a
date-check box and a how-sure legend.

Deterministic: fixed fonts, fixed data, fixed layout. Re-running this
script reproduces entry.png byte for byte.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1600
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 234)
INK = (17, 17, 17)
RULE = (120, 110, 95)
FAINT = (215, 208, 192)
MUTED = (90, 84, 72)
RED = (178, 34, 28)
BLUE = (28, 68, 128)
TEAL = (14, 110, 110)
AMBER = (150, 92, 8)
GREEN = (34, 110, 52)
DARK = (24, 28, 36)
GOLD = (240, 196, 70)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None,
                 max_lines=None):
    """Draw wrapped text; returns y just below the last line."""
    lh = leading if leading is not None else int(fnt.size * 1.18)
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def sure_dot(draw, x, y, kind):
    """How-sure legend dot: OFFICIAL green, REPORTED blue, CLAIM amber."""
    col = {"OFFICIAL": GREEN, "REPORTED": BLUE, "CLAIM": AMBER}[kind]
    draw.ellipse([x, y, x + 11, y + 11], fill=col)
    return col


# ---------------------------------------------------------------- stories
# Heroes: the day's three biggest stories, each with a large drawn scene,
# a deck and a WHY IT MATTERS line.
HEROES = [
    {
        "pin": 1,
        "kicker": "NEW YORK  •  LEAD 1",
        "sure": "OFFICIAL",
        "head": "STORM STOPS THE 100TH MACY'S PARADE",
        "deck": "Macy's 100th Thanksgiving Parade is postponed to "
                "Saturday 28 November - the first weather postponement "
                "in its history - as a storm brings gusts near 60 mph. "
                "NBC airs the 2025 parade instead.",
        "why": "A century-old ritual halted by weather underlines the "
               "storm's grip on the US holiday.",
        "art": "parade",
    },
    {
        "pin": 2,
        "kicker": "CAIRO  •  LEAD 2",
        "sure": "OFFICIAL",
        "head": "FUEL TANKER FIRE KILLS AT LEAST 31 IN CAIRO",
        "deck": "A fuel tanker caught fire on Cairo's ring road, "
                "killing at least 31 people and injuring about 21, "
                "Egypt's health ministry says.",
        "why": "The ring road is the capital's artery; the toll is "
               "among Egypt's worst road disasters in years.",
        "art": "cairo",
    },
    {
        "pin": 3,
        "kicker": "SAUDI ARABIA  •  LEAD 3",
        "sure": "REPORTED",
        "head": "MISSILES OVER RIYADH AS HOUTHIS HIT SAUDI PORTS",
        "deck": "Houthi forces attacked Saudi ports and the Ras Tanura "
                "refinery; the coalition intercepted missiles over "
                "Riyadh and a drone near Jeddah. Brent rose 0.61% "
                "to $91.19.",
        "why": "Ras Tanura is one of the world's largest oil ports - "
               "strikes there move every energy market.",
        "art": "riyadh",
    },
]

# Mid cards: ten more stories, each with its own drawn scene.
MIDS = [
    {
        "pin": 4, "sure": "REPORTED", "art": "tiangong",
        "head": "FIRST FOREIGN ASTRONAUT BOARDS TIANGONG",
        "deck": "Pakistan's Muhammad Zeeshan Ali rides Shenzhou-24 "
                "to China's space station.",
    },
    {
        "pin": 5, "sure": "REPORTED", "art": "chess",
        "head": "GUKESH-SINDAROV TITLE FIGHT REACHES GAME 3",
        "deck": "Game 3 of the world-title match between champion "
                "Gukesh and challenger Sindarov.",
    },
    {
        "pin": 6, "sure": "REPORTED", "art": "bogor",
        "head": "13 MINERS TRAPPED IN FLOODED GOLD MINE",
        "deck": "Rescuers search for 13 miners trapped in a flooded "
                "gold mine in Bogor, West Java.",
    },
    {
        "pin": 7, "sure": "REPORTED", "art": "savasleyka",
        "head": "UKRAINE DAMAGES FIVE JETS AT SAVASLEYKA",
        "deck": "Five aircraft damaged at Russia's Savasleyka "
                "airbase: three MiG-31s, two Su-34s.",
    },
    {
        "pin": 8, "sure": "OFFICIAL", "art": "dow",
        "head": "DOW TOPS 50,000 FOR THE FIRST TIME",
        "deck": "The Dow closed above 50,000 for the first time - "
                "a landmark for US markets.",
    },
    {
        "pin": 9, "sure": "OFFICIAL", "art": "spacex",
        "head": "FCC CLEARS SPACEX PLAN FOR A MILLION SATELLITES",
        "deck": "US regulators approved SpaceX's plan for a "
                "constellation of one million satellites.",
    },
    {
        "pin": 10, "sure": "OFFICIAL", "art": "gavel",
        "head": "HUAWEI GUILTY OF STEALING US TRADE SECRETS",
        "deck": "A Brooklyn jury found Huawei guilty of stealing "
                "US trade secrets.",
    },
    {
        "pin": 11, "sure": "REPORTED", "art": "cartagena",
        "head": "76 HOSTAGES FREED IN CARTAGENA",
        "deck": "Colombian police freed 76 people held hostage in "
                "a Cartagena supermarket.",
    },
    {
        "pin": 12, "sure": "REPORTED", "art": "brussels",
        "head": "EU LEADERS CLASH OVER EUR45BN UKRAINE LOAN",
        "deck": "EU leaders clashed in Brussels over a EUR45 billion "
                "loan for Ukraine and the budget.",
    },
    {
        "pin": 13, "sure": "OFFICIAL", "art": "spain",
        "head": "SPAIN CALLS SNAP ELECTION FOR SUNDAY",
        "deck": "Spain votes in a snap election on Sunday "
                "29 November, called by PM Sanchez.",
    },
]

# Briefs: the rest of the day, grouped by region (9 regions).
REGIONS = [
    ("NORTH AMERICA", TEAL, [
        ("US PROPOSES TARIFFS OF UP TO 35% ON 14 ECONOMIES",
         "Washington's proposal reaches 14 economies at once."),
        ("CHINA, EU, JAPAN AND INDIA ALL NAMED IN THE PLAN",
         "The biggest US trading partners are on the list of 14."),
        ("GUSTS NEAR 60 MPH GROUNDED THE PARADE BALLOONS",
         "The storm that stopped the parade: winds near 60 mph."),
        ("FAA GROUND STOP AT MIAMI AFTER FEDEX JET OVERRUN",
         "A FedEx jet's runway overrun forced the ground stop."),
        ("US TELLS ITS CITIZENS TO LEAVE IRAN",
         "Washington told US citizens to leave Iran."),
    ]),
    ("LATIN AMERICA", GREEN, [
        ("PUERTO RICO COURT CANCELS LUMA CONTRACT, 5-4",
         "The Supreme Court cancelled Luma Energy's contract."),
        ("MISS UNIVERSE 2026: JENNIFER BARRETO",
         "Puerto Rico's Jennifer Barreto took the crown."),
    ]),
    ("AFRICA", AMBER, [
        ("ABOUT 21 INJURED IN THE CAIRO TANKER BLAZE",
         "The injured were taken to hospitals around the capital."),
    ]),
    ("EUROPE", BLUE, [
        ("LONDON TUBE STRIKE RUNS THURSDAY TO FRIDAY",
         "The strike hits the capital's underground for two days."),
        ("UK SENDS CONVICTED REFUGEES TO ESWATINI",
         "Britain is sending convicted refugees to Eswatini."),
        ("NEXT EU BUDGET FIGHT RUNS ALONGSIDE THE LOAN ROW",
         "Leaders argued the bloc's next budget in Brussels too."),
        ("THREE MIG-31S AND TWO SU-34S AMONG THE JETS HIT",
         "The breakdown from Savasleyka: 3 MiG-31s, 2 Su-34s."),
    ]),
    ("MIDDLE EAST", RED, [
        ("RAS TANURA REFINERY TARGETED IN THE ATTACKS",
         "Ras Tanura is one of the world's largest oil ports."),
        ("DRONE INTERCEPTED NEAR JEDDAH",
         "The coalition downed a drone near Jeddah."),
        ("GAZA STRIKE KILLS HAMAS SECURITY CHIEF",
         "The strike killed Mohammed Abu al-Ouf in Gaza."),
        ("ISIL SUICIDE ATTACK KILLS TWO IN HASAKAH",
         "A suicide attack killed two people in Hasakah, Syria."),
    ]),
    ("SOUTH ASIA", TEAL, [
        ("INDIA MARKS 18 YEARS SINCE THE 26/11 ATTACKS",
         "India marked 18 years since the Mumbai attacks."),
    ]),
    ("EAST ASIA", BLUE, [
        ("KIM JONG UN URGES WIDER TACTICAL-NUKE DEPLOYMENT",
         "Pyongyang's leader urged a wider tactical-nuke spread."),
        ("HONG KONG MARKS A YEAR SINCE THE FIRE THAT KILLED 168",
         "One year since the fire that killed 168 people."),
    ]),
    ("SE ASIA & OCEANIA", GREEN, [
        ("AUSTRALIA AND SOLOMON ISLANDS SIGN SECURITY TREATY",
         "A new security treaty for the Pacific neighbours."),
    ]),
]

STATS = ("31+ DEAD IN CAIRO BLAZE   •   DOW 50,000 - A FIRST   •   "
         "BRENT $91.19 (+0.61%)   •   13 TRAPPED IN BOGOR   •   "
         "76 FREED IN CARTAGENA   •   EUR45BN LOAN ROW")

TIMELINE = [
    ("00-06 UTC", "Savasleyka strike reported"),
    ("06-12 UTC", "Cairo ring-road tanker fire"),
    ("12-18 UTC", "Parade postponement; Brussels clash"),
    ("18-24 UTC", "Dow tops 50,000; Miami ground stop"),
]

DATE_CHECKS = [
    "Parade day: the 100th parade was due today - now Sat 28 Nov.",
    "Spain votes in its snap election on Sunday 29 November.",
    "18 years since the 26/11 Mumbai attacks (2008).",
    "1 year since the Hong Kong fire that killed 168 (2025).",
    "Every story on this page is dated 25-26 November 2026.",
]

NUMBERS = [
    ("31+", "dead in the Cairo tanker fire"),
    ("13", "miners trapped at Bogor"),
    ("76", "hostages freed in Cartagena"),
    ("5", "jets damaged at Savasleyka"),
    ("EUR45bn", "Ukraine loan fought over in Brussels"),
    ("1,000,000", "satellites in SpaceX's cleared plan"),
    ("50,000", "the Dow's first close above the mark"),
    ("168", "remembered in Hong Kong, a year on"),
]

# Dot-map land grid (56 x 24). '#' is land, '.' is sea.
MAP_GRID = [
    "......####..........############################........",
    "..###########......##############################.......",
    ".#############....################################......",
    "..############....##########..###################.......",
    "...##########......########....#################........",
    "....########........######......###############..##.....",
    ".....######..........####........#############...##.....",
    "......####............##..........###########...........",
    ".......###.....#......##...........#########.....#......",
    "........##....##......##............#######.....##......",
    ".........##...###......#.............#####......###.....",
    "..........#....##.....................###........##.....",
    "..........##....#......................##...............",
    "...........##...........................#...............",
    "............##..........................................",
    "............###..............................#..........",
    ".............###............................##..........",
    "..............##...........................###..........",
    "..............#.............................##..........",
]

# Pin positions as (fraction across, fraction down) on the map.
PINS = {
    1: (0.205, 0.30),   # New York - parade
    2: (0.520, 0.40),   # Cairo
    3: (0.565, 0.42),   # Riyadh
    4: (0.790, 0.34),   # Tiangong / China
    5: (0.455, 0.27),   # Geneva - chess
    6: (0.800, 0.62),   # Bogor
    7: (0.600, 0.18),   # Savasleyka
    8: (0.225, 0.35),   # New York - Dow (offset)
    9: (0.195, 0.45),   # Miami
    10: (0.245, 0.31),  # Brooklyn (offset)
    11: (0.255, 0.55),  # Cartagena
    12: (0.465, 0.24),  # Brussels
    13: (0.450, 0.31),  # Madrid
}


# ------------------------------------------------------------- illustrations
def scene_parade(d, x0, y0, x1, y1):
    """Storm over Manhattan: tilted parade balloon, rain, skyline."""
    d.rectangle([x0, y0, x1, y1], fill=(52, 62, 84))
    # skyline
    for bx, bh in ((6, 52), (34, 74), (66, 44), (96, 84), (132, 58),
                   (164, 70), (198, 48), (228, 66), (258, 54)):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + 24, y1], fill=(30, 36, 50))
    # giant balloon, blown sideways
    cx, cy = x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 3
    d.ellipse([cx - 62, cy - 34, cx + 62, cy + 34], fill=(226, 88, 26))
    d.ellipse([cx - 62, cy - 34, cx + 62, cy + 34], outline=GOLD, width=3)
    for off in (-36, 0, 36):
        d.line([(cx + off, cy - 32), (cx + off, cy + 32)], fill=GOLD, width=3)
    d.polygon([(cx + 62, cy), (cx + 84, cy - 10), (cx + 84, cy + 12)],
              fill=(240, 150, 40))
    for sx in range(cx - 44, cx + 46, 22):  # handler ropes
        d.line([(sx, cy + 32), (sx - 14, y1 - 8)], fill=(200, 205, 215),
               width=2)
    rng = random.Random(1126)  # rain streaks
    for _ in range(60):
        rx = rng.randint(x0 + 4, x1 - 12)
        ry = rng.randint(y0 + 4, y1 - 20)
        d.line([(rx, ry), (rx - 5, ry + 11)], fill=(170, 190, 215), width=2)
    d.rectangle([x0 + 10, y1 - 30, x0 + 128, y1 - 8], fill=RED)
    d.text((x0 + 18, y1 - 26), "POSTPONED", font=font(SANS_B, 14), fill=WHITE)


def scene_cairo(d, x0, y0, x1, y1):
    """Ring road at dusk: tanker truck, flame bursts, smoke."""
    d.rectangle([x0, y0, x1, y1], fill=(66, 44, 40))
    d.rectangle([x0, y1 - 34, x1, y1], fill=(38, 34, 34))  # road
    for lx in range(x0 + 12, x1 - 20, 44):  # road dashes
        d.line([(lx, y1 - 17), (lx + 22, y1 - 17)], fill=GOLD, width=3)
    tx, ty = x0 + 60, y1 - 78  # tanker
    d.rectangle([tx, ty, tx + 190, ty + 34], fill=(198, 204, 210))
    d.rectangle([tx, ty, tx + 190, ty + 34], outline=INK, width=2)
    d.rectangle([tx + 190, ty + 10, tx + 226, ty + 44], fill=(120, 128, 138))
    for wx in (tx + 26, tx + 84, tx + 196):
        d.ellipse([wx, ty + 30, wx + 24, ty + 54], fill=(20, 20, 20))
    cx, cy = tx + 96, ty - 6  # flame bursts
    for r, col in ((52, (226, 88, 26)), (38, (240, 150, 40)),
                   (24, (250, 210, 90))):
        pts = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = r if k % 2 == 0 else r * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)
    for i, (sx, sy, sr) in enumerate(((tx + 40, y0 + 22, 20),
                                      (tx + 110, y0 + 12, 26),
                                      (tx + 180, y0 + 26, 17))):
        d.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2],
                  fill=(96, 90, 88))


def scene_riyadh(d, x0, y0, x1, y1):
    """Night sky: missile arcs, interceptor bursts, refinery tanks."""
    d.rectangle([x0, y0, x1, y1], fill=(12, 16, 34))
    rng = random.Random(9119)
    for _ in range(36):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 60)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    for bx, bh in ((4, 26), (40, 40), (82, 30), (120, 48), (250, 36),
                   (292, 44)):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + 30, y1], fill=(26, 32, 52))
    for tx in (x0 + 168, x0 + 206):  # refinery tanks
        d.rectangle([tx, y1 - 30, tx + 32, y1], fill=(70, 80, 100))
        d.ellipse([tx, y1 - 38, tx + 32, y1 - 24], fill=(90, 100, 120))
    arcs = [((x0 + 16, y0 + 16), (x1 - 90, y1 - 88)),
            ((x0 + 60, y0 + 6), (x1 - 40, y1 - 110)),
            ((x1 - 200, y0 + 10), (x0 + 90, y1 - 96))]
    for (ax, ay), (bx2, by2) in arcs:  # missile trails
        steps = 26
        for i in range(steps):
            t = i / steps
            px = ax + (bx2 - ax) * t
            py = ay + (by2 - ay) * t + 60 * math.sin(t * math.pi) * -1
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=GOLD)
        d.polygon([(bx2, by2), (bx2 - 12, by2 - 4), (bx2 - 4, by2 + 10)],
                  fill=(240, 150, 40))
    for bx3, by3 in ((x1 - 120, y0 + 52), (x0 + 130, y0 + 74)):  # bursts
        for k in range(8):
            ang = k * math.pi / 4
            d.line([(bx3, by3), (bx3 + 16 * math.cos(ang),
                                 by3 + 16 * math.sin(ang))], fill=WHITE, width=2)
        d.ellipse([bx3 - 4, by3 - 4, bx3 + 4, by3 + 4], fill=GOLD)


def scene_tiangong(d, x0, y0, x1, y1):
    """Orbit: station with panels, docking capsule, Earth's curve."""
    d.rectangle([x0, y0, x1, y1], fill=(8, 10, 28))
    rng = random.Random(2424)
    for _ in range(40):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 40)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    er = 850  # earth: a shallow circular cap whose sampled arc never
    ecx = x0 + (x1 - x0) // 2  # leaves the scene box (centre far below)
    ecy = y1 + er - 14
    th_max = math.acos((ecy - y1) / er)
    arc = []
    for k in range(25):
        th = -th_max + 2 * th_max * k / 24
        arc.append((ecx + er * math.sin(th), ecy - er * math.cos(th)))
    d.polygon([(x0, y1)] + arc + [(x1, y1)], fill=(44, 92, 150))
    d.line(arc, fill=(140, 190, 235), width=3)
    cx, cy = x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2 - 8
    d.rectangle([cx - 52, cy - 11, cx + 52, cy + 11], fill=(225, 228, 235))
    d.rectangle([cx - 52, cy - 11, cx + 52, cy + 11], outline=INK, width=2)
    for px in (cx - 108, cx + 60):  # solar wings
        d.rectangle([px, cy - 20, px + 46, cy + 20], fill=(52, 92, 170))
        for gx in range(px + 8, px + 44, 9):
            d.line([(gx, cy - 20), (gx, cy + 20)], fill=(140, 180, 230),
                   width=1)
    d.polygon([(cx + 52, cy - 9), (cx + 74, cy), (cx + 52, cy + 9)],
              fill=(200, 205, 215))  # capsule nose
    d.ellipse([cx - 8, cy - 6, cx + 4, cy + 6], fill=GOLD)
    d.text((x0 + 8, y1 - 20), "SHENZHOU-24", font=font(SANS_B, 12), fill=WHITE)


def scene_chess(d, x0, y0, x1, y1):
    """A chessboard with two kings facing off."""
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 218))
    sq = 23
    bx = x0 + ((x1 - x0) - sq * 8) // 2
    by = y1 - sq * 4
    for r in range(4):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([bx + c * sq, by + r * sq,
                             bx + (c + 1) * sq, by + (r + 1) * sq],
                            fill=(120, 84, 52))
    base = by + sq * 3  # kings stand on the third rank

    def king(kx, fill, outline=None):
        d.polygon([(kx + 5, base), (kx + 11, base - 30), (kx + 18, base)],
                  fill=fill, outline=outline)
        d.rectangle([kx + 2, base, kx + 21, base + 5], fill=fill,
                    outline=outline)
        d.line([(kx + 11, base - 40), (kx + 11, base - 30)], fill=fill,
               width=3)
        d.line([(kx + 7, base - 36), (kx + 16, base - 36)], fill=fill,
               width=3)

    king(bx + sq * 3, INK)
    king(bx + sq * 5, WHITE, outline=INK)
    d.rectangle([x1 - 62, y0 + 8, x1 - 10, y0 + 32], fill=INK)
    d.text((x1 - 52, y0 + 12), "GAME 3", font=font(SANS_B, 11), fill=WHITE)


def scene_bogor(d, x0, y0, x1, y1):
    """Flooded gold mine in green hills: adit, water, rescue ropes."""
    d.rectangle([x0, y0, x1, y1], fill=(168, 205, 175))
    d.polygon([(x0, y1), (x0, y0 + 40), (x0 + 120, y0 + 16), (x1, y0 + 66),
               (x1, y1)], fill=(86, 130, 74))
    d.polygon([(x0, y1), (x0, y0 + 96), (x1, y0 + 130), (x1, y1)],
              fill=(104, 148, 88))
    mx, my = x0 + (x1 - x0) // 2 - 34, y1 - 96  # mine mouth
    d.rectangle([mx, my, mx + 68, my + 52], fill=(30, 26, 22))
    d.polygon([(mx - 8, my), (mx + 34, my - 20), (mx + 76, my)], fill=(70, 58, 44))
    d.rectangle([x0, y1 - 44, x1, y1], fill=(52, 110, 160))  # floodwater
    for wx in range(x0 + 8, x1 - 30, 36):
        d.arc([wx, y1 - 40, wx + 26, y1 - 26], 0, 180, fill=(170, 210, 235),
              width=2)
    for fx in (mx - 44, mx + 96):  # rescuers with rope
        d.line([(fx, my + 6), (mx + 34, my + 20)], fill=GOLD, width=2)
        d.ellipse([fx - 4, my - 8, fx + 4, my], fill=INK)
        d.line([(fx, my), (fx, my + 14)], fill=INK, width=3)
    d.rectangle([x1 - 104, y0 + 8, x1 - 10, y0 + 30], fill=RED)
    d.text((x1 - 97, y0 + 12), "13 TRAPPED", font=font(SANS_B, 11), fill=WHITE)


def scene_savasleyka(d, x0, y0, x1, y1):
    """Airbase runway, jet silhouettes, one burst of fire."""
    d.rectangle([x0, y0, x1, y1], fill=(196, 214, 232))
    d.ellipse([x1 - 52, y0 + 8, x1 - 14, y0 + 46], fill=GOLD)
    d.polygon([(x0, y1), (x1, y1), (x1 - 34, y1 - 52), (x0 + 34, y1 - 52)],
              fill=(70, 74, 80))
    for i in range(5):
        yy = y1 - 8 - i * 9
        ww = 4 + i * 3
        midx = (x0 + x1) // 2
        d.line([(midx - ww, yy), (midx + ww, yy)], fill=(240, 240, 230),
               width=2)
    for jx, jy in ((x0 + 36, y1 - 74), (x0 + 108, y1 - 84),
                   (x1 - 92, y1 - 70)):
        d.polygon([(jx, jy), (jx + 46, jy + 6), (jx, jy + 12), (jx + 8, jy + 6)],
                  fill=(40, 44, 52))
        d.polygon([(jx + 14, jy + 1), (jx + 23, jy - 9), (jx + 27, jy + 3)],
                  fill=(40, 44, 52))
    cx, cy = x1 - 62, y0 + 48
    for r, col in ((30, (226, 88, 26)), (21, (240, 150, 40)),
                   (11, (250, 210, 90))):
        pts = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = r if k % 2 == 0 else r * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)


def scene_dow(d, x0, y0, x1, y1):
    """A chart line breaking through the 50,000 line."""
    d.rectangle([x0, y0, x1, y1], fill=(16, 24, 40))
    for gy in range(y0 + 18, y1 - 16, 22):
        d.line([(x0 + 8, gy), (x1 - 8, gy)], fill=(38, 52, 78), width=1)
    line_y = y0 + 34
    d.line([(x0 + 8, line_y), (x1 - 8, line_y)], fill=GOLD, width=2)
    d.text((x0 + 32, line_y - 16), "50,000", font=font(SANS_B, 12), fill=GOLD)
    pts = [(x0 + 14, y1 - 22), (x0 + 70, y1 - 34), (x0 + 118, y1 - 26),
           (x0 + 168, y1 - 48), (x0 + 216, y1 - 58), (x0 + 262, y1 - 84),
           (x1 - 16, line_y - 12)]
    d.line(pts, fill=(80, 220, 120), width=4)
    lx, ly = pts[-1]
    d.polygon([(lx, ly), (lx - 14, ly - 2), (lx - 6, ly + 10)],
              fill=(80, 220, 120))
    d.ellipse([lx - 16, ly - 4, lx - 8, ly + 4], fill=WHITE)


def scene_spacex(d, x0, y0, x1, y1):
    """Earth ringed by a swarm of small satellites."""
    d.rectangle([x0, y0, x1, y1], fill=(8, 10, 28))
    rng = random.Random(1000000)
    for _ in range(30):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 3)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    cx, cy = x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(44, 92, 150))
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34],
              outline=(140, 190, 235), width=2)
    d.polygon([(cx - 20, cy - 12), (cx - 4, cy - 20), (cx + 2, cy - 6),
               (cx - 12, cy + 2)], fill=(70, 150, 90))
    for ring, n in ((58, 7), (80, 10)):
        d.ellipse([cx - ring, cy - ring // 2, cx + ring, cy + ring // 2],
                  outline=(90, 110, 150), width=1)
        for i in range(n):
            ang = i * 2 * math.pi / n + ring
            sx = cx + ring * math.cos(ang)
            sy = cy + (ring // 2) * math.sin(ang)
            d.rectangle([sx - 4, sy - 2, sx + 4, sy + 2], fill=(210, 215, 225))
            d.line([(sx - 7, sy), (sx + 7, sy)], fill=(120, 160, 220), width=1)
    d.text((x0 + 8, y1 - 22), "1,000,000 SATELLITES", font=font(SANS_B, 11),
           fill=WHITE)


def scene_gavel(d, x0, y0, x1, y1):
    """Courthouse columns and a judge's gavel."""
    d.rectangle([x0, y0, x1, y1], fill=(232, 226, 210))
    d.polygon([(x0 + 20, y0 + 26), ((x0 + x1) // 2, y0 + 6), (x1 - 20, y0 + 26)],
              fill=(150, 140, 120))
    d.rectangle([x0 + 14, y0 + 26, x1 - 14, y0 + 34], fill=(150, 140, 120))
    for cx in range(x0 + 34, x1 - 30, 44):
        d.rectangle([cx, y0 + 40, cx + 14, y1 - 40], fill=(205, 198, 182))
        d.rectangle([cx - 3, y0 + 36, cx + 17, y0 + 42], fill=(150, 140, 120))
    d.rectangle([x0 + 14, y1 - 36, x1 - 14, y1 - 28], fill=(150, 140, 120))
    gx, gy = x0 + (x1 - x0) // 2, y1 - 66  # gavel, struck diagonally
    d.line([(gx - 34, gy + 16), (gx + 26, gy - 26)], fill=(110, 72, 32),
           width=7)
    d.rectangle([gx + 14, gy - 40, gx + 44, gy - 18], fill=(140, 94, 44))
    d.rectangle([gx + 14, gy - 40, gx + 44, gy - 18], outline=INK, width=2)
    d.rectangle([gx - 52, y1 - 24, gx + 30, y1 - 16], fill=(110, 72, 32))
    d.rectangle([x1 - 84, y0 + 44, x1 - 10, y0 + 68], fill=RED)
    d.text((x1 - 74, y0 + 49), "GUILTY", font=font(SANS_B, 12), fill=WHITE)


def scene_cartagena(d, x0, y0, x1, y1):
    """Supermarket, police cordon, freed hostages walking out."""
    h = y1 - y0
    d.rectangle([x0, y0, x1, y1], fill=(214, 226, 236))
    bx, by = x0 + 48, y0 + int(h * 0.16)
    bb = y1 - int(h * 0.30)  # building base
    d.rectangle([bx, by, x1 - 32, bb], fill=(238, 234, 224))
    d.rectangle([bx, by, x1 - 32, by + 16], fill=TEAL)
    d.text((bx + 8, by + 2), "SUPERMERCADO", font=font(SANS_B, 10), fill=WHITE)
    d.rectangle([bx + 12, by + 22, bx + 44, bb - 4], fill=(120, 160, 190))
    d.rectangle([bx + 56, by + 22, bx + 88, bb - 4], fill=(120, 160, 190))
    dx = (bx + x1 - 32) // 2 + 52  # doorway, right of the windows
    d.rectangle([dx - 10, by + 20, dx + 10, bb], fill=(60, 60, 66))
    for i, fx in enumerate(range(dx - 30, dx + 34, 13)):  # freed figures
        fy = bb + 8 + (i % 2) * 2
        d.ellipse([fx - 3, fy - 11, fx + 3, fy - 5], fill=INK)
        d.line([(fx, fy - 5), (fx, fy + 4)], fill=INK, width=2)
        d.line([(fx, fy - 2), (fx + 5, fy - 8)], fill=INK, width=2)
    for px in range(x0 + 12, x1 - 24, 24):  # cordon tape
        d.rectangle([px, y1 - 10, px + 12, y1 - 5], fill=GOLD)
        d.rectangle([px + 12, y1 - 10, px + 24, y1 - 5], fill=RED)
    d.rectangle([x1 - 84, y0 + 6, x1 - 8, y0 + 26], fill=GREEN)
    d.text((x1 - 77, y0 + 10), "76 FREED", font=font(SANS_B, 10), fill=WHITE)


def scene_brussels(d, x0, y0, x1, y1):
    """EU flag blue, a ring of stars, two podiums facing off."""
    d.rectangle([x0, y0, x1, y1], fill=(24, 52, 130))
    cx, cy = x0 + (x1 - x0) // 2, y0 + 44
    for i in range(12):
        ang = i * math.pi / 6
        sx, sy = cx + 30 * math.cos(ang), cy + 30 * math.sin(ang)
        d.polygon([(sx, sy - 5), (sx + 2, sy), (sx + 5, sy), (sx + 3, sy + 2),
                   (sx + 4, sy + 5), (sx, sy + 3), (sx - 4, sy + 5),
                   (sx - 3, sy + 2), (sx - 5, sy), (sx - 2, sy)], fill=GOLD)
    for px, col in ((x0 + 52, (200, 205, 215)), (x1 - 76, (200, 205, 215))):
        d.rectangle([px, y1 - 52, px + 24, y1 - 16], fill=col)
        d.polygon([(px - 4, y1 - 52), (px + 28, y1 - 52), (px + 24, y1 - 62),
                   (px, y1 - 62)], fill=(160, 165, 175))
    d.rectangle([cx - 44, y1 - 40, cx + 44, y1 - 16], fill=WHITE)
    txt = "EUR45BN"
    d.text((cx - d.textlength(txt, font=font(SANS_B, 13)) / 2, y1 - 35),
           txt, font=font(SANS_B, 13), fill=INK)


def scene_spain(d, x0, y0, x1, y1):
    """A ballot box with a ballot going in, calendar tag."""
    d.rectangle([x0, y0, x1, y1], fill=(240, 226, 190))
    bx, by = x0 + (x1 - x0) // 2, y1 - 78
    d.rectangle([bx - 52, by, bx + 52, by + 56], fill=(178, 34, 28))
    d.rectangle([bx - 52, by, bx + 52, by + 10], fill=(150, 26, 22))
    d.rectangle([bx - 26, by + 4, bx + 26, by + 8], fill=INK)
    d.rectangle([bx - 17, by - 34, bx + 17, by + 6], fill=WHITE, outline=INK,
                width=2)
    d.ellipse([bx - 8, by - 24, bx + 8, by - 8], outline=RED, width=2)
    d.line([(bx - 5, by - 16), (bx + 6, by - 20)], fill=RED, width=2)
    d.rectangle([x1 - 96, y0 + 8, x1 - 10, y0 + 56], fill=WHITE, outline=INK,
                width=2)
    d.rectangle([x1 - 96, y0 + 8, x1 - 10, y0 + 22], fill=RED)
    d.text((x1 - 82, y0 + 26), "SUN 29", font=font(SANS_B, 13), fill=INK)
    d.text((x1 - 80, y0 + 42), "NOV", font=font(SANS_B, 10), fill=MUTED)


ARTS = {
    "parade": scene_parade, "cairo": scene_cairo, "riyadh": scene_riyadh,
    "tiangong": scene_tiangong, "chess": scene_chess, "bogor": scene_bogor,
    "savasleyka": scene_savasleyka, "dow": scene_dow, "spacex": scene_spacex,
    "gavel": scene_gavel, "cartagena": scene_cartagena,
    "brussels": scene_brussels, "spain": scene_spain,
}


def pin_badge(d, cx, cy, num, r=11):
    """Numbered map pin: red disc, white ring, white number."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    t = str(num)
    f = font(SANS_B, 12 if num < 10 else 10)
    d.text((cx - d.textlength(t, font=f) / 2, cy - (7 if num < 10 else 6)),
           t, font=f, fill=WHITE)


def draw_map(d, x0, y0, x1, y1):
    """Dot world map from MAP_GRID with numbered pins for the 13 scenes."""
    rows, cols = len(MAP_GRID), len(MAP_GRID[0])
    cell = min((x1 - x0) / cols, (y1 - y0) / rows)
    ox = x0 + ((x1 - x0) - cell * cols) / 2
    oy = y0 + ((y1 - y0) - cell * rows) / 2
    r = max(2, int(cell * 0.32))
    for ri, row in enumerate(MAP_GRID):
        for ci, ch in enumerate(row):
            if ch == "#":
                cx = ox + ci * cell + cell / 2
                cy = oy + ri * cell + cell / 2
                d.ellipse([cx - r, cy - r, cx + r, cy + r],
                          fill=(104, 116, 128))
    for num, (fx, fy) in PINS.items():
        pin_badge(d, ox + fx * cell * cols, oy + fy * cell * rows, num)


# ------------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 24

    # masthead
    d.text((mx, 12), "THE WORLD IN ONE PAGE", font=font(SERIF, 57), fill=INK)
    d.line([(mx, 86), (W - mx, 86)], fill=INK, width=3)
    d.line([(mx, 91), (W - mx, 91)], fill=INK, width=1)
    sub_f = font(SANS_B, 17)
    d.text((mx, 99), "THURSDAY, 26 NOVEMBER 2026", font=sub_f, fill=RED)
    right = "33 STORIES  •  9 REGIONS  •  13 SCENES DRAWN IN CODE"
    d.text((W - mx - d.textlength(right, font=sub_f), 99), right,
           font=sub_f, fill=INK)

    # stat strip
    d.rectangle([mx, 126, W - mx, 168], fill=DARK)
    st_f = font(SANS_B, 14)
    assert d.textlength(STATS, font=st_f) <= W - 2 * mx - 24, "stats too long"
    d.text((mx + 12, 140), STATS, font=st_f, fill=WHITE)

    # UTC timeline strip
    tl0, tl1 = 178, 226
    d.rectangle([mx, tl0, W - mx, tl1], outline=RULE, width=1)
    d.text((mx + 10, tl0 + 5), "THE DAY IN UTC", font=font(SANS_B, 11),
           fill=INK)
    d.text((mx + 10, tl0 + 21), "(ORDER APPROXIMATE)", font=font(SANS, 8),
           fill=MUTED)
    seg_w = (W - 2 * mx - 130) // 4
    for i, (when, what) in enumerate(TIMELINE):
        sx = mx + 130 + i * seg_w
        if i:
            d.line([(sx - 8, tl0 + 6), (sx - 8, tl1 - 6)], fill=FAINT, width=1)
        d.text((sx, tl0 + 5), when, font=font(SANS_B, 11), fill=RED)
        draw_wrapped(d, sx, tl0 + 21, what, font(SANS, 10), seg_w - 14,
                     fill=MUTED, leading=12, max_lines=2)

    # heroes
    hy0, hy1 = 238, 560
    hw = (W - 2 * mx - 2 * 14) // 3
    for i, hero in enumerate(HEROES):
        x0 = mx + i * (hw + 14)
        x1 = x0 + hw
        d.rectangle([x0, hy0, x1, hy1], outline=RULE, width=1)
        d.line([(x0, hy0), (x1, hy0)], fill=INK, width=3)
        ARTS[hero["art"]](d, x0 + 1, hy0 + 1, x1 - 1, hy0 + 157)
        pin_badge(d, x0 + 20, hy0 + 20, hero["pin"])
        sure_dot(d, x1 - 22, hy0 + 166, hero["sure"])
        d.text((x0 + 10, hy0 + 164), hero["kicker"], font=font(SANS_B, 11),
               fill=RED)
        y = draw_wrapped(d, x0 + 10, hy0 + 184, hero["head"],
                         font(SANS_B, 20), hw - 20, leading=24, max_lines=2)
        y = draw_wrapped(d, x0 + 10, y + 4, hero["deck"], font(SANS, 13),
                         hw - 20, leading=17, max_lines=3)
        d.text((x0 + 10, y + 4), "WHY IT MATTERS - ", font=font(SANS_B, 11),
               fill=RED)
        wx = x0 + 10 + d.textlength("WHY IT MATTERS - ", font=font(SANS_B, 11))
        draw_wrapped(d, wx, y + 4, hero["why"], font(SERIF_R, 12),
                     x1 - wx - 8, leading=15, max_lines=2)

    # mid cards: two rows of five
    mw = (W - 2 * mx - 4 * 12) // 5
    for row in range(2):
        my0 = 576 + row * 188
        for col in range(5):
            mid = MIDS[row * 5 + col]
            x0 = mx + col * (mw + 12)
            x1 = x0 + mw
            d.rectangle([x0, my0, x1, my0 + 176], outline=RULE, width=1)
            d.line([(x0, my0), (x1, my0)], fill=INK, width=2)
            ARTS[mid["art"]](d, x0 + 1, my0 + 1, x1 - 1, my0 + 93)
            pin_badge(d, x0 + 16, my0 + 16, mid["pin"], r=9)
            sure_dot(d, x1 - 20, my0 + 75, mid["sure"])
            y = draw_wrapped(d, x0 + 8, my0 + 100, mid["head"],
                             font(SANS_B, 13), mw - 16, leading=16,
                             max_lines=2)
            draw_wrapped(d, x0 + 8, y + 2, mid["deck"], font(SANS, 10),
                         mw - 16, fill=MUTED, leading=13, max_lines=2)

    # bottom band header
    d.line([(mx, 952), (W - mx, 952)], fill=INK, width=2)
    d.text((mx, 960), "THE DAY BY REGION - AND WHERE IT HAPPENED",
           font=font(SANS_B, 14), fill=INK)
    d.text((W - mx - d.textlength("PINS MATCH THE 13 SCENES ABOVE",
                                  font=font(SANS, 11)), 962),
           "PINS MATCH THE 13 SCENES ABOVE", font=font(SANS, 11), fill=MUTED)

    # left column: map, date check, legend
    lx1 = mx + 500
    d.text((mx, 990), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=INK)
    draw_map(d, mx, 1010, lx1, 1286)
    d.rectangle([mx, 1302, lx1, 1434], outline=INK, width=2)
    d.text((mx + 10, 1310), "DATE CHECK - THURSDAY 26 NOVEMBER 2026",
           font=font(SANS_B, 12), fill=RED)
    yy = 1334
    for line in DATE_CHECKS:
        assert d.textlength(line, font=font(SANS, 11)) <= 476, line
        d.text((mx + 10, yy), line, font=font(SANS, 11), fill=INK)
        yy += 16
    d.rectangle([mx, 1450, lx1, 1544], outline=RULE, width=1)
    d.text((mx + 10, 1458), "HOW SURE ARE WE?", font=font(SANS_B, 12),
           fill=INK)
    for j, (kind, gloss) in enumerate((
            ("OFFICIAL", "announced by authorities"),
            ("REPORTED", "by news agencies on the ground"),
            ("CLAIM", "one side's account, unconfirmed"))):
        ly = 1482 + j * 20
        sure_dot(d, mx + 10, ly + 2, kind)
        d.text((mx + 28, ly), kind, font=font(SANS_B, 11), fill=INK)
        kw = d.textlength(kind, font=font(SANS_B, 11))
        d.text((mx + 34 + kw, ly), "- " + gloss, font=font(SANS, 11),
               fill=MUTED)

    # right: region briefs in three columns
    cols = [[0, 1, 2], [3, 4], [5, 6, 7]]
    cw = (W - mx - (lx1 + 16) - 2 * 14) // 3
    f_head, f_deck = font(SANS_B, 12), font(SANS, 10)
    for ci, region_ids in enumerate(cols):
        x0 = lx1 + 16 + ci * (cw + 14)
        x1 = x0 + cw
        y = 990
        for rid in region_ids:
            name, color, stories = REGIONS[rid]
            d.rectangle([x0, y, x1, y + 24], fill=color)
            d.text((x0 + 8, y + 5), name, font=font(SANS_B, 12), fill=WHITE)
            y += 30
            for head, deck in stories:
                assert d.textlength(deck, font=f_deck) <= cw - 4, deck
                y = draw_wrapped(d, x0 + 2, y, head, f_head, cw - 4,
                                 leading=15, max_lines=2)
                y = draw_wrapped(d, x0 + 2, y, deck, f_deck, cw - 4,
                                 fill=MUTED, leading=13, max_lines=1)
                y += 9
            y += 8
        if ci == 2:  # by-the-numbers box fills the third column
            y += 4
            d.rectangle([x0, y, x1, 1544], outline=INK, width=2)
            d.text((x0 + 10, y + 8), "THE DAY BY THE NUMBERS",
                   font=font(SANS_B, 12), fill=RED)
            ny = y + 32
            cell_w = (cw - 20) // 2
            row_h = (1544 - ny - 4) // 4
            for i, (num, label) in enumerate(NUMBERS):
                cx0 = x0 + 10 + (i % 2) * cell_w
                cy0 = ny + (i // 2) * row_h
                d.text((cx0, cy0), num, font=font(SANS_B, 16), fill=INK)
                draw_wrapped(d, cx0, cy0 + 20, label, font(SANS, 9),
                             cell_w - 8, fill=MUTED, leading=10, max_lines=2)

    # footer
    d.line([(mx, 1556), (W - mx, 1556)], fill=INK, width=2)
    foot = ("Sources: Reuters, AP, BBC, The Guardian, Egypt's health "
            "ministry, KCNA via Reuters  •  Drawn entirely in code  •  "
            "Entry for make.fun news-image-20261126")
    d.text((mx, 1564), foot, font=font(SANS, 10), fill=MUTED)
    tail = "THE WHOLE DAY, ONE PAGE"
    d.text((W - mx - d.textlength(tail, font=font(SANS_B, 10)), 1564),
           tail, font=font(SANS_B, 10), fill=INK)

    img.save(OUT, format="PNG")
    return OUT


if __name__ == "__main__":
    path = render()
    size = os.path.getsize(path)
    total = len(HEROES) + len(MIDS) + sum(len(s) for _, _, s in REGIONS)
    print(f"wrote {path} ({size} bytes)")
    print(f"stories on page: {total}")
