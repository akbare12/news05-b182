#!/usr/bin/env python3
"""NEWS5 family B entry renderer (build-time only, PIL)."""
from PIL import Image, ImageDraw, ImageFont
import math, os, textwrap

W = H = 1024
BG = (244, 236, 217); INK = (24, 28, 34); PAPER = (252, 249, 240)
MAST = (18, 38, 48); RED = (178, 32, 40); AMBER = (224, 148, 32)
TEAL = (18, 110, 108); GREEN = (34, 120, 70); GREY = (92, 96, 104)
FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size): return ImageFont.truetype(FD + name, size)
SERIF_B = "DejaVuSerif-Bold.ttf"; SANS = "DejaVuSans.ttf"; SANS_B = "DejaVuSans-Bold.ttf"

img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(x, y, text, font, width, fill=INK, leading=None, max_lines=9):
    leading = leading or int(font.size * 1.18)
    for line in wrap(text, font, width)[:max_lines]:
        d.text((x, y), line, font=font, fill=fill); y += leading
    return y

def pill(x, y, label):
    f = F(SANS_B, 10); w = int(d.textlength(label, font=f)) + 14
    col = {"CONFIRMED": GREEN, "REPORTED": (176, 112, 16), "CLAIM": (150, 44, 92),
           "SCHEDULED": (44, 84, 160)}.get(label, GREY)
    d.rounded_rectangle([x, y, x + w, y + 17], 8, fill=col)
    d.text((x + 7, y + 3), label, font=f, fill=(255, 255, 255))
    return x + w

def badge(x, y, n, col=RED):
    d.ellipse([x, y, x + 30, y + 30], fill=col, outline=(255, 255, 255), width=2)
    f = F(SANS_B, 15); s = str(n)
    d.text((x + 15 - d.textlength(s, font=f) / 2, y + 6), s, font=f, fill=(255, 255, 255))

def scene(box, kind, seed):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    skies = [(38, 62, 96), (112, 160, 190), (226, 170, 96), (70, 96, 120),
             (150, 90, 70), (90, 140, 150), (52, 70, 110)]
    sky = skies[seed % len(skies)]
    d.rectangle(box, fill=sky)
    d.rectangle([x0, y1 - h * 0.28, x1, y1], fill=(58, 66, 58))
    # sun / moon
    sx = x0 + w * (0.18 + 0.13 * (seed % 5)); sy = y0 + h * 0.24
    d.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(246, 205, 92))
    # skyline blocks
    for i in range(7):
        bw = w / 8; bh = h * (0.22 + 0.09 * ((i * 37 + seed * 11) % 4))
        bx = x0 + 6 + i * bw
        d.rectangle([bx, y1 - h * 0.28 - bh, bx + bw - 7, y1 - h * 0.28],
                    fill=(30 + (i * 13 + seed) % 40, 36, 48))
        for wy in range(2):
            d.rectangle([bx + 4, y1 - h * 0.28 - bh + 5 + wy * 11, bx + 9,
                         y1 - h * 0.28 - bh + 10 + wy * 11], fill=(250, 220, 130))
    cx, cy = x0 + w * 0.68, y0 + h * 0.42
    if kind in ("blast", "fire", "missile"):
        for r, col in [(30, (240, 120, 40)), (21, (248, 176, 60)), (12, (252, 230, 150))]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        for a in range(0, 360, 45):
            ex = cx + 42 * math.cos(math.radians(a)); ey = cy + 42 * math.sin(math.radians(a))
            d.line([cx, cy, ex, ey], fill=(250, 190, 80), width=3)
    elif kind in ("vote", "forum", "protest"):
        for i in range(6):
            px = x0 + w * 0.52 + i * w * 0.075; py = y1 - h * 0.30
            d.ellipse([px - 6, py - 26, px + 6, py - 14], fill=(238, 196, 160))
            d.rectangle([px - 6, py - 14, px + 6, py], fill=[RED, TEAL, AMBER][i % 3])
        d.rectangle([cx - 26, y0 + 8, cx + 26, y0 + 26], fill=(250, 248, 238))
        d.text((cx - 20, y0 + 11), "VOTE" if kind == "vote" else "TALK",
               font=F(SANS_B, 11), fill=INK)
    elif kind in ("jet", "ship", "tanker"):
        if kind == "jet":
            d.polygon([(cx - 44, cy + 10), (cx + 30, cy - 16), (cx + 48, cy - 4),
                       (cx + 8, cy + 8), (cx - 8, cy + 24), (cx - 18, cy + 8)], fill=(225, 232, 238))
            d.line([cx - 44, cy + 10, x0 + 14, cy + 34], fill=(240, 240, 240), width=3)
        else:
            d.polygon([(cx - 52, cy + 22), (cx + 52, cy + 22), (cx + 36, cy + 38),
                       (cx - 36, cy + 38)], fill=(40, 48, 60))
            d.rectangle([cx - 30, cy - 2, cx + 30, cy + 22], fill=(190, 70, 50))
            d.rectangle([x0, min(cy + 38, y1 - 2), x1, y1], fill=(44, 96, 130))
    elif kind in ("coin", "power", "mine", "tunnel"):
        if kind == "coin":
            d.ellipse([cx - 27, cy - 27, cx + 27, cy + 27], fill=(242, 178, 44),
                      outline=(160, 104, 16), width=3)
            d.text((cx - 8, cy - 16), "B", font=F(SANS_B, 30), fill=(120, 72, 8))
            d.line([cx + 34, cy - 30, cx + 52, cy + 8, cx + 66, cy - 4], fill=RED, width=4)
        elif kind == "power":
            d.polygon([(cx, cy - 36), (cx - 16, cy + 2), (cx - 2, cy + 2),
                       (cx - 12, cy + 38), (cx + 20, cy - 8), (cx + 4, cy - 8)],
                      fill=(250, 214, 64))
        else:
            d.pieslice([cx - 52, cy - 30, cx + 52, cy + 74], 180, 360, fill=(96, 82, 70))
            d.pieslice([cx - 30, cy - 12, cx + 30, cy + 56], 180, 360, fill=(26, 24, 24))
    elif kind in ("court", "exec"):
        for i in range(4):
            px = x0 + w * 0.55 + i * w * 0.11
            d.rectangle([px, y0 + 12, px + 12, y1 - h * 0.28], fill=(232, 226, 210))
        d.polygon([(cx - 58, y0 + 14), (cx + 58, y0 + 14), (cx, y0 - 2)], fill=(232, 226, 210))
    d.rectangle(box, outline=(20, 24, 30), width=2)

# ---------- masthead ----------
d.rectangle([0, 0, W, 90], fill=MAST)
d.rectangle([0, 86, W, 90], fill=AMBER)
d.text((16, 10), "WORLD", font=F(SERIF_B, 30), fill=(250, 246, 232))
d.text((16, 46), "WIRE DAILY", font=F(SANS_B, 15), fill=AMBER)
d.text((196, 14), "Saturday 5 December 2026", font=F(SERIF_B, 42), fill=(255, 252, 244))
d.text((198, 62), "One day, thirty stories  -  verified pool, status on every item",
       font=F(SANS, 14), fill=(196, 214, 220))
d.rounded_rectangle([924, 16, 1008, 72], 8, fill=RED)
d.text((938, 24), "5 DEC", font=F(SANS_B, 20), fill=(255, 255, 255))
d.text((944, 50), "EDITION", font=F(SANS_B, 10), fill=(255, 220, 220))

# ---------- ticker ----------
d.rectangle([0, 90, W, 114], fill=RED)
d.text((14, 95), "LATEST  Kyiv barrage 123 drones  -  Gambia votes with marbles  -  "
       "Fort Hood set 1pm CST  -  Bitcoin below $50k  -  Fujian fire kills 26",
       font=F(SANS_B, 13), fill=(255, 255, 255))

# ---------- KPI strip (shuffled order) ----------
kpis = [("26", "Fujian tunnel fire"), ("1961", "last US execution"), ("1.15M", "Gambia voters"),
        ("123", "drones over Kyiv/Kaniv"), ("3rd", "Riyadh missile night"),
        ("4", "killed Kyiv/Kaniv"), ("5 + ~30", "Reko Diq dead/hostages")]
kx = 12
for i, (num, lab) in enumerate(kpis):
    kw = 138 if i < 6 else 152
    d.rounded_rectangle([kx, 120, kx + kw, 160], 6, fill=PAPER, outline=(196, 184, 158))
    d.text((kx + 8, 124), num, font=F(SANS_B, 21), fill=RED if i % 2 else TEAL)
    text_block(kx + 8, 148, lab.replace("\n", " "), F(SANS, 10), kw - 14, GREY, 11, 1)
    kx += kw + 6

# ---------- heroes ----------
heroes = [
    (1, "EUROPE - WAR", "Russian barrage hits Kyiv and Kaniv overnight",
     "123 drones and 25 cruise missiles; 4 killed. Kaniv dam hit is a CLAIM, traffic closed.",
     "WHY IT MATTERS: scale of the strike tests air defence and the power grid again.",
     "CONFIRMED", "blast"),
    (2, "AFRICA - ELECTION", "Gambia votes as Barrow seeks a third term",
     "1.15M voters, seven candidates, ballots cast with marbles in a rare system.",
     "WHY IT MATTERS: a third-term bid is the central question of this poll.",
     "CONFIRMED", "vote"),
    (3, "AMERICAS - JUSTICE", "Fort Hood: Hasan firing squad set for 1pm CST",
     "Scheduled, not yet carried out. First US military execution since 1961; 2009 attack killed 13.",
     "WHY IT MATTERS: a military execution not seen in more than six decades.",
     "SCHEDULED", "court"),
]
hx = 12
for n, kick, head, body, why, status, kind in heroes:
    hw = 328
    d.rounded_rectangle([hx, 166, hx + hw, 432], 8, fill=PAPER, outline=(178, 166, 140), width=2)
    scene((hx + 8, 174, hx + hw - 8, 286), kind, n * 3)
    badge(hx + 14, 180, n)
    d.text((hx + 10, 292), kick, font=F(SANS_B, 11), fill=TEAL)
    y = text_block(hx + 10, 308, head, F(SERIF_B, 20), hw - 20, INK, 23, 2)
    y = text_block(hx + 10, max(y + 2, 356), body, F(SANS, 12.5 if False else 12), hw - 20, (52, 56, 62), 15, 2)
    d.rectangle([hx + 8, 392, hx + hw - 8, 424], fill=(238, 230, 208))
    text_block(hx + 13, 396, why, F(SANS_B, 10), hw - 26, (110, 70, 10), 12, 2)
    pill(hx + hw - 104, 292, status)
    d.text((hx + 10, 418), "", font=F(SANS, 9), fill=GREY)
    hx += hw + 8

# ---------- ten pictured cards ----------
cards = [
    (4, "MIDDLE EAST - DEFENCE", "Houthi missile downed over Riyadh, 3rd night", "REPORTED", "missile"),
    (5, "MIDDLE EAST - AVIATION", "US F-16 down near Hormuz; pilot rescued by drone boat", "CLAIM", "jet"),
    (6, "ASIA - DISASTER", "Fujian tunnel truck fire kills 26", "CONFIRMED", "fire"),
    (7, "ASIA - SECURITY", "Reko Diq mine attack: 5 killed, hostages held", "REPORTED", "mine"),
    (8, "GLOBAL - MARKETS", "Bitcoin below $50k, about $41-45k intraday", "REPORTED", "coin"),
    (9, "EUROPE - ENERGY", "Ukraine all-day power cuts after grid strikes", "CONFIRMED", "power"),
    (10, "MIDDLE EAST - DIPLOMACY", "Doha Forum opens; Araghchi attends", "REPORTED", "forum"),
    (11, "MIDDLE EAST - SHIPPING", "Tankers hit, fire off Fujairah near Hormuz", "REPORTED", "tanker"),
    (12, "EUROPE - INCIDENT", "Sarov explosion: 5 dead, radiation normal", "REPORTED", "blast"),
    (13, "MIDDLE EAST - RED SEA", "Farasan pier hit, limited damage", "REPORTED", "ship"),
]
for idx, (n, kick, head, status, kind) in enumerate(cards):
    row, col = divmod(idx, 5)
    cx0 = 12 + col * 200; cy0 = 440 + row * 154; cw, ch = 192, 146
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], 7, fill=PAPER, outline=(196, 184, 158))
    scene((cx0 + 6, cy0 + 6, cx0 + cw - 6, cy0 + 58), kind, n)
    badge(cx0 + 10, cy0 + 10, n, TEAL if n % 2 else RED)
    d.text((cx0 + 8, cy0 + 62), kick, font=F(SANS_B, 8), fill=TEAL)
    text_block(cx0 + 8, cy0 + 76, head, F(SANS_B, 13), cw - 16, INK, 15, 3)
    d.text((cx0 + 8, cy0 + ch - 20), "Wire pool", font=F(SANS, 9), fill=GREY)
    pill(cx0 + cw - 92, cy0 + ch - 23, status)

# ---------- world map with numbered pins ----------
mx, my, mw, mh = 12, 748, 372, 192
d.rounded_rectangle([mx, my, mx + mw, my + mh], 8, fill=(168, 200, 214), outline=(120, 150, 160), width=2)
d.text((mx + 10, my + 6), "WHERE IT HAPPENED - pins match story numbers", font=F(SANS_B, 10), fill=(24, 52, 66))
continents = [
    [(0.02,0.32),(0.08,0.18),(0.20,0.12),(0.28,0.20),(0.26,0.32),(0.20,0.42),(0.14,0.38),(0.08,0.44)],
    [(0.18,0.52),(0.27,0.50),(0.30,0.64),(0.25,0.84),(0.20,0.70)],
    [(0.43,0.40),(0.55,0.36),(0.60,0.48),(0.55,0.72),(0.49,0.78),(0.44,0.58)],
    [(0.42,0.30),(0.50,0.16),(0.72,0.10),(0.92,0.16),(0.94,0.30),(0.84,0.40),(0.78,0.56),(0.70,0.44),(0.62,0.46),(0.56,0.36),(0.47,0.36)],
    [(0.80,0.66),(0.92,0.62),(0.95,0.74),(0.86,0.82),(0.80,0.76)],
]
for poly in continents:
    d.polygon([(mx + px * mw, my + 24 + py * (mh - 30)) for px, py in poly],
              fill=(214, 202, 158), outline=(150, 140, 104))
pins = {1:(30,50),2:(-15,13),3:(-97,31),4:(46,24),5:(56,26),6:(118,26),7:(62,29),
        8:(-38,-14),9:(34,47),10:(51,25),11:(58,23),12:(43,54),13:(41,16)}
for n, (lon, lat) in pins.items():
    px = mx + (lon + 180) / 360 * mw; py = my + 24 + (78 - lat) / 140 * (mh - 30)
    d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255,255,255), width=1)
    f = F(SANS_B, 9); s = str(n)
    d.text((px - d.textlength(s, font=f)/2, py - 6), s, font=f, fill=(255,255,255))

# ---------- ALSO panel (dark) ----------
also = [
    (14, "Waltz named White House press secretary", "REPORTED"),
    (15, "Hezbollah: Qassem protest campaign", "REPORTED"),
    (16, "Artex hackers claim; China denies", "CLAIM"),
    (17, "Kaniv dam hit, traffic closed", "CLAIM"),
    (18, "Reko Diq: 950+ people secured", "REPORTED"),
    (19, "About 24-30 hostages, incl. foreigners", "REPORTED"),
    (20, "Hormuz cause: friendly-fire claim vs SAM belief", "CLAIM"),
    (21, "Quantum / AI encryption fears weigh on Bitcoin", "REPORTED"),
    (22, "Iran-US stalemate at Doha Forum", "REPORTED"),
    (23, "Gambia ballots cast with marbles", "CONFIRMED"),
    (24, "Seven candidates in Gambia election", "CONFIRMED"),
    (25, "1.15M voters in Gambia poll", "CONFIRMED"),
    (26, "123 drones in overnight barrage", "CONFIRMED"),
    (27, "25 cruise missiles in barrage", "CONFIRMED"),
    (28, "First US military execution since 1961 - scheduled", "SCHEDULED"),
    (29, "2009 Fort Hood attack killed 13", "CONFIRMED"),
    (30, "Radiation normal after Sarov explosion", "REPORTED"),
]
ax, ay, aw = 392, 748, 620
d.rounded_rectangle([ax, ay, ax + aw, ay + 192], 8, fill=(30, 40, 52))
d.text((ax + 12, ay + 7), "ALSO TODAY - more from the 5 December pool", font=F(SANS_B, 13), fill=AMBER)
for i, (n, txt, status) in enumerate(also):
    col, row = divmod(i, 9)
    x = ax + 12 + col * 308; y = ay + 30 + row * 17.5
    d.ellipse([x, y, x + 16, y + 16], fill=AMBER)
    f = F(SANS_B, 8); s = str(n)
    d.text((x + 8 - d.textlength(s, font=f)/2, y + 3), s, font=f, fill=INK)
    text_block(x + 20, y + 1, txt, F(SANS, 10.5 if False else 10), 218, (240, 238, 230), 12, 1)
    sf = F(SANS_B, 7)
    d.text((x + 296 - d.textlength(status, font=sf), y + 4), status, font=sf,
           fill=(140, 220, 160) if status == "CONFIRMED" else (250, 200, 120) if status == "REPORTED" else (250, 150, 190))

# ---------- DATE CHECK + footer ----------
d.rounded_rectangle([12, 948, 1012, 986], 6, fill=(255, 244, 214), outline=AMBER, width=2)
d.text((20, 952), "DATE CHECK: Bolton 6 months, US jobs -6,000 (Nov) and Tunisia 23 dead are 4 Dec finals - left out of today's leads.",
       font=F(SANS_B, 11), fill=(110, 70, 10))
d.text((20, 968), "Hormuz F-16 cause and Kaniv dam damage remain CLAIM; Fort Hood 1pm CST is scheduled, not reported as carried out.",
       font=F(SANS, 11), fill=(110, 70, 10))
d.rectangle([0, 990, W, H], fill=MAST)
d.text((16, 998), "LEGEND:  CONFIRMED = established   REPORTED = wire reports   CLAIM = disputed / unverified   SCHEDULED = set, not yet done",
       font=F(SANS_B, 11), fill=(240, 238, 230))
d.text((16, 1012), "Sources: wire pool, two-source consensus  -  30 stories, 13 pictured  -  Saturday 5 December 2026",
       font=F(SANS, 10), fill=(170, 190, 200))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out)
print("wrote", out, img.size)
