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
            hx, hy = hx + (25 if sx > 720 else -25), hy - 45
        limb(d, [(sx, 1330), (ex, ey)], shirt, 130)
        limb(d, [(ex, ey), (hx, hy)], SKIN, 90)
        hand(d, hx, hy)
    for x in (490, 950):
        d.ellipse([x - 55, 880, x + 55, 1010], fill=SKIN)
    d.ellipse([500, 660, 940, 1180], fill=SKIN)
    d.chord([475, 620, 965, 1060], 180, 360, fill=hair)
    for x in (540, 640, 740, 840):
        d.ellipse([x - 40, 700, x + 130, 850], fill=hair)
    for x in (625, 815):
        if blink or mood == "vui":
            d.arc([x - 40, 910, x + 40, 970], 180, 360, fill=LINE, width=16)
        else:
            d.ellipse([x - 26, 910, x + 26, 975], fill=LINE)
        tilt = {"buon": 30, "soc": -10, "gian": -35}.get(mood, 0) * (1 if x < 720 else -1)
        lift = 40 if mood == "soc" else 0
        d.line([(x - 50, 875 - lift + tilt), (x + 50, 875 - lift - tilt)], fill=LINE, width=18)
        d.ellipse([x - 90 if x < 720 else x + 20, 990, x - 20 if x < 720 else x + 90, 1035], fill="#e98f7c")
    if who == "ba":
        for x in (625, 815):
            d.ellipse([x - 65, 880, x + 65, 1005], outline=LINE, width=12)
        d.line([(690, 930), (750, 930)], fill=LINE, width=12)
    d.line([(720, 950), (705, 1015), (735, 1018)], fill="#b9775a", width=12)
    if mouth:
        d.ellipse([665, 1045, 775, 1120], fill="#7a2a28")
    elif mood == "buon":
        d.arc([660, 1070, 780, 1140], 200, 340, fill=LINE, width=16)
    else:
        d.arc([650, 990, 790, 1095], 20, 160, fill=LINE, width=16)
