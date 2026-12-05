#!/usr/bin/env python3
"""Scarlet Ledger Six - Friday 4 December 2026 front page (build-time renderer)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (250, 243, 226)
PAPER = (255, 251, 240)
SCARLET = (178, 24, 38)
SCARLET_D = (128, 14, 26)
CHARCOAL = (34, 32, 36)
INK = (24, 22, 26)
GOLD = (196, 144, 32)
GOLD_L = (232, 190, 92)
GREY = (92, 86, 84)
RULE = (206, 188, 158)

FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"


def font(size, bold=False, cond=False):
    if cond:
        name = "DejaVuSansCondensed-Bold.ttf" if bold else "DejaVuSansCondensed.ttf"
        path = FD + name
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    if bold:
        return ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", size)
    return ImageFont.truetype(FL + "LiberationSans-Regular.ttf", size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put(draw, xy, text, fnt, fill=INK, anchor="la"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


# num, kicker, status, headline, body, scene kind
CARDS = [
    (1, "INDONESIA", "OFFICIAL", "62 dead in Papua, +2 in Kendari",
     "Police Fri: series toll 64, 69 hurt, 11,111 displaced; Wamena 39. Riots 1-2 Dec. Reuters/AP", "mountain"),
    (2, "RUSSIA", "OFFICIAL", "5 dead at Sarov arms centre",
     "Thu-night blast disclosed Fri: gunpowder, non-nuclear site, radiation normal. Reuters/AP", "atom"),
    (3, "UKRAINE·WAR", "REPORTED", "Explosives plant struck",
     "Kyiv: Sverdlov plant, Dzerzhinsk, hit overnight into Fri; 53rd Arsenal targeted. Reuters/GS", "factory"),
    (4, "GAZA·AID", "REPORTED", "'Disaster zones' in winter camps",
     "Fri: move to higher ground. 22,500 tents flooded/damaged Thu; boy, 5, drowned Wed. Anadolu/ANTARA", "tent"),
    (5, "IRAN·HORMUZ", "CLAIM", "IRGC: 3 tankers hit mines",
     "Claim Fri: 3 ablaze overnight, 2 north of Khasab, 1 near Musandam. Unverified. AP/Arab News", "tanker"),
    (6, "RUSSIA·UK/FR", "CONFIRMED", "Call-transcript row deepens",
     "Casey Fri: Burnham-Macron transcript fake; Paris summoned Russian envoy. Reuters/AP", "flags"),
    (7, "USA·JOBS", "OFFICIAL", "Payroll falls 6,000 in November",
     "Fri vs +90,000 forecast; jobless 4.1% to 4.0%, workforce shrank. Oct +144,000. Reuters/BLS", "chart"),
    (8, "INDIA·RATES", "OFFICIAL", "RBI hikes repo rate to 6.00%",
     "Fri +50bp from 5.50%, MPC 5-1; October inflation 6.09%, above 6% cap. RBI/Reuters", "bank"),
    (9, "CRYPTO", "TODAY", "Bitcoin tests $50,000",
     "Fri near $51,100, lowest since Aug 2024; spot ETFs lost $715.6m Thu. CoinDesk/Reuters", "coin"),
    (10, "TECH·OPENAI", "REPORTED", "OpenAI revenue flat near $50bn",
     "WSJ Fri: annualised to Nov flat ~2 months, ~20% below Q4 target; Nvidia ~-4%. WSJ/Investopedia", "chip"),
    (11, "S KOREA", "CONFIRMED", "Yoon term cut 30 to 23 years",
     "Seoul court Fri, N. Korea drone/martial-law case; Kim 23 yrs, Yeo 10. Reuters/Yonhap", "court"),
    (12, "N KOREA·SUB", "REPORTED", "Nuclear sub hull nearing finish",
     "S. Korea intel Fri: 8,700-ton exterior in final stage; reactor unclear. Reuters/Yonhap", "sub"),
    (13, "SAUDI·HOUTHI", "REPORTED", "Houthi cruise missile intercepted",
     "Fri: missile toward Riyadh region stopped, 2nd night; debris hurt 4 Thu. Al Jazeera/SPA", "shield"),
]

ALSO = [
    (14, "OECD lifts world growth to 3.2% in 2026, 3.3% in 2027-28 - OECD/Reuters"),
    (15, "EU duties: China tyres 23.89-24.01%, thermal paper 28.8-70.5%, 5 yrs - Reuters/MLex"),
    (16, "Mercosur leaders meet in Montevideo amid Milei-Lula tension - Reuters/CNA"),
    (17, "Abby Choi ex-husband + 2 ex-in-laws jailed for life, Hong Kong - AP/BBC"),
    (18, "Ethiopia amended constitution takes effect 8 Dec, passed Thu - Fana/EBC"),
    (19, "Paris: about 40 nations target Russia 'shadow fleet' fuel ships - Reuters/Le Monde"),
    (20, "Estonia warns it would close Baltic to Russia if EU/NATO attacked - DW/RND"),
    (21, "Kyiv mourning day; power sometimes 700MW of 1,600MW needed - Reuters/SRN"),
    (22, "Bodies of 4 Syrian officers reach Damascus; died Thu in Saudi - SANA/MEE"),
    (23, "Trump: Putin not expected at Florida G20, 14-15 Dec - AP/NY Post"),
    (24, "Bolton sentencing Fri 09:30 EST; prosecutors seek 5 yrs, $2.25m - Reuters/AP"),
    (25, "Japan weighs 70tn yen ($439bn) 5-yr defence budget vs 43tn plan - Reuters"),
    (26, "France to back EU approval of Tesla assisted driving; vote 15 Dec - Reuters"),
    (27, "Six EU public banks plan at least 500m euro defence funds - Reuters/Euronext"),
    (28, "Tesla sends assisted-driving upgrade to some China models - Reuters/CarNewsChina"),
    (29, "Kioxia files for US listing; buyback up to 25%, 2.2tn yen - Reuters/Morningstar"),
    (30, "AirAsia carbon surcharge RM2-RM15, intl flights from 15 Jan - Reuters/AFP"),
    (31, "Sensex +429.57 (+0.52%) to 83,796.94; Nifty +50.40 - Hindu BL/TradeBrains"),
    (32, "STOXX 600 -0.25% to 654.91 at 08:00 GMT after 6 gains - Reuters/Sharecast"),
    (33, "Brent about $93; gold about $3,735/oz in Friday snapshot - Moneycontrol/HBL"),
    (34, "Verstappen fastest Abu Dhabi FP1, 1:26.381; Leclerc +0.254 - BBC/F1i"),
    (35, "Real Madrid extend captain Fede Valverde to 30 Jun 2031 - Real Madrid/Reuters"),
    (36, "Andhra chase 204/5, beat Punjab 203/8, first SMAT final - IANS/UniqueScores"),
    (37, "KL Rahul replaces Iyer as India ODI vice-captain vs Sri Lanka - Reuters/ESPNcricinfo"),
    (38, "Amarinder Singh quits BJP, returns to Congress after 5 yrs - Hindu BL/Devdiscourse"),
    (39, "Esther Wanja Muthoni back in Kenya with baby; sentence quashed 28 Nov - People Daily"),
    (40, "M5.3 quake 12:47 UTC, 113km NW of Lata, Solomons, 10km deep - USGS"),
    (41, "Baroda 167/3 beat Vidarbha 162 by 7 wkts; final vs Andhra Sun - Hollywoodbets"),
]

DATECHECK = [
    "Gonzalez return to Venezuela - Thu 3 Dec",
    "Kyiv mall strike, 4 dead - Thu 3 Dec",
    "WMO strongest El Nino warning - 3 Dec",
    "Kim Jong Un ends China visit - 3 Dec",
    "One-tanker Hormuz claim - Thu (not Fri 3)",
    "Riyadh debris injures 4 - Thu 3 Dec",
    "Gaza 22,500 tents figure - Thu; boy Wed",
    "Ethiopia amendments passed - Thu 3 Dec",
    "UBS 3,302 billionaires report - Thu",
    "Europa Clipper flyby - Thu 20:14 UTC",
    "Nepal 3,915 declared dead - 3 Dec",
    "Jensen Huang Senate testimony - 3 Dec",
    "Canada 2030 emissions admission - Thu",
]


def scene(d, box, kind):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.rectangle(box, fill=CHARCOAL)
    d.rectangle([x0, y1 - 10, x1, y1], fill=SCARLET_D)
    if kind == "mountain":
        d.polygon([(x0 + 4, y1 - 10), (cx - 6, y0 + 16), (cx + 8, y1 - 10)], fill=GOLD_L)
        d.polygon([(cx - 2, y1 - 10), (cx + 12, y0 + 26), (x1 - 3, y1 - 10)], fill=CREAM)
        d.ellipse([x0 + 5, y0 + 5, x0 + 15, y0 + 15], fill=GOLD)
    elif kind == "atom":
        for a in (0, 60, 120):
            pts = []
            for t in range(0, 361, 12):
                r = math.radians(t)
                ex, ey = 17 * math.cos(r), 7 * math.sin(r)
                ra = math.radians(a)
                pts.append((cx + ex * math.cos(ra) - ey * math.sin(ra),
                            cy + ex * math.sin(ra) + ey * math.cos(ra)))
            d.line(pts, fill=GOLD_L, width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=SCARLET)
    elif kind == "factory":
        d.rectangle([x0 + 6, cy, x1 - 6, y1 - 10], fill=CREAM)
        d.rectangle([x0 + 10, y0 + 14, x0 + 17, cy], fill=GOLD_L)
        d.rectangle([cx + 2, y0 + 20, cx + 9, cy], fill=GOLD_L)
        for i in range(3):
            d.rectangle([x0 + 10 + i * 11, cy + 8, x0 + 17 + i * 11, cy + 16], fill=SCARLET)
    elif kind == "tent":
        d.polygon([(x0 + 4, y1 - 10), (cx, y0 + 14), (x1 - 4, y1 - 10)], fill=GOLD_L)
        d.polygon([(cx - 7, y1 - 10), (cx, cy + 4), (cx + 7, y1 - 10)], fill=CHARCOAL)
        d.line([(x0 + 3, y0 + 12), (x1 - 3, y0 + 8)], fill=CREAM, width=2)
    elif kind == "tanker":
        d.polygon([(x0 + 4, cy + 8), (x1 - 4, cy + 8), (x1 - 10, y1 - 12), (x0 + 10, y1 - 12)], fill=SCARLET)
        d.rectangle([cx - 12, cy - 2, cx + 10, cy + 8], fill=CREAM)
        d.polygon([(cx + 12, cy - 16), (cx + 17, cy - 4), (cx + 7, cy - 4)], fill=GOLD)
        d.line([(x0 + 3, y1 - 6), (x1 - 3, y1 - 6)], fill=GOLD_L, width=2)
    elif kind == "flags":
        d.line([(cx - 12, y0 + 10), (cx - 12, y1 - 10)], fill=CREAM, width=2)
        d.line([(cx + 12, y0 + 10), (cx + 12, y1 - 10)], fill=CREAM, width=2)
        d.rectangle([cx - 12, y0 + 10, cx + 2, y0 + 20], fill=SCARLET)
        d.rectangle([cx - 2, y0 + 10, cx + 12, y0 + 20], fill=GOLD_L)
    elif kind == "chart":
        pts = [(x0 + 6, cy - 8), (cx - 6, cy - 14), (cx + 2, cy - 2), (x1 - 7, cy + 14)]
        d.line(pts, fill=GOLD_L, width=3)
        d.polygon([(x1 - 7, cy + 14), (x1 - 15, cy + 12), (x1 - 8, cy + 5)], fill=SCARLET)
        d.line([(x0 + 6, y1 - 12), (x1 - 6, y1 - 12)], fill=CREAM, width=1)
    elif kind == "bank":
        d.polygon([(x0 + 5, cy - 8), (cx, y0 + 10), (x1 - 5, cy - 8)], fill=GOLD_L)
        for i in range(4):
            xx = x0 + 9 + i * 10
            d.rectangle([xx, cy - 4, xx + 5, y1 - 16], fill=CREAM)
        d.rectangle([x0 + 5, y1 - 15, x1 - 5, y1 - 11], fill=SCARLET)
    elif kind == "coin":
        d.ellipse([cx - 15, cy - 19, cx + 15, cy + 11], fill=GOLD, outline=GOLD_L, width=2)
        put(d, (cx, cy - 4), "B", font(19, bold=True), fill=CHARCOAL, anchor="mm")
    elif kind == "chip":
        d.rectangle([cx - 12, cy - 16, cx + 12, cy + 8], fill=CREAM)
        d.rectangle([cx - 6, cy - 10, cx + 6, cy + 2], fill=SCARLET)
        for i in range(-1, 2):
            d.line([(cx + i * 8, cy - 16), (cx + i * 8, cy - 22)], fill=GOLD_L, width=2)
            d.line([(cx + i * 8, cy + 8), (cx + i * 8, cy + 14)], fill=GOLD_L, width=2)
    elif kind == "court":
        d.line([(cx, y0 + 10), (cx, y1 - 14)], fill=CREAM, width=2)
        d.line([(x0 + 7, y0 + 16), (x1 - 7, y0 + 16)], fill=GOLD_L, width=2)
        for sx in (x0 + 7, x1 - 7):
            d.line([(sx, y0 + 16), (sx - 6, cy + 4)], fill=CREAM, width=1)
            d.line([(sx, y0 + 16), (sx + 6, cy + 4)], fill=CREAM, width=1)
            d.arc([sx - 7, cy - 2, sx + 7, cy + 10], 0, 180, fill=GOLD, width=2)
    elif kind == "sub":
        d.rounded_rectangle([x0 + 4, cy - 4, x1 - 4, cy + 10], 7, fill=CREAM)
        d.rectangle([cx - 6, cy - 14, cx + 6, cy - 4], fill=GOLD_L)
        d.polygon([(x1 - 4, cy + 3), (x1 - 12, cy - 4), (x1 - 12, cy + 10)], fill=SCARLET)
        for i in range(3):
            d.ellipse([x0 + 10 + i * 10, cy, x0 + 15 + i * 10, cy + 5], fill=CHARCOAL)
    elif kind == "shield":
        d.polygon([(cx, y0 + 9), (x1 - 8, y0 + 15), (x1 - 10, cy + 6), (cx, y1 - 12),
                   (x0 + 10, cy + 6), (x0 + 8, y0 + 15)], fill=GOLD)
        d.line([(cx - 8, cy - 2), (cx - 2, cy + 5), (cx + 9, cy - 9)], fill=CHARCOAL, width=3)


def card(d, x, y, w, h, item):
    num, kicker, status, head, body, kind = item
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=RULE, width=1)
    d.rectangle([x, y, x + w, y + 4], fill=SCARLET if num % 2 else GOLD)
    scene(d, (x + 5, y + 9, x + 49, y + h - 5), kind)
    tx = x + 55
    tw = w - 61
    d.ellipse([tx, y + 8, tx + 17, y + 25], fill=SCARLET)
    put(d, (tx + 8.5, y + 16.5), str(num), font(11, bold=True), fill=(255, 255, 255), anchor="mm")
    put(d, (tx + 21, y + 9), kicker, font(10.5, bold=True, cond=True), fill=SCARLET_D)
    sw = d.textlength(status, font=font(9, bold=True, cond=True)) + 8
    d.rectangle([x + w - sw - 5, y + 8, x + w - 5, y + 22], fill=CHARCOAL)
    put(d, (x + w - sw / 2 - 5, y + 15), status, font(9, bold=True, cond=True),
        fill=GOLD_L, anchor="mm")
    hy = y + 27
    for line in wrap(d, head, font(14.5, bold=True, cond=True), tw)[:2]:
        put(d, (tx, hy), line, font(14.5, bold=True, cond=True), fill=INK)
        hy += 16
    by = hy + 1
    for line in wrap(d, body, font(11, cond=True), tw)[:3]:
        put(d, (tx, by), line, font(11, cond=True), fill=(48, 44, 48))
        by += 12.5


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 11, H - 1], fill=SCARLET_D)
    d.rectangle([W - 12, 0, W - 1, H - 1], fill=GOLD)
    d.rectangle([0, 0, W - 1, H - 1], outline=CHARCOAL, width=3)
    # Masthead, scarlet, top-left
    d.rectangle([16, 14, 644, 100], fill=SCARLET)
    d.rectangle([16, 94, 644, 100], fill=GOLD)
    put(d, (28, 20), "THE SCARLET LEDGER", font(37, bold=True, cond=True), fill=(255, 250, 238))
    put(d, (29, 62), "Friday 4 December 2026", font(21, bold=True, cond=True), fill=GOLD_L)
    put(d, (632, 66), "41 STORIES · 2 SOURCES EACH", font(12, bold=True, cond=True),
        fill=(255, 250, 238), anchor="ra")
    # Pin map, top-right
    mx0, my0, mx1, my1 = 654, 14, 1008, 192
    d.rectangle([mx0, my0, mx1, my1], fill=CHARCOAL)
    put(d, (mx0 + 10, my0 + 6), "PIN MAP · LEAD STORIES 1-13", font(12.5, bold=True, cond=True), fill=GOLD_L)
    # stylised continents: dotted land masses
    land = [(676, 58, 120, 52), (706, 118, 58, 46), (812, 52, 96, 44),
            (824, 104, 62, 58), (906, 56, 88, 62), (944, 132, 52, 34)]
    for lx, ly, lw, lh in land:
        for gx in range(lx, lx + lw, 9):
            for gy in range(ly, ly + lh, 9):
                if ((gx * 7 + gy * 13) % 5) != 0:
                    d.ellipse([gx, gy, gx + 3.4, gy + 3.4], fill=(112, 104, 96))
    pins = {7: (700, 74), 10: (726, 90), 6: (836, 60), 3: (864, 64), 2: (892, 56),
            4: (862, 94), 13: (882, 122), 5: (910, 98), 8: (934, 126),
            12: (958, 74), 11: (968, 94), 1: (980, 152), 9: (790, 152)}
    for num, (px, py) in pins.items():
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=SCARLET, outline=GOLD_L, width=1)
        put(d, (px, py), str(num), font(10.5, bold=True), fill=(255, 255, 255), anchor="mm")
    put(d, (mx0 + 10, my1 - 20), "9 = global markets", font(10.5, cond=True), fill=CREAM)
    # KPI strip under masthead
    kpis = [("64", "PAPUA SERIES TOLL"), ("11,111", "DISPLACED"), ("-6,000", "US PAYROLL NOV"),
            ("6.00%", "RBI REPO RATE"), ("~$51,100", "BITCOIN FRI"), ("~$93", "BRENT FRI")]
    kx = 16
    kw = 628 / len(kpis)
    d.rectangle([16, 106, 644, 140], fill=CHARCOAL)
    for i, (val, lab) in enumerate(kpis):
        cx = kx + kw * i + kw / 2
        put(d, (cx, 109), val, font(16.5, bold=True, cond=True), fill=GOLD_L, anchor="ma")
        put(d, (cx, 128), lab, font(8.6, bold=True, cond=True), fill=CREAM, anchor="ma")
        if i:
            d.line([(kx + kw * i, 110), (kx + kw * i, 136)], fill=RULE)
    # 13 ledger cards, 3 staggered columns, deterministic shuffled order
    order = [5, 1, 9, 3, 12, 7, 2, 11, 4, 10, 6, 13, 8]
    by_num = {c[0]: c for c in CARDS}
    col_x = [16, 264, 512]
    col_off = [0, 13, 26]
    for idx, num in enumerate(order):
        col, row = idx % 3, idx // 3
        card(d, col_x[col], 148 + col_off[col] + row * 100, 240, 94, by_num[num])
    return img, d


def finish(img, d):
    # DATE CHECK, right-middle: quarantine, nothing here is Friday news
    x0, y0, x1, y1 = 762, 200, 1008, 494
    d.rectangle([x0, y0, x1, y1], fill=CHARCOAL)
    d.rectangle([x0, y0, x1, y0 + 30], fill=GOLD)
    put(d, (x0 + 10, y0 + 5), "DATE CHECK", font(17, bold=True, cond=True), fill=CHARCOAL)
    put(d, (x1 - 10, y0 + 8), "NOT FRIDAY", font(12, bold=True, cond=True), fill=SCARLET_D, anchor="ra")
    put(d, (x0 + 10, y0 + 34), "Held back: dated 3 Dec or earlier.", font(11, cond=True), fill=GOLD_L)
    yy = y0 + 54
    for item in DATECHECK:
        put(d, (x0 + 10, yy), "x", font(11, bold=True), fill=SCARLET)
        for line in wrap(d, item, font(11.3, cond=True), x1 - x0 - 34):
            put(d, (x0 + 24, yy), line, font(11.3, cond=True), fill=CREAM)
            yy += 13.5
        yy += 4.5
    # Ledger notes under date check
    ny0, ny1 = 502, 642
    d.rectangle([x0, ny0, x1, ny1], fill=PAPER, outline=SCARLET, width=2)
    put(d, (x0 + 10, ny0 + 7), "READ THE DATES", font(15, bold=True, cond=True), fill=SCARLET_D)
    notes = [
        "Papua: toll announced Fri; riots 1-2 Dec.",
        "Sarov: Thu-night blast, disclosed Fri;",
        "conventional site, radiation normal.",
        "Hormuz: IRGC CLAIM only, unverified;",
        "separate from 1 Dec and 3 Dec claims.",
        "Bitcoin/Brent/gold: Friday snapshots,",
        "not closing prices.",
    ]
    yy = ny0 + 30
    for line in notes:
        put(d, (x0 + 10, yy), line, font(11.8, cond=True), fill=INK)
        yy += 15
    # Source ledger panel filling the staggered gap under columns B-C
    d.rectangle([264, 578, 752, 642], fill=GOLD_L, outline=SCARLET, width=2)
    put(d, (278, 586), "SOURCE LEDGER", font(15, bold=True, cond=True), fill=SCARLET_D)
    put(d, (738, 586), "13 LEAD + 28 ALSO = 41", font(14, bold=True, cond=True),
        fill=CHARCOAL, anchor="ra")
    put(d, (278, 608), "Reuters · AP · BLS · RBI · WSJ · Yonhap · USGS · OECD · BBC",
        font(13, cond=True), fill=CHARCOAL)
    put(d, (278, 626), "Claims labelled CLAIM; snapshots labelled TODAY; dates checked.",
        font(12, cond=True), fill=SCARLET_D)
    # UTC timeline, horizontal, verified timestamps only
    ty0, ty1 = 648, 692
    d.rectangle([16, ty0, 1008, ty1], fill=PAPER, outline=RULE)
    put(d, (26, ty0 + 4), "FRIDAY IN UTC · VERIFIED TIMES", font(13, bold=True, cond=True), fill=SCARLET_D)
    d.line([(60, ty0 + 26), (964, ty0 + 26)], fill=GOLD, width=3)
    events = [(300, "08:00", "STOXX -0.25%"), (520, "12:47", "M5.3 Solomons"),
              (730, "14:30", "Bolton sentencing*"), (915, "ALL DAY", "RBI 6.00% / US jobs")]
    for ex, et, el in events:
        d.ellipse([ex - 5, ty0 + 21, ex + 5, ty0 + 31], fill=SCARLET, outline=GOLD_L)
        put(d, (ex, ty0 + 8), et, font(11.5, bold=True, cond=True), fill=INK, anchor="ma")
        put(d, (ex, ty0 + 31), el, font(10.5, cond=True), fill=GREY, anchor="ma")
    # Ticker above ALSO
    d.rectangle([16, 694, 1008, 722], fill=SCARLET)
    put(d, (26, 699), "TICKER", font(15, bold=True, cond=True), fill=GOLD_L)
    tick = ("Papua toll 64  +++  RBI 6.00%  +++  US payroll -6,000  +++  "
            "Bitcoin ~$51,100  +++  Brent ~$93  +++  Gold ~$3,735")
    put(d, (104, 701), tick, font(13.5, bold=True, cond=True), fill=(255, 250, 238))
    # ALSO band, bottom, two columns, stories 14-41
    ay0 = 728
    d.rectangle([16, ay0, 1008, 1008], fill=PAPER, outline=CHARCOAL, width=2)
    d.rectangle([16, ay0, 1008, ay0 + 24], fill=CHARCOAL)
    put(d, (26, ay0 + 3), "ALSO FRIDAY · STORIES 14-41", font(14.5, bold=True, cond=True), fill=GOLD_L)
    put(d, (998, ay0 + 5), "*14:30 UTC = 09:30 EST", font(10.5, cond=True), fill=CREAM, anchor="ra")
    half = (len(ALSO) + 1) // 2
    for i, (num, text) in enumerate(ALSO):
        col, row = divmod(i, half)
        xx = 26 + col * 496
        yy = ay0 + 30 + row * 17.6
        d.ellipse([xx, yy + 1, xx + 16, yy + 15], fill=SCARLET if num % 2 else CHARCOAL)
        put(d, (xx + 8, yy + 8), str(num), font(9.5, bold=True), fill=(255, 255, 255), anchor="mm")
        put(d, (xx + 21, yy + 1), text, font(11.6, cond=True), fill=INK)
        if row < half - 1:
            d.line([(xx, yy + 16.4), (xx + 468, yy + 16.4)], fill=(232, 220, 196))
    return img


if __name__ == "__main__":
    image, draw = render()
    image = finish(image, draw)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    image.save(out)
    print("wrote", out, image.size)
