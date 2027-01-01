import math, json, io, re, urllib.parse, urllib.request
from PIL import ImageFilter, Image, ImageDraw, ImageFont, ImageOps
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

def sprite(who, pose, mood, mouth, blink, phase, s):
    art.PHASE = phase
    im = Image.new("RGBA", (1440, 2560))
    art.character(ImageDraw.Draw(im), who, pose, mood, mouth, blink)
    im = im.crop((200, 500, 1240, 2350)).resize((int(1040 * s), int(1850 * s)), Image.LANCZOS)
    edge = Image.new("RGBA", im.size, (58, 36, 28, 0))
    edge.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(5)))
    return Image.alpha_composite(edge, im)

def group(sc, mouth, blink, phase, small, t, cache):
    speaker = sc.get("nguoi") or "nu"
    people = cast(sc)
    out = Image.new("RGBA", (720, 1280))
    d = ImageDraw.Draw(out)
    for i, (who, cx) in enumerate(zip(people, spots(sc))):
        talk = who == speaker
        pose = "vui" if sc.get("tuong_tac") == "dap_tay" else sc.get("pose", "noi") if talk else "buon"
        mood = sc.get("mood", "") if talk else sc.get("phan_ung", "")
        s = 0.23 if small else {1: 0.5, 2: 0.38, 3: 0.3}[len(people)]
        s *= (1.08 if talk else 1) * (0.8 if who == "be" else 1)
        key = (who, mouth if talk else 0, blink, phase if talk else 0)
        if key not in cache:
            cache[key] = sprite(who, pose, mood, key[1], blink, key[3], s)
        im = cache[key].rotate(math.sin(t * 2.4 + i * 2) * (1.8 if talk else 0.7), Image.BICUBIC, center=(cache[key].width / 2, cache[key].height))
        x = max(0, min(720 - im.width, cx - im.width // 2))
        y = 1170 - im.height + round(math.sin(t * 3 + i * 1.7) * (6 if talk else 3))
        d.ellipse([cx - 420 * s, 1150, cx + 420 * s, 1185], fill=(40, 20, 10, 55))
        out.alpha_composite(im, (x, y))
    return out

def sticker(icon):
    icon = icon.convert("RGBA")
    icon.thumbnail((800, 800))
    pad = Image.new("RGBA", (icon.width + 40, icon.height + 40))
    pad.paste(icon, (20, 20))
    a = pad.getchannel("A").filter(ImageFilter.MaxFilter(11))
    out = Image.new("RGBA", pad.size)
    out.paste((40, 20, 10, 70), (8, 12), a)
    white = Image.new("RGBA", pad.size, "white")
    white.putalpha(a)
    out = Image.alpha_composite(out, white)
    return Image.alpha_composite(out, pad)
