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
Mỗi video 10-12 cảnh, tổng lời đọc 200-230 từ (khoảng 60 giây).
Trả về JSON: [{"topic":"","title":"","hashtags":"","scenes":[{"text":"1-2 câu ngắn","emoji":["1 đến 3 emoji đơn giản"],"color":"#mã màu pastel"}]}]

XU HƯỚNG:
""" + "\n".join(topics)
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
    raise SystemExit("Không tạo được kịch bản")

def emoji_img(ch):
    im = Image.new("RGBA", (160, 160))
    ImageDraw.Draw(im).text((80, 80), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True, anchor="mm")
    box = im.getbbox()
    return im.crop(box) if box else im

def background(color):
    try:
        im = Image.new("RGB", (W, H), color)
    except ValueError:
        im = Image.new("RGB", (W, H), "#f6e7d0")
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill="white", width=3)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill="white", width=3)
    d.rectangle([0, 1040, W, H], fill="#c98f6b")
    return im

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
    bg = background(scene.get("color", "#f6e7d0"))
    icons = [emoji_img(e) for e in scene["emoji"][:3]]
    size = [430, 300, 220][len(icons) - 1]
    icons = [i.resize((size, max(1, size * i.height // i.width)), Image.LANCZOS) for i in icons]
    font = ImageFont.truetype(FONT, 52)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", mp3, "-af", "apad", "-t", f"{dur:.3f}", "-c:v", "libx264",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", out],
        stdin=subprocess.PIPE)
    for n in range(int(dur * FPS) + 1):
        t = n / FPS
        frame = bg.copy()
        pop = min(1, 0.6 + t * 2)
        for k, ic in enumerate(icons):
            s = ic.resize((int(ic.width * pop), int(ic.height * pop)))
            cx = W * (k + 1) // (len(icons) + 1)
            cy = 720 + int(math.sin(t * 3 + k * 2) * 22)
            frame.paste(s, (cx - s.width // 2, cy - s.height // 2), s)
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

def main():
    os.makedirs("tmp", exist_ok=True); os.makedirs("site/v", exist_ok=True)
    done = []
    for i, v in enumerate(scripts(trends())):
        try:
            parts = []
            for j, sc in enumerate(v["scenes"]):
                render(sc, VOICES[i % 2], f"tmp/{i}_{j}.mp4")
                parts.append(f"file '{i}_{j}.mp4'")
            open("tmp/list.txt", "w").write("\n".join(parts))
            path = f"v/video{i+1}.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", "tmp/list.txt", "-c", "copy",
                            "-movflags", "+faststart", "site/" + path], check=True)
            done.append({"file": path, "title": v["title"], "tags": v["hashtags"], "topic": v["topic"],
                         "seconds": round(duration("site/" + path)),
                         "script": " ".join(s["text"] for s in v["scenes"])})
        except Exception as e:
            print("Bỏ qua video", i + 1, e)
    if not done: raise SystemExit("Không có video nào")
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7))).strftime("%d/%m/%Y")
    json.dump({"date": today, "videos": done}, open("site/data.json", "w"), ensure_ascii=False)

main()
