import os, re, json, time, math, asyncio, subprocess, datetime, urllib.request
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
import edge_tts

W, H, FPS = 720, 1280, 24
VOICES = ["vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"]
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def get(url, data=None, headers={}):
    req = urllib.request.Request(url, data, {"User-Agent": "Mozilla/5.0", **headers})
    return urllib.request.urlopen(req, timeout=120).read()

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
Từ các xu hướng hôm nay bên dưới, chọn 5 chủ đề khác nhau. Bỏ qua chính trị, tai nạn, tội phạm, người qua đời,
đời tư cá nhân. Nếu không đủ, dùng mẹo đời sống đúng mùa. Chỉ nêu sự kiện có trong tiêu đề tin, không bịa số liệu.
shot canh là cận cảnh hai tay cầm đồ vật, dùng xen kẽ; đổi pose và bối cảnh hợp lời đọc.
Mỗi video 10-12 cảnh, tổng lời đọc 200-230 từ (khoảng 60 giây).
Trả về JSON: [{"topic":"","title":"","hashtags":"","scenes":[{"text":"1-2 câu ngắn","emoji":["1 đồ vật minh hoạ"],"bg":"phongtam|bep|phongngu|ngoaitroi|toasang","shot":"nhanvat|canh","pose":"noi|vui|nghi|cam|buon","mood":"vui|buon|soc|thuong"}]}]

XU HƯỚNG:
""" + "\n".join(topics)
    return ask(prompt)

def ask(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for attempt, model in enumerate(["gemini-flash-latest", "gemini-flash-latest", "gemini-flash-lite-latest"]):
        try:
            r = get(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body,
                    {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            return json.loads(json.loads(r)["candidates"][0]["content"]["parts"][0]["text"])[:5]
        except Exception as e:
            print("Lỗi Gemini:", e)
            time.sleep(30 * (attempt + 1))
    raise RuntimeError("Không tạo được kịch bản")

def emoji_img(ch):
    im = Image.new("RGBA", (160, 160))
    ImageDraw.Draw(im).text((80, 80), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True, anchor="mm")
    box = im.getbbox()
    return im.crop(box) if box else im

from art import *

def layer(sc, icon, who, mouth, blink):
    im = Image.new("RGB", (1440, 2560))
    d = ImageDraw.Draw(im)
    scene_bg(d, sc.get("bg", "phongtam"), "#f7e6cf")
    if sc.get("shot") == "canh":
        for x, e in ((250, 60), (1190, 1380)):
            limb(d, [(e, 2560), (x + (150 if x < 720 else -150), 1750)], SKIN, 230)
        big = icon.resize((850, 850 * icon.height // icon.width), Image.LANCZOS)
        im.paste(big, (295, 1450 - big.height // 2), big)
        for x in (300, 1140):
            hand(d, x, 1740)
    else:
        character(d, who, sc.get("pose", "noi"), sc.get("mood", ""), mouth, blink)
        big = icon.resize((360, 360 * icon.height // icon.width), Image.LANCZOS)
        at = (540, 1380) if sc.get("pose") == "cam" else (1010, 650)
        im.paste(big, at, big)
    return im.resize((W, H), Image.LANCZOS)

def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]))

def render(scene, voice, out):
    mp3 = out + ".mp3"
    for attempt in range(3):
        try:
            asyncio.run(edge_tts.Communicate(scene["text"], voice, rate="+5%").save(mp3))
            break
        except Exception:
            if attempt == 2: raise
            time.sleep(10)
    dur = duration(mp3) + 0.15
    words = scene["text"].split()
    chunks = [" ".join(words[i:i+5]) for i in range(0, len(words), 5)]
    total = sum(map(len, chunks))
    icon = scene.get("img") or emoji_img((scene.get("emoji") or ["💡"])[0])
    who = "nu" if "HoaiMy" in voice else "nam"
    cache = {}
    font = ImageFont.truetype(FONT, 52)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", mp3, "-af", "apad", "-t", f"{dur:.3f}", "-c:v", "libx264",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", out],
        stdin=subprocess.PIPE)
    for n in range(int(dur * FPS) + 1):
        t = n / FPS
        key = (int(t * 7) % 2 == 0 and t < dur - 0.3, t % 3 > 2.85)
        if key not in cache:
            cache[key] = layer(scene, icon, who, *key)
        z = 1 + 0.05 * t / dur + 0.12 * max(0, 1 - t * 4)
        frame = cache[key].transform((W, H), Image.AFFINE, (1/z, 0, W/2*(1-1/z), 0, 1/z, H/2*(1-1/z)), Image.BILINEAR)
        acc, cap = 0, chunks[-1]
        for c in chunks:
            acc += len(c)
            if t / dur < acc / total:
                cap = c
                break
        lines, line = [], ""
        d = ImageDraw.Draw(frame)
        for w in cap.split():
            if line and d.textlength(line + " " + w, font=font) > W - 100:
                lines.append(line); line = w
            else:
                line = (line + " " + w).strip()
        for i, l in enumerate(lines + [line]):
            d.text((W // 2, 220 + i * 70), l, font=font, fill="white", stroke_width=5, stroke_fill="#33251c", anchor="mm")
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
Trả về JSON: [{{"title":"","hashtags":"","scenes":[{{"text":"","emoji":["1 đồ vật"],"bg":"phongtam|bep|phongngu|ngoaitroi|toasang","shot":"nhanvat|canh","pose":"noi|vui|nghi|cam|buon","mood":"vui|buon|soc|thuong","san_pham":false}}]}}]
san_pham=true ở các cảnh nhắc đến sản phẩm (dùng shot canh hoặc pose cam).""")[0]

def build(v, name, voice, img=None):
    for who, hair in (("nam", "#3b2418"), ("nu", "#2c1a14")):
        art.WHO[who] = (hair, random.choice(["#3f6fa8", "#d9668a", "#5c9e76", "#d9763c", "#8b66b0"]))
    parts = []
    for j, sc in enumerate(v["scenes"]):
        if img and sc.get("san_pham"):
            sc["img"] = img
        render(sc, voice, f"tmp/{name}_{j}.mp4")
        parts.append(f"file '{name}_{j}.mp4'")
    open("tmp/list.txt", "w").write("\n".join(parts))
    path = f"v/{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", "tmp/list.txt", "-c", "copy",
                    "-movflags", "+faststart", "site/" + path], check=True)
    return {"file": path, "title": v["title"], "tags": v["hashtags"], "seconds": round(duration("site/" + path)),
            "script": " ".join(s["text"] for s in v["scenes"])}

def main():
    os.makedirs("tmp", exist_ok=True); os.makedirs("site/v", exist_ok=True)
    done = []
    try:
        for i, v in enumerate(scripts(trends())):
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
    for i, p in enumerate(queue[:5]):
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
    json.dump({"date": today, "videos": done}, open("site/data.json", "w"), ensure_ascii=False)

main()
