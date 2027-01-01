import array, wave, os, re, json, time, math, asyncio, subprocess, datetime, urllib.request
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
import edge_tts

W, H, FPS = 720, 1280, 30
VOICES = ["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"]
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def get(url, data=None, headers={}):
    req = urllib.request.Request(url, data, {"User-Agent": "Mozilla/5.0", **headers})
    return urllib.request.urlopen(req, timeout=300).read()

def trends():
    root = ET.fromstring(get("https://trends.google.com/trending/rss?geo=VN"))
    out = []
    for item in root.iter("item"):
        news = [e.text for e in item.iter() if e.tag.endswith("news_item_title") and e.text]
        out.append(item.findtext("title") + " | " + "; ".join(news[:3]))
    return out

def scripts(topics):
    prompt = """Bạn viết kịch bản video TikTok hoạt hình tiếng Việt, kiểu mẹo đời sống: mở đầu bằng một tình huống
"bạn có hay..." gây tò mò, vạch ra vấn đề, đưa giải pháp, kết bằng lời kêu gọi bình luận. Giọng gần gũi, hài nhẹ.
Từ các xu hướng hôm nay bên dưới, chọn 1 chủ đề. Bỏ qua chính trị, tai nạn, tội phạm, người qua đời,
đời tư cá nhân. Nếu không đủ, dùng mẹo đời sống đúng mùa. Chỉ nêu sự kiện có trong tiêu đề tin, không bịa số liệu.
shot canh là cận cảnh hai tay cầm đồ vật, dùng xen kẽ; đổi pose và bối cảnh hợp lời đọc.
Mỗi video 10-12 cảnh, tổng lời đọc 200-230 từ (khoảng 60 giây).
Câu đầu tiên dưới 12 từ, đánh trúng nỗi phiền quen thuộc hoặc gây tò mò, không chào hỏi. Mỗi câu ngắn, như đang nói chuyện. Giữa video có một cú bất ngờ, câu cuối là một câu hỏi để người xem bình luận.\nViết thành hội thoại giữa 2-3 nhân vật (nam, nu, ba là bà, be là em bé): nguoi là người nói, text là lời của người đó, cung là người đang nghe và đối đáp. Xưng hô tự nhiên.\nKhi nhắc vật, cây, món ăn, con vật cụ thể: anh_thuc là tên bài Wikipedia tiếng Anh hoặc tên khoa học (rau diếp cá: Houttuynia cordata), ten_anh là tên tiếng Việt. Cảnh khác để trống.\nLời thoại giàu cảm xúc như người thật: dùng thán từ (Ôi trời!, Hả?, Trời đất ơi!), dấu ! ? và ba chấm. cam_xuc đúng với câu nói, đổi liên tục, có ít nhất một cảnh wow và một cảnh bực mình hài hước, không nói tục.\nTrả về JSON: [{"topic":"","title":"","hashtags":"","scenes":[{"text":"1-2 câu ngắn","emoji":["1 đồ vật minh hoạ"],"bg":"phongtam|bep|phongngu|phongkhach|ngoaitroi|cho|toasang","shot":"nhanvat|canh","pose":"noi|vui|nghi|cam|buon","mood":"vui|buon|soc|thuong","nguoi":"nam|nu|ba|be","cung":["nhân vật khác trong cảnh"],"phan_ung":"vui|buon|soc|thuong","tuong_tac":"noi|dua_do|dap_tay","anh_thuc":"","ten_anh":"","cam_xuc":"vui|wow|tucgian|buon|lo|thitham|thuong"}]}]

XU HƯỚNG:
""" + "\n".join(topics)
    done = []
    for _ in range(2):
        try:
            done.append(ask(prompt + "\nKhông chọn lại: " + "; ".join(v["topic"] for v in done))[0])
        except Exception as e:
            print("Thiếu 1 video xu hướng:", e)
    return done

def ask(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for attempt, model in enumerate(["gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3.5-flash-lite"] * 3):
        try:
            r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body,
                    {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            return json.loads(json.loads(r)["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e:
            print("Lỗi Gemini:", e)
            time.sleep(min(120, 20 * (attempt + 1)))
    raise RuntimeError("Không tạo được kịch bản")

def emoji_img(ch):
    im = Image.new("RGBA", (160, 160))
    ImageDraw.Draw(im).text((80, 80), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True, anchor="mm")
    box = im.getbbox()
    return im.crop(box) if box else im

from art import *
from cast import *

def layer(sc, icon, who, mouth, blink, phase):
    im = Image.new("RGBA", (1440, 2560))
    d = ImageDraw.Draw(im)
    if sc.get("shot") == "canh":
        y = int(30 * phase)
        for x, e in ((250, 60), (1190, 1380)):
            limb(d, [(e, 2600), (x + (150 if x < 720 else -150), 1750 + y)], SKIN, 230)
        big = icon.resize((850, max(1, 850 * icon.height // icon.width)), Image.LANCZOS)
        im.paste(big, (295, 1450 + y - big.height // 2), big)
        for x in (300, 1140):
            hand(d, x, 1740 + y)
    else:
        art.PHASE = phase
        character(d, who, sc.get("pose", "noi"), sc.get("mood", ""), mouth, blink)
        big = icon.resize((360, max(1, 360 * icon.height // icon.width)), Image.LANCZOS)
        at = (540, 1380) if sc.get("pose") == "cam" else (1030, 650 - 40 * phase)
        im.paste(big, at, big)
    return im.resize((W, H), Image.LANCZOS)

def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]))

# tốc độ %, cao độ Hz, âm lượng %, nét mặt
FEEL = {"vui": (12, 18, 5, "vui"), "wow": (10, 35, 15, "soc"), "tucgian": (15, -8, 25, "gian"),
        "buon": (-12, -15, -10, "buon"), "lo": (2, 10, 0, "buon"), "thitham": (-10, -5, -25, ""), "thuong": (5, 0, 0, "")}

def render(scene, voice, out):
    mp3 = out + ".mp3"
    voice, pitch = VOICE.get(scene.get("nguoi"), (voice, "+0Hz"))
    scene.setdefault("nguoi", "nu" if "HoaiMy" in voice else "nam")
    pic = photo(scene.get("anh_thuc"))
    speed, high, loud, face = FEEL.get(scene.get("cam_xuc"), FEEL["thuong"])
    pitch = f"{int(pitch[:-2]) + high:+d}Hz"
    if face:
        scene["mood"] = face
    for attempt in range(3):
        try:
            asyncio.run(edge_tts.Communicate(scene["text"], voice, rate=f"{speed:+d}%", pitch=pitch, volume=f"{loud:+d}%").save(mp3))
            break
        except Exception:
            if attempt == 2: raise
            time.sleep(10)
    dur = duration(mp3) + 0.15
    words = scene["text"].split()
    chunks = [" ".join(words[i:i+5]) for i in range(0, len(words), 5)]
    total = sum(map(len, chunks))
    icon = sticker(scene.get("img") or emoji_img((scene.get("emoji") or ["💡"])[0]))
    who = scene["nguoi"]
    hands = scene.get("shot") == "canh" and not pic
    cache = {}
    bg = Image.new("RGB", (1440, 2560))
    scene_bg(ImageDraw.Draw(bg), scene.get("bg", "phongtam"), "#f7e6cf")
    bg = bg.resize((W, H), Image.LANCZOS)
    side = random.choice([-1, 1]) if scene.get("vao", True) else 0
    font = ImageFont.truetype(FONT, 52)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", mp3, "-af", "apad", "-t", f"{dur:.3f}", "-c:v", "libx264",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", out],
        stdin=subprocess.PIPE)
    for n in range(int(dur * FPS) + 1):
        t = n / FPS
        key = ((0, 1, 2, 1)[int(t * 10) % 4] if t < dur - 0.3 else 0, t % 3 > 2.85, round((math.sin(t * 3.2) + 1) * 2.5) / 5)
        if hands:
            if key not in cache:
                cache[key] = layer(scene, icon, who, key[0], key[1], key[2])
            fg = cache[key]
        else:
            fg = group(scene, *key, bool(pic), t, cache)
        frame = bg.copy()
        dx = int(max(0, 1 - t / 0.35) ** 3 * W * side)
        frame.paste(fg, (dx, round(math.sin(t * 2.5) * 5)), fg)
        if pic:
            card(frame, pic, scene.get("ten_anh") or scene["anh_thuc"], FONT)
        elif not hands:
            people, xs = cast(scene), spots(scene)
            at = xs[people.index(who)] if who in people else 360
            size, y = 160, 340
            at = {1: 600, 2: 360}.get(len(people), at)
            if scene.get("tuong_tac") == "dua_do" and len(people) > 1:
                to = xs[(people.index(who) + 1) % len(people)] if who in people else xs[-1]
                at, y = at + (to - at) * min(1, t / dur * 1.6), 880
            p = min(1, t / 0.4) - 1
            size = max(8, int(size * (1 + 2.7 * p ** 3 + 1.7 * p ** 2)))
            y += int(math.sin(t * 3) * 10)
            prop = icon.resize((size, max(1, size * icon.height // icon.width)), Image.LANCZOS)
            frame.paste(prop, (int(max(0, min(720 - size, at - size / 2))), y), prop)
        d = ImageDraw.Draw(frame)
        mood = scene.get("mood")
        for k in range(4):
            px, py = (90, 620, 130, 600)[k], (480, 520, 760, 800)[k]
            if mood == "vui":
                q = 12 + 12 * abs(math.sin(t * 5 + k))
                d.polygon([(px, py-q*2), (px+q/2, py-q/2), (px+q*2, py), (px+q/2, py+q/2), (px, py+q*2), (px-q/2, py+q/2), (px-q*2, py), (px-q/2, py-q/2)], fill="#ffc531")
            elif mood in ("buon", "soc"):
                fall = (t * 120 + k * 50) % 200
                d.ellipse([px, py + fall, px + 16, py + fall + 26], fill="#5bb8e8")
        total = sum(map(len, words))
        acc, now = 0, len(words) - 1
        for n_word, w in enumerate(words):
            acc += len(w)
            if t / dur < acc / total:
                now = n_word
                break
        start = now // 5 * 5
        lines = [[]]
        for i in range(start, min(start + 5, len(words))):
            if lines[-1] and d.textlength(" ".join(words[j] for j in lines[-1] + [i]), font=font) > W - 100:
                lines.append([])
            lines[-1].append(i)
        for row, line in enumerate(lines):
            px = (W - d.textlength(" ".join(words[j] for j in line), font=font)) / 2
            for i in line:
                d.text((px, 220 + row * 70), words[i], font=font, fill="#ffd43b" if i == now else "white", stroke_width=5, stroke_fill="#33251c", anchor="lm")
                px += d.textlength(words[i] + " ", font=font)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    if ff.wait(): raise RuntimeError("ffmpeg lỗi")

import csv, random, art
from PIL import ImageOps

def products():
    try:
        text = open("sanpham/danhsach.csv", encoding="utf-8-sig").read()
    except FileNotFoundError:
        return []
    sep = ";" if text.split("\n")[0].count(";") > text.split("\n")[0].count(",") else ","
    rows = [r for r in csv.DictReader(text.splitlines(), delimiter=sep)
            if r.get("ten") and os.path.isfile("sanpham/" + (r.get("anh") or "").strip())]
    def order(r):
        n = (r.get("thu_tu") or "").strip()
        return int(n) if n.isdigit() else 10**6
    return sorted(rows, key=order)

def ad_script(p):
    return ask(f"""Viết 1 kịch bản video quảng cáo TikTok tiếng Việt, kiểu kể tình huống đời thường hài nhẹ rồi giới thiệu sản phẩm.
Tên sản phẩm: {p['ten']}
Thông tin: {p.get('mo_ta') or 'không có'}
Chỉ dùng thông tin trên. Không bịa công dụng, giá, khuyến mãi, chứng nhận; không hứa chữa bệnh; không nói "tốt nhất".
10-12 cảnh, tổng 200-230 từ, cảnh cuối mời xem sản phẩm.
Câu đầu tiên dưới 12 từ, đánh trúng nỗi phiền quen thuộc hoặc gây tò mò, không chào hỏi. Mỗi câu ngắn, như đang nói chuyện. Giữa video có một cú bất ngờ, câu cuối là một câu hỏi để người xem bình luận.\nViết thành hội thoại giữa 2-3 nhân vật (nam, nu, ba là bà, be là em bé): nguoi là người nói, text là lời của người đó, cung là người đang nghe và đối đáp. Xưng hô tự nhiên.\nKhi nhắc vật, cây, món ăn, con vật cụ thể: anh_thuc là tên bài Wikipedia tiếng Anh hoặc tên khoa học (rau diếp cá: Houttuynia cordata), ten_anh là tên tiếng Việt. Cảnh khác để trống.\nLời thoại giàu cảm xúc như người thật: dùng thán từ (Ôi trời!, Hả?, Trời đất ơi!), dấu ! ? và ba chấm. cam_xuc đúng với câu nói, đổi liên tục, có ít nhất một cảnh wow và một cảnh bực mình hài hước, không nói tục.\nTrả về JSON: [{{"title":"","hashtags":"","scenes":[{{"text":"","emoji":["1 đồ vật"],"bg":"phongtam|bep|phongngu|phongkhach|ngoaitroi|cho|toasang","shot":"nhanvat|canh","pose":"noi|vui|nghi|cam|buon","mood":"vui|buon|soc|thuong","nguoi":"nam|nu|ba|be","cung":["nhân vật khác trong cảnh"],"phan_ung":"vui|buon|soc|thuong","tuong_tac":"noi|dua_do|dap_tay","anh_thuc":"","ten_anh":"","cam_xuc":"vui|wow|tucgian|buon|lo|thitham|thuong","san_pham":false}}]}}]
san_pham=true ở các cảnh nhắc đến sản phẩm (dùng shot canh hoặc pose cam).""")[0]

def add_music(name, scenes, out):
    offsets, total = [], 0.0
    for j in range(len(scenes)):
        offsets.append(total)
        total += duration(f"tmp/{name}_{j}.mp4")
    own = os.path.isfile("nhac.mp3")
    rate = 22050
    buf = array.array("h", [0]) * int(total * rate + rate)
    def tone(at, freq, length, vol, rise=0):
        i0 = int(at * rate)
        for i in range(int(length * rate)):
            t = i / rate
            if i0 + i < len(buf):
                v = math.sin(6.2832 * (freq + rise * t) * t) * vol * math.exp(-5 * t / length) * min(1, i / 200)
                buf[i0 + i] += int(v)
    if not own:
        chords = [(262, 330, 392), (220, 262, 330), (175, 220, 262), (196, 247, 294)]
        for n in range(int(total / 0.3)):
            chord = chords[n // 8 % 4]
            tone(n * 0.3, chord[n % 3] * 2, 0.35, 1500)
            if n % 4 == 0:
                tone(n * 0.3, chord[0] / 2, 0.9, 2000)
    for at, sc in zip(offsets, scenes):
        feel = sc.get("cam_xuc")
        if feel == "wow":
            for k, f in enumerate((660, 880, 1320)):
                tone(at + k * 0.08, f, 0.3, 4500)
        elif feel == "tucgian":
            tone(at, 110, 0.35, 7000)
        elif feel == "buon":
            tone(at, 500, 0.5, 4000, -250)
        else:
            tone(at, 400, 0.12, 5000, 3000)
    with wave.open("tmp/m.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes(buf.tobytes())
    inputs = ["-i", "tmp/raw.mp4", "-i", "tmp/m.wav"]
    mix = "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]"
    if own:
        inputs += ["-stream_loop", "-1", "-i", "nhac.mp3"]
        mix = "[2:a]volume=0.12[n];[0:a][1:a][n]amix=inputs=3:duration=first:normalize=0[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", mix, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", out], check=True)

NOW = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
STAMP = NOW.strftime("%Y%m%d%H%M")

def previous():
    try:
        owner, repo = os.environ["GITHUB_REPOSITORY"].split("/")
        base = f"https://{owner}.github.io/{repo}/"
        kept = []
        stamps = []
        for v in json.loads(get(base + "data.json?" + STAMP))["videos"]:
            stamp = v["file"][2:14]
            if stamp not in stamps:
                stamps.append(stamp)
            if len(stamps) > 3:
                break
            try:
                open("site/" + v["file"], "wb").write(get(base + v["file"]))
                kept.append(v)
            except Exception as e:
                print("Không giữ được", v["file"], e)
        return kept
    except Exception as e:
        print("Chưa có video cũ:", e)
        return []

def build(v, name, voice, img=None):
    for who, hair in (("nam", "#3b2418"), ("nu", "#2c1a14")):
        art.WHO[who] = (hair, random.choice(["#3f6fa8", "#d9668a", "#5c9e76", "#d9763c", "#8b66b0"]))
    parts = []
    for j, sc in enumerate(v["scenes"]):
        sc["vao"] = j == 0 or sc.get("bg") != v["scenes"][j - 1].get("bg")
        if img and sc.get("san_pham"):
            sc["img"] = img
        render(sc, voice, f"tmp/{name}_{j}.mp4")
        parts.append(f"file '{name}_{j}.mp4'")
    open("tmp/list.txt", "w").write("\n".join(parts))
    path = f"v/{STAMP}-{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", "tmp/list.txt", "-c", "copy",
                    "-movflags", "+faststart", "tmp/raw.mp4"], check=True)
    add_music(name, v["scenes"], "site/" + path)
    return {"file": path, "title": v["title"], "tags": v["hashtags"], "seconds": round(duration("site/" + path)),
            "script": " ".join(s["text"] for s in v["scenes"])}

def main():
    os.makedirs("tmp", exist_ok=True); os.makedirs("site/v", exist_ok=True)
    done = []
    old = previous()
    try:
        for i, v in enumerate(scripts(trends() + ["KHÔNG làm lại các chủ đề này: " + "; ".join(v["title"] for v in old)])[:2]):
            try:
                d = build(v, f"xuhuong{i+1}", VOICES[i % 2])
                done.append({**d, "topic": "XU HƯỚNG: " + v["topic"]})
            except Exception as e:
                print("Bỏ qua video xu hướng", i + 1, e)
    except Exception as e:
        print("Lỗi phần xu hướng:", e)
    try:
        count = json.load(open("lich-su.json", encoding="utf-8"))
    except FileNotFoundError:
        count = {}
    queue = sorted(products(), key=lambda r: count.get(r["ten"], 0))
    for i, p in enumerate(queue[:2]):
        try:
            pic = ImageOps.exif_transpose(Image.open("sanpham/" + p["anh"].strip())).convert("RGBA")
            pic = ImageOps.contain(pic, (800, 800))
            img = Image.new("RGBA", (800, 800))
            img.paste(pic, ((800 - pic.width) // 2, (800 - pic.height) // 2))
            d = build(ad_script(p), f"quangcao{i+1}", VOICES[i % 2], img)
            done.append({**d, "topic": "QUẢNG CÁO: " + p["ten"]})
            count[p["ten"]] = count.get(p["ten"], 0) + 1
        except Exception as e:
            print("Bỏ qua sản phẩm", p["ten"], e)
    if not done:
        raise SystemExit("Không có video nào")
    json.dump(count, open("lich-su.json", "w", encoding="utf-8"), ensure_ascii=False)
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%d/%m/%Y")
    for v in done:
        v["topic"] += NOW.strftime(" · %H:%M %d/%m")
    json.dump({"date": today, "videos": done + old}, open("site/data.json", "w"), ensure_ascii=False)

main()
