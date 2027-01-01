import json, io, re, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageOps
import art

art.WHO.update({"ba": ("#b9b4ae", "#8b66b0"), "be": ("#3b2418", "#f0a030")})
VOICE = {"nam": ("vi-VN-NamMinhNeural", "+0Hz"), "nu": ("vi-VN-HoaiMyNeural", "+0Hz"),
         "ba": ("vi-VN-HoaiMyNeural", "-18Hz"), "be": ("vi-VN-HoaiMyNeural", "+35Hz")}
CACHE = {}

def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": "xuong-video/1.0 (github.com/togetherp346-ai/xuong-video)"})
    return urllib.request.urlopen(req, timeout=30).read()

def query(host, **p):
    p.update(action="query", format="json")
    pages = json.loads(api(f"https://{host}/w/api.php?" + urllib.parse.urlencode(p)))["query"]["pages"]
    return next(iter(pages.values()))

def photo(name):
    if not name:
        return None
    if name not in CACHE:
        CACHE[name] = None
        try:
            f = query("en.wikipedia.org", titles=name, redirects=1, prop="pageimages", piprop="name", pilicense="free")["pageimage"]
            info = query("commons.wikimedia.org", titles="File:" + f, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=960)["imageinfo"][0]
            meta = info["extmetadata"]
            clean = lambda k: re.sub("<[^>]+>", "", meta.get(k, {}).get("value", "")).strip()
            im = Image.open(io.BytesIO(api(info["thumburl"]))).convert("RGB")
            CACHE[name] = (im, f"Ảnh: {clean('Artist')[:35]} · {clean('LicenseShortName')} · Wikimedia")
        except Exception as e:
            print("Không có ảnh thật cho", name, e)
    return CACHE[name]

def card(frame, pic, label, font_path):
    im, credit = pic
    box = Image.new("RGB", (600, 470), "white")
    box.paste(ImageOps.fit(im, (570, 370)), (15, 15))
    d = ImageDraw.Draw(box)
    d.text((300, 418), label[:28], font=ImageFont.truetype(font_path, 38), fill="#33251c", anchor="mm")
    d.text((300, 455), credit, font=ImageFont.truetype(font_path, 15), fill="#777777", anchor="mm")
    frame.paste(box.resize((510, 400), Image.LANCZOS), (105, 325))

def cast(sc):
    names = [sc.get("nguoi") or "nu"] + list(sc.get("cung") or [])
    return [n for n in VOICE if n in names][:3]

def spots(sc):
    return {1: [360], 2: [200, 520], 3: [130, 360, 590]}[len(cast(sc))]

def group(sc, mouth, blink, phase, small):
    speaker = sc.get("nguoi") or "nu"
    people = cast(sc)
    out = Image.new("RGBA", (720, 1280))
    high = sc.get("tuong_tac") == "dap_tay"
    for who, cx in zip(people, spots(sc)):
        talk = who == speaker
        art.PHASE = phase if talk else 0
        im = Image.new("RGBA", (1440, 2560))
        pose = "vui" if high else sc.get("pose", "noi") if talk else "buon"
        mood = sc.get("mood", "") if talk else sc.get("phan_ung", "")
        art.character(ImageDraw.Draw(im), who, pose, mood, mouth and talk, blink)
        s = 0.23 if small else {1: 0.5, 2: 0.38, 3: 0.3}[len(people)]
        s *= (1.08 if talk else 1) * (0.8 if who == "be" else 1)
        im = im.crop((200, 500, 1240, 2350))
        im = im.resize((int(1040 * s), int(1850 * s)), Image.LANCZOS)
        out.alpha_composite(im, (max(0, min(720 - im.width, cx - im.width // 2)), 1170 - im.height + (0 if talk else 6 * phase)))
    return out
