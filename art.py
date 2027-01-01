PHASE = 0
SKIN, LINE = "#e9ad83", "#3a241c"
WHO = {"nam": ("#3b2418", "#3f6fa8"), "nu": ("#2c1a14", "#d9668a")}

def scene_bg(d, kind, color):
    W, H = 1440, 2560
    wall = {"bep": "#dcebdc", "phongngu": "#2f3c66", "ngoaitroi": "#bfe4f7", "toasang": "#ffe9ae", "phongtam": "#f7e6cf"}.get(kind, color)
    d.rectangle([0, 0, W, H], fill=wall)
    floor = 2080
    if kind == "toasang":
        for a in range(0, 360, 24):
            d.pieslice([-1200, -300, 2640, 3540], a, a + 12, fill="#fff5d6")
        return
    if kind == "ngoaitroi":
        d.ellipse([1050, 620, 1300, 870], fill="#ffd45c")
        for x, r in ((150, 330), (620, 260), (1300, 380)):
            d.ellipse([x - r, floor - r, x + r, floor + r], fill="#6fb36a")
        d.rectangle([0, floor, W, H], fill="#8fc77a")
        return
    if kind == "phongngu":
        d.rounded_rectangle([160, 650, 640, 1250], 20, fill="#17213f", outline="#e8d8bd", width=28)
        d.ellipse([430, 730, 560, 860], fill="#ffefb0")
        d.rectangle([880, 1500, 1440, floor], fill="#c9685a")
    else:
        for x in range(0, W, 180):
            d.line([(x, 0), (x, floor)], fill="white", width=6)
        for y in range(0, floor, 180):
            d.line([(0, y), (W, y)], fill="white", width=6)
        if kind == "bep":
            for x in (60, 1000):
                d.rounded_rectangle([x, 620, x + 380, 1020], 24, fill="#79a98b")
                d.ellipse([x + 300, 800, x + 340, 840], fill="white")
        else:
            d.ellipse([90, 700, 450, 1200], fill="#d4eef5", outline="#a8794f", width=24)
    d.rectangle([0, floor, W, H], fill="#b9805c")

def limb(d, pts, color, width):
    d.line(pts, fill=color, width=width, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - width/2, y - width/2, x + width/2, y + width/2], fill=color)

def hand(d, x, y):
    d.ellipse([x - 70, y - 70, x + 70, y + 70], fill=SKIN)
    limb(d, [(x, y), (x + 55, y - 75)], SKIN, 45)

def character(d, who, pose, mood, mouth, blink):
    hair, shirt = WHO.get(who, WHO["nam"])
    for x in (620, 820):
        limb(d, [(x, 1750), (x, 2250)], "#c9ced8", 150)
        d.ellipse([x - 110, 2220, x + 110, 2340], fill=LINE)
    if who == "ba":
        d.ellipse([620, 520, 820, 720], fill=hair)
    if who == "nu":
        d.rounded_rectangle([450, 650, 990, 1380], 250, fill=hair)
    d.rounded_rectangle([660, 1100, 780, 1300], 40, fill="#d99c74")
    d.rounded_rectangle([510, 1230, 930, 1810], 130, fill=shirt)
    arms = {"vui": [(330, 1130, 300, 880), (1110, 1130, 1140, 880)],
            "nghi": [(420, 1620, 600, 1680), (1060, 1560, 790, 1200)],
            "cam": [(420, 1600, 600, 1560), (1020, 1600, 840, 1560)],
            "buon": [(460, 1550, 470, 1830), (980, 1550, 970, 1830)]}
    a = arms.get(pose, [(440, 1550, 480, 1800), (1130, 1480, 1180, 1190)])
    for sx, (ex, ey, hx, hy) in zip((560, 880), a):
        if PHASE and pose != "buon":
            hx, hy = hx + (30 if sx > 720 else -30) * PHASE, hy - 60 * PHASE
        limb(d, [(sx, 1330), (ex, ey)], shirt, 130)
        limb(d, [(ex, ey), (hx, hy)], SKIN, 90)
        hand(d, hx, hy)
    d.polygon([(660, 1230), (720, 1330), (620, 1320)], fill="white")
    d.polygon([(780, 1230), (720, 1330), (820, 1320)], fill="white")
    for y in (1420, 1520, 1620):
        d.ellipse([700, y, 740, y + 40], fill="white")
    d.line([(520, 1735), (920, 1735)], fill=LINE, width=22)
    for x in (490, 950):
        d.ellipse([x - 55, 880, x + 55, 1010], fill=SKIN)
        d.ellipse([x - 25, 915, x + 25, 975], fill="#d39270")
    d.ellipse([500, 660, 940, 1180], fill="#dc9a72")
    d.ellipse([500, 660, 915, 1165], fill=SKIN)
    d.chord([475, 615, 965, 1060], 180, 360, fill=hair)
    if who == "nam":
        d.polygon([(500, 800), (600, 600), (860, 570), (820, 640), (960, 760), (760, 760), (620, 840)], fill=hair)
    elif who == "be":
        d.line([(720, 640), (700, 540), (770, 520)], fill=hair, width=45, joint="curve")
        for x in (560, 660, 760):
            d.ellipse([x, 700, x + 130, 830], fill=hair)
    else:
        d.pieslice([440, 620, 850, 960], 150, 320, fill=hair)
        d.pieslice([680, 640, 1000, 950], 220, 30, fill=hair)
        if who == "nu":
            d.ellipse([850, 730, 930, 810], fill="#ffd23f")
    d.arc([540, 660, 820, 860], 200, 300, fill="#ffffff", width=14)
    for x in (625, 815):
        left = x < 720
        if blink or mood == "vui":
            d.arc([x - 55, 905, x + 55, 990], 180, 360, fill=LINE, width=20)
        else:
            r = 68 if mood == "soc" else 58
            d.ellipse([x - 55, 940 - r, x + 55, 940 + r], fill="white", outline=LINE, width=10)
            k = 22 if mood == "soc" else 34
            d.ellipse([x - k, 950 - k, x + k, 950 + k], fill="#4a2a1a")
            d.ellipse([x - k + 8, 950 - k + 6, x - k + 32, 950 - k + 30], fill="white")
        tilt = {"buon": 30, "soc": -8, "gian": -38}.get(mood, 0) * (1 if left else -1)
        lift = 35 if mood == "soc" else 0
        d.line([(x - 55, 850 - lift + tilt), (x + 55, 850 - lift - tilt)], fill=hair if who != "ba" else "#8a847e", width=24)
        cx = x - 60 if left else x + 60
        d.ellipse([cx - 45, 1005, cx + 45, 1055], fill="#f08a7a")
    if who == "ba":
        for x in (625, 815):
            d.ellipse([x - 75, 865, x + 75, 1015], outline=LINE, width=12)
        d.line([(700, 930), (740, 930)], fill=LINE, width=12)
    d.line([(720, 975), (708, 1020), (732, 1024)], fill="#b9775a", width=12)
    if mouth or mood == "soc":
        d.ellipse([660, 1045, 780, 1095 + 25 * mouth if mouth else 1115], fill="#7a2a28", outline=LINE, width=8)
        d.chord([668, 1085, 772, 1091 + 25 * mouth if mouth else 1111], 0, 180, fill="#e5737a")
    elif mood == "vui":
        d.chord([640, 1000, 800, 1135], 0, 180, fill="#7a2a28", outline=LINE, width=10)
        d.rectangle([665, 1070, 775, 1090], fill="white")
    elif mood in ("buon", "gian"):
        d.arc([660, 1070, 780, 1140], 200, 340, fill=LINE, width=16)
    else:
        d.arc([650, 990, 790, 1095], 25, 155, fill=LINE, width=16)
    if mood == "gian":
        for dx, dy in ((0, 0), (45, 0), (0, 45), (45, 45)):
            d.arc([890 + dx * 1.4, 640 + dy * 1.4, 950 + dx * 1.4, 700 + dy * 1.4], (0 if dy else 90) if not dx else (270 if dy else 180), (90 if dy else 180) if not dx else (360 if dy else 270), fill="#e23b2e", width=16)

def box(d, x0, y0, x1, y1, fill, r=24):
    d.rounded_rectangle([x0, y0, x1, y1], r, fill=fill, outline="#8a6a55", width=8)

def plant(d, x, y):
    for dx, dy in ((-80, -190), (0, -260), (80, -180), (-40, -120), (50, -110)):
        d.ellipse([x + dx - 60, y + dy - 80, x + dx + 60, y + dy + 80], fill="#5f9e68" if dx else "#74b57a")
    d.polygon([(x - 90, y - 60), (x + 90, y - 60), (x + 60, y + 90), (x - 60, y + 90)], fill="#c8704a")

def scene_bg(d, kind, color):
    floor = 1980
    wall = {"bep": "#dfeee0", "phongngu": "#3a4878", "ngoaitroi": "#bfe4f7", "toasang": "#ffe9ae",
            "phongkhach": "#f6ddc8", "cho": "#cfeaf5"}.get(kind, "#f7e6cf")
    d.rectangle([0, 0, 1440, 2560], fill=wall)
    if kind == "toasang":
        for a in range(0, 360, 20):
            d.pieslice([-1200, -300, 2640, 3540], a, a + 10, fill="#fff5d6")
        return
    if kind in ("ngoaitroi", "cho"):
        for x, y in ((180, 280), (980, 200), (700, 760)):
            for dx, r in ((0, 80), (100, 120), (210, 75)):
                d.ellipse([x + dx - r, y - r, x + dx + r, y + r], fill="white")
        for x, r in ((100, 360), (640, 280), (1320, 420)):
            d.ellipse([x - r, floor - r, x + r, floor + r], fill="#8cc580")
        d.rectangle([0, floor, 1440, 2560], fill="#a5d48a")
        d.polygon([(560, floor), (880, floor), (1250, 2560), (190, 2560)], fill="#e8d3a8")
        if kind == "cho":
            for x0, c in ((40, "#e8604c"), (780, "#f2a93b")):
                box(d, x0 + 40, 1600, x0 + 580, floor + 40, "#b9805c")
                for i in range(6):
                    d.pieslice([x0 + i * 103, 900, x0 + i * 103 + 103, 1120], 0, 180, fill=c if i % 2 else "white")
                d.rectangle([x0, 900, x0 + 618, 1010], fill=c)
                for i in range(7):
                    d.ellipse([x0 + 70 + i * 70, 1530, x0 + 150 + i * 70, 1610], fill=("#e8604c", "#5f9e68", "#f2c14e")[i % 3])
        else:
            for x in (90, 1330):
                d.rectangle([x - 30, 1550, x + 30, floor + 60], fill="#8a5a3c")
                for dx, dy in ((-100, 1500), (100, 1500), (0, 1370)):
                    d.ellipse([x + dx - 150, dy - 150, x + dx + 150, dy + 150], fill="#5f9e68")
        return
    if kind in ("phongtam", "bep"):
        for x in range(0, 1440, 160):
            d.line([(x, 0), (x, floor)], fill="white", width=5)
        for y in range(20, floor, 160):
            d.line([(0, y), (1440, y)], fill="white", width=5)
    d.rectangle([0, floor, 1440, 2560], fill="#b9805c")
    for i, y in enumerate(range(floor + 110, 2560, 120)):
        d.line([(0, y), (1440, y)], fill="#a66f4e", width=6)
        for x in range(i % 2 * 180, 1440, 360):
            d.line([(x, y - 110), (x, y)], fill="#a66f4e", width=6)
    d.rectangle([0, floor, 1440, floor + 26], fill="#8a5a3c")
    if kind == "bep":
        for x in (40, 1000):
            box(d, x, 480, x + 400, 900, "#79a98b")
            d.line([(x + 200, 480), (x + 200, 900)], fill="#5f8a70", width=10)
        box(d, -30, 1660, 430, floor, "#79a98b")
        box(d, 1010, 1660, 1470, floor, "#79a98b")
        box(d, 70, 1490, 330, 1665, "#d9574a", 50)
        d.rectangle([40, 1510, 360, 1545], fill="#a83d33")
        plant(d, 1250, 1570)
    elif kind == "phongngu":
        box(d, 120, 500, 620, 1150, "#1b2547")
        d.ellipse([400, 590, 540, 730], fill="#ffefb0")
        for x, y in ((200, 620), (280, 900), (500, 980), (1000, 400), (1200, 750)):
            d.ellipse([x, y, x + 18, y + 18], fill="white")
        box(d, 930, 1500, 1500, floor, "#c9685a", 60)
        box(d, 1010, 1420, 1250, 1540, "white", 50)
        d.polygon([(110, 1420), (330, 1420), (390, 1590), (50, 1590)], fill="#f7cf6b")
        d.rectangle([205, 1590, 235, floor], fill="#8a5a3c")
    elif kind == "phongkhach":
        box(d, 140, 520, 600, 900, "#ffffff")
        d.polygon([(170, 870), (330, 640), (440, 770), (500, 700), (570, 870)], fill="#79a98b")
        box(d, -80, 1550, 520, 1900, "#5c8fb8", 90)
        box(d, -40, 1760, 560, floor + 30, "#4c7da4", 60)
        plant(d, 1270, 1880)
    else:
        d.ellipse([80, 520, 440, 1020], fill="#d4eef5", outline="#a8794f", width=24)
        box(d, 30, 1540, 500, 1680, "white", 60)
        box(d, 200, 1670, 330, floor, "#e8e8ee")
        box(d, 930, 900, 1440, 950, "#a8794f", 10)
        for i, c in enumerate(("#f08a7a", "#f2c14e", "#8fbce0", "#b58fd0")):
            box(d, 970 + i * 110, 760 - i % 2 * 50, 1045 + i * 110, 900, c, 30)
        plant(d, 1280, 1880)
