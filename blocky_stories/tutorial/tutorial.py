"""Persian tutorial: «ساخت انیمیشن داستانی با Claude و ElevenLabs» (16:9, 1920x1080, 30 fps).
Mock screens drawn with Pillow (Vazirmatn + raqm, RTL), timed to the narration's word times, then the
lantern short as the result and an outro.  usage:
    python tutorial.py [--from SEC] [--to SEC] [--still SEC out.png]     (writes out/tutorial_video.mp4, no audio)
Audio is mixed by sound.py."""
import json, math, os, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
STUDIO = os.path.join(ROOT, "blocky-studio")
sys.path.insert(0, os.path.join(ROOT, "blender", "brand"))
from brand import overlay

W, H, FPS = 1920, 1080, 30
FONT = os.path.join(ROOT, "blender", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL, WHITE, DIM, GREEN, RED, BLUE = (255, 200, 87), (245, 245, 250), (150, 158, 180), (80, 210, 120), (240, 90, 80), (90, 150, 255)
PANEL, PANEL2, LINE = (24, 28, 44), (34, 40, 62), (60, 68, 96)

MAIN = json.load(open(os.path.join(HERE, "words_main.json"), encoding="utf-8"))["words"]
OUTRO_RAW = json.load(open(os.path.join(HERE, "audio", "outro_words.json"), encoding="utf-8"))
MAIN_END = 151.6
RESULT_IN, RESULT_LEN = MAIN_END + 0.4, 64.6           # the lantern short from 0 s to just after «خاموش.» (word 122)
OUTRO_T0 = RESULT_IN + RESULT_LEN + 0.5
OUTRO = []
_tag = None
for w in OUTRO_RAW:
    if w["text"].startswith("["): _tag = w; continue
    s = w["start"] if not (_tag and w["end"] - w["start"] < 0.12) else _tag["start"] + 0.05
    OUTRO.append({"w": w["text"], "t": OUTRO_T0 + s, "end": OUTRO_T0 + w["end"]}); _tag = None
TOTAL = OUTRO[-1]["end"] + 2.2
T = lambda i: MAIN[i]["t"]
TO = lambda i: OUTRO[i]["t"]


@functools.lru_cache(None)
def F(size): return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
@functools.lru_cache(None)
def EMO(ch, size):
    f = ImageFont.truetype(EMOJI, 109, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def appear(t, t0, d=0.35): return ease((t - t0) / d) if t >= t0 else 0.0


def text(d, xy, s, size, fill=WHITE, anchor="mm", stroke=0, sf=(0, 0, 0)):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, direction="rtl", language="fa", stroke_width=stroke, stroke_fill=sf)
def ltr(d, xy, s, size, fill=WHITE, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor)
def tw(s, size, rtl=True):
    return F(size).getlength(s, direction="rtl" if rtl else None, language="fa" if rtl else None)


def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def put(base, lay, a=1.0, dy=0):
    """composite layer with opacity a and vertical offset dy"""
    if a <= 0: return
    if dy: lay = lay.transform(lay.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy))
    if a < 1:
        al = lay.getchannel("A").point(lambda v: int(v * a)); lay = lay.copy(); lay.putalpha(al)
    base.alpha_composite(lay)


def rrect(d, box, r=22, fill=PANEL, outline=None, width=2): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


# ------------------------------------------------------------------ background
def make_bg():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    top, bot = np.array([14, 18, 34.]), np.array([26, 14, 40.])
    img = top * (1 - y[..., None]) + bot * y[..., None] + 0 * x[..., None]
    g = np.exp(-(((x - 0.82) / 0.35) ** 2 + ((y - 0.15) / 0.45) ** 2))[..., None] * np.array([60, 40, 10.])
    img = np.clip(img + g, 0, 255).astype(np.uint8)
    im = Image.fromarray(img, "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    for gx in range(0, W, 80): d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 6))
    for gy in range(0, H, 80): d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 6))
    return im
BG = make_bg()


# ------------------------------------------------------------------ assets
def load(p, size=None):
    im = Image.open(p).convert("RGBA")
    return im.resize(size, Image.LANCZOS) if size else im
BOARD = sorted(f for f in os.listdir(os.path.join(STUDIO, "out", "lantern_board")) if f.endswith(".jpeg"))
@functools.lru_cache(None)
def board(i, w=150): return load(os.path.join(STUDIO, "out", "lantern_board", BOARD[i]), (w, w * 4 // 3))
CAST = load(os.path.join(STUDIO, "out", "lantern_cast.png")).crop((200, 200, 1080, 540))
FACES = load(os.path.join(STUDIO, "out", "lantern_faces.png")).crop((60, 170, 1220, 760))
TITLES = ["هر بچه یه ابر داره ☁️", "هر دروغ یه سنگ تو جیبت میشه 🪨", "دروازه فقط با خنده باز میشه 😂", "سایه‌ها شب‌ها میرن بیرون 🌙",
          "به آتیش‌دون‌ها دست نزن 🔥", "بارون فقط رو یه نفر می‌باره 🌧️", "میزِ آشپزخونه سالی یه راز میگه 🍲", "نیمه‌شب، دیوار سنگی 🕛",
          "هیچ‌وقت آخرین فانوس رو خاموش نکن 🏮", "یه شب بیدار شدم و دایناسورها بودن..."]
SCRIPT = [l.strip() for l in open(os.path.join(STUDIO, "projects", "lantern", "script.txt"), encoding="utf-8").read().replace(". ", ".\n").split("\n") if l.strip()]
def wave_env():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(STUDIO, "projects", "lantern", "audio", "narration.wav"), "-t", "40",
                          "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.abs(np.frombuffer(raw, np.int16).astype(np.float32) / 32768)
    n = 400; a = a[: len(a) // n * n].reshape(n, -1).max(1); return a / (a.max() + 1e-6)
WAVE = wave_env()
LWORDS = json.load(open(os.path.join(STUDIO, "projects", "lantern", "words.json"), encoding="utf-8"))["words"]
CODE = [l.rstrip() for l in open(os.path.join(STUDIO, "projects", "lantern", "make_story.py"), encoding="utf-8") if l.startswith('S("')][:14]


def emoji_text(lay, d, xy, s, size, fill=WHITE, anchor_right=True):
    """Persian text that may end in one emoji: draws the text right-aligned at xy and the emoji to its left"""
    parts = s.split(" "); emo = parts[-1] if parts and not any("؀" <= c <= "ۿ" for c in parts[-1]) and not parts[-1].endswith("...") else None
    body = " ".join(parts[:-1]) if emo else s
    x, y = xy
    text(d, (x, y), body, size, fill, anchor="rm")
    if emo:
        e = EMO(emo.replace("️", "")[0] if len(emo) > 1 and emo[1] == "️" else emo, int(size * 1.05))
        lay.alpha_composite(e, (int(x - tw(body, size) - 14 - e.width), int(y - e.height / 2)))


# ------------------------------------------------------------------ widgets
def step_badge(t, t0, n, title):
    lay = layer(); d = ImageDraw.Draw(lay)
    x, y = W - 120, 205
    d.ellipse([x - 52, y - 52, x + 52, y + 52], fill=YEL)
    text(d, (x, y + 4), "۱۲۳"[n - 1], 64, (30, 24, 10))
    text(d, (x - 80, y - 18), f"قدم {'اول دوم سوم'.split()[n - 1]}", 34, DIM, anchor="rm")
    text(d, (x - 80, y + 26), title, 46, WHITE, anchor="rm")
    return lay, appear(t, t0)


def chat_panel(d, box, title="Claude"):
    rrect(d, box, 26, PANEL, LINE)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y0 + 64], 26, fill=PANEL2); d.rectangle([x0, y0 + 40, x1, y0 + 64], fill=PANEL2)
    for k, c in enumerate([(240, 90, 80), (250, 190, 60), (80, 200, 110)]): d.ellipse([x0 + 26 + k * 30, y0 + 22, x0 + 44 + k * 30, y0 + 40], fill=c)
    ltr(d, ((x0 + x1) // 2, y0 + 32), title, 30, DIM)


def input_bar(d, box, typed="", plus_glow=0.0, chip=None):
    x0, y0, x1, y1 = box
    rrect(d, box, 30, PANEL2, LINE)
    cx, cy = x1 - 46, (y0 + y1) // 2
    if plus_glow > 0:
        r = 30 + 14 * plus_glow
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=YEL + (int(255 * plus_glow),), width=6)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(60, 70, 100))
    d.line([cx - 12, cy, cx + 12, cy], fill=WHITE, width=5); d.line([cx, cy - 12, cx, cy + 12], fill=WHITE, width=5)
    sx = x0 + 30
    d.ellipse([sx, cy - 24, sx + 48, cy + 24], fill=(200, 110, 70))
    d.polygon([(sx + 24, cy - 12), (sx + 14, cy + 2), (sx + 34, cy + 2)], fill=WHITE); d.rectangle([sx + 21, cy, sx + 27, cy + 12], fill=WHITE)
    right = cx - 50
    if chip:
        cw = tw(chip, 26, False) + 70
        rrect(d, [right - cw, cy - 26, right, cy + 26], 14, (52, 60, 90))
        file_icon(d, right - 40, cy)
        ltr(d, (right - 62, cy), chip, 26, WHITE, anchor="rm"); right -= cw + 16
    if typed: text(d, (right - 10, cy + 2), typed, 34, WHITE, anchor="rm")
    elif not chip: text(d, (right - 10, cy + 2), "پیام بنویس...", 30, (110, 118, 140), anchor="rm")


def file_icon(d, cx, cy, c=(255, 200, 87)):
    d.polygon([(cx - 14, cy - 18), (cx + 6, cy - 18), (cx + 14, cy - 10), (cx + 14, cy + 18), (cx - 14, cy + 18)], fill=c)
    d.polygon([(cx + 6, cy - 18), (cx + 14, cy - 10), (cx + 6, cy - 10)], fill=(180, 130, 40))


def bubble(d, x1, y, s, size=34, fill=(52, 92, 170), right=True, maxw=900):
    w = min(maxw, tw(s, size) + 60); h = size + 40
    box = [x1 - w, y, x1, y + h] if right else [x1, y, x1 + w, y + h]
    rrect(d, box, 24, fill)
    text(d, (box[2] - 30, y + h // 2 + 2), s, size, WHITE, anchor="rm")
    return box


def check(d, cx, cy, r=26, ok=True):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN if ok else RED)
    if ok: d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .48, cy - r * .35)], fill=WHITE, width=max(4, r // 5), joint="curve")
    else:
        k = r * .4; d.line([(cx - k, cy - k), (cx + k, cy + k)], fill=WHITE, width=max(4, r // 5)); d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=WHITE, width=max(4, r // 5))


def waveform(d, box, upto=1.0, col=YEL):
    x0, y0, x1, y1 = box; n = len(WAVE); mid = (y0 + y1) / 2; hh = (y1 - y0) / 2
    for i in range(int(n * upto)):
        x = x0 + (x1 - x0) * i / n; a = WAVE[i] * hh * 0.95 + 2
        d.line([(x, mid - a), (x, mid + a)], fill=col, width=2)


# ------------------------------------------------------------------ the lantern short as a frame source
class Clip:
    def __init__(self, path, size):
        self.path, self.size, self.p, self.next = path, size, None, None
    def frame(self, t):
        """frame at clip time t (sequential reads; reopens when jumping)"""
        fi = int(round(t * FPS))
        if self.p is None or fi != self.next:
            if self.p: self.p.kill()
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{fi / FPS:.3f}", "-i", self.path, "-vf",
                                       f"scale={self.size[0]}:{self.size[1]}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            self.next = fi
        b = self.p.stdout.read(self.size[0] * self.size[1] * 3); self.next += 1
        if len(b) < self.size[0] * self.size[1] * 3: return Image.new("RGB", self.size)
        return Image.frombuffer("RGB", self.size, b)
LANTERN = os.path.join(STUDIO, "out", "lantern_raw.mp4")
HOOKCLIP = Clip(LANTERN, (540, 720))
RESCLIP = Clip(LANTERN, (720, 960))
RESBG = Clip(LANTERN, (240, 320))


# ------------------------------------------------------------------ sections
def hook(img, t):
    # the short playing at the left, from its storm and rescue (t 98 s on), muted
    fr = HOOKCLIP.frame(98 + t).convert("RGBA")
    lay = layer(); d = ImageDraw.Draw(lay)
    rrect(d, [190, 160, 190 + 540 + 24, 160 + 720 + 24], 34, (8, 10, 18), (90, 96, 130), 3)
    lay.alpha_composite(fr, (202, 172))
    put(img, lay, appear(t, 0.1, 0.5))
    lay = layer(); d = ImageDraw.Draw(lay)
    X = W - 170
    text(d, (X, 250), "بدون هیچ نرم‌افزار انیمیشن", 72, WHITE, anchor="rm")
    d.rectangle([X - tw("بدون هیچ نرم‌افزار انیمیشن", 72), 300, X, 308], fill=YEL)
    put(img, lay, appear(t, T(4)))
    rows = [(9, "Blender", False), (11, "Roblox Studio", False), (14, "Claude", True), (15, "ElevenLabs", True), (18, "اسکیل رایگان", True)]
    for k, (wi, s, ok) in enumerate(rows):
        a = appear(t, T(wi))
        if a <= 0: continue
        lay = layer(); d = ImageDraw.Draw(lay); y = 390 + k * 100
        check(d, X - 30, y, 30, ok)
        col = WHITE if ok else (170, 170, 185)
        if s.isascii(): ltr(d, (X - 84, y), s, 52, col, anchor="rm")
        else: text(d, (X - 84, y + 3), s, 52, col, anchor="rm")
        if not ok:
            ww = tw(s, 52, False); d.line([(X - 84 - ww - 6, y), (X - 78, y)], fill=RED, width=6)
        put(img, lay, a, dy=int(30 * (1 - a)))


def formula(img, t, t0):
    lay = layer(); d = ImageDraw.Draw(lay)
    text(d, (W // 2, 210), "فرمولِ ویدیوهای پربازدید", 70, WHITE)
    put(img, lay, appear(t, t0))
    cards = [(44, "یک دنیا + یک قانون عجیب", 0), (57, "۲ تا ۳ دقیقه", 25), (62, "راوی بچه با یه عیب بامزه", 15), (71, "یه ایموجی توی عنوان", 6)]
    cw, gap = 400, 40; x_right = W // 2 + (4 * cw + 3 * gap) // 2
    for k, (wi, s, bi) in enumerate(cards):
        a = appear(t, T(wi))
        if a <= 0: continue
        lay = layer(); d = ImageDraw.Draw(lay)
        x1 = x_right - k * (cw + gap); x0 = x1 - cw
        rrect(d, [x0, 300, x1, 860], 28, PANEL, YEL if k == 0 else LINE, 3)
        th = board(bi, 300); lay.alpha_composite(th, (x0 + 50, 330))
        text(d, ((x0 + x1) // 2, 760), s, 34 if len(s) > 14 else 40, WHITE)
        text(d, (x1 - 24, 330 + 26), "۱۲۳۴"[k], 40, YEL, anchor="rm")
        if k == 0 and t >= T(50):
            text(d, ((x0 + x1) // 2, 812), "«هیچ‌وقت آخرین فانوس رو خاموش نکن»", 24, YEL)
        if k == 3 and t >= T(71):
            e = EMO("🏮", 70); lay.alpha_composite(e, ((x0 + x1) // 2 - 35, 790))
        put(img, lay, a, dy=int(40 * (1 - a)))


def step1(img, t, t0):
    lay, a = step_badge(t, t0, 1, "نصب اسکیل و ساختن داستان"); put(img, lay, a)
    box = [300, 290, 1560, 1000 - 60]
    lay = layer(); d = ImageDraw.Draw(lay); chat_panel(d, box)
    plus = 0.5 + 0.5 * math.sin((t - T(105)) * 8) if T(105) <= t < T(110) else 0
    chip = "blocky-3d-story-video.zip" if t >= T(110) and t < T(114) else None
    typed = ""
    if T(114) <= t < T(119):
        full = "اسکیل رو اجرا کن"; n = int(len(full) * min(1, (t - T(114)) / 1.0)); typed = full[:n]
    input_bar(d, [box[0] + 30, box[3] - 100, box[2] - 30, box[3] - 24], typed, plus, chip)
    put(img, lay, appear(t, t0 + 0.4))
    top = box[1] + 90; R = box[2] - 40
    # download card
    if T(91) <= t < T(110):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(91))
        rrect(d, [R - 760, top, R, top + 120], 22, (40, 48, 74), YEL, 2)
        file_icon(d, R - 50, top + 60)
        ltr(d, (R - 90, top + 44), "blocky-3d-story-video.zip", 34, WHITE, anchor="rm")
        text(d, (R - 90, top + 90), "لینک دانلود در توضیحات ویدیو", 26, DIM, anchor="rm")
        if t >= T(98):
            cx, cy = R - 700, top + 60; k = appear(t, T(98))
            d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=GREEN)
            d.line([(cx, cy - 16), (cx, cy + 12)], fill=WHITE, width=6); d.polygon([(cx - 14, cy + 2), (cx + 14, cy + 2), (cx, cy + 18)], fill=WHITE)
        put(img, lay, a, dy=int(30 * (1 - a)))
    y = top
    if t >= T(119):
        lay = layer(); d = ImageDraw.Draw(lay)
        bx = bubble(d, R, y, "اسکیل رو اجرا کن", 34)
        rrect(d, [bx[0] - 10 - 300, y + 6, bx[0] - 10, y + 62], 14, (52, 60, 90)); file_icon(d, bx[0] - 40, y + 34)
        ltr(d, (bx[0] - 62, y + 34), "skill.zip", 26, WHITE, anchor="rm")
        put(img, lay, 1 if t < T(131) else max(0, 1 - (t - T(131)) * 3)); y += 110
    if T(120) <= t < T(131):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(120))
        rrect(d, [box[0] + 40, y, box[0] + 820, y + 150], 20, (70, 30, 34), RED, 2)
        text(d, (box[0] + 790, y + 45), "خطا داد؟", 36, (255, 170, 160), anchor="rm")
        text(d, (box[0] + 790, y + 105), "متن خطا رو کپی کن و بگو: «درستش کن»", 30, WHITE, anchor="rm")
        put(img, lay, a, dy=int(30 * (1 - a)))
    if T(131) <= t < T(157):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(131))
        yy = top
        text(d, (R, yy + 20), "۱۰ ایده برای عنوان:", 32, DIM, anchor="rm")
        for k, s in enumerate(TITLES):
            ry = yy + 70 + k * 50
            if T(149) <= t and k == 8:
                g = appear(t, T(149), 0.25)
                d.rounded_rectangle([box[0] + 60, ry - 22, R + 10, ry + 24], 12, fill=(int(255 * g * .25), int(200 * g * .25), int(87 * g * .25)), outline=YEL, width=3)
            if t >= T(133) + k * 0.12:
                text(d, (R - 10, ry + 2), f"{'۱۲۳۴۵۶۷۸۹'[k] if k < 9 else '۱۰'}. ", 30, YEL, anchor="rm")
                emoji_text(lay, d, (R - 60, ry + 2), s, 30, WHITE if k == 8 or t < T(149) else (150, 155, 175))
        put(img, lay, a)
    if t >= T(157):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(157))
        text(d, (R, top + 20), "متن داستان — «هیچ‌وقت آخرین فانوس رو خاموش نکن»", 30, YEL, anchor="rm")
        scroll = max(0, (t - T(160)) * 26)
        for k, s in enumerate(SCRIPT[:40]):
            ry = top + 80 + k * 46 - scroll
            if top + 60 < ry < box[3] - 150: text(d, (R - 10, ry), s, 28, WHITE, anchor="rm")
        if t >= T(172):
            g = appear(t, T(172), 0.25)
            rrect(d, [box[0] + 60, box[3] - 220, box[0] + 360, box[3] - 140], 22, GREEN)
            text(d, (box[0] + 250, box[3] - 178), "تأیید", 38, WHITE); check(d, box[0] + 110, box[3] - 180, 24)
        put(img, lay, a)


def step2(img, t, t0):
    lay, a = step_badge(t, t0, 2, "صداگذاری با ElevenLabs"); put(img, lay, a)
    box = [200, 290, 1720, 940]
    lay = layer(); d = ImageDraw.Draw(lay); chat_panel(d, box, "ElevenLabs — Text to Speech")
    # voice selector (left column)
    if t >= T(185):
        rrect(d, [box[0] + 40, box[1] + 100, box[0] + 470, box[1] + 190], 18, PANEL2, YEL if t < T(194) else LINE, 2)
        text(d, (box[0] + 440, box[1] + 128), "صدا", 26, DIM, anchor="rm")
        ltr(d, (box[0] + 70, box[1] + 160), "Arash", 34, WHITE, anchor="lm")
        text(d, (box[0] + 440, box[1] + 162), "فارسی", 30, WHITE, anchor="rm")
    # generate button
    pressed = t >= T(227)
    rrect(d, [box[0] + 40, box[1] + 220, box[0] + 470, box[1] + 300], 18, YEL if pressed else (90, 80, 40))
    text(d, (box[0] + 255, box[1] + 262), "ساختن", 40, (30, 24, 10))
    # text area
    ta = [box[0] + 510, box[1] + 100, box[2] - 40, box[3] - 40]
    rrect(d, ta, 18, (18, 22, 36), LINE, 2)
    put(img, lay, appear(t, t0 + 0.4))
    lines = [("[storytelling]", "تو این دنیا، هر خونه یه فانوس داره..."), ("[mysterious]", "ولی یه چیز عجیبه."),
             ("[whispers]", "همه وایساده بودن و هیچ‌چی نمی‌دیدن."), ("[shouting]", "داد زدم. بردیا!"), ("[warm]", "حالا دیگه باورش می‌کنم.")]
    if t >= T(191):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(191))
        tags_on = appear(t, T(194), 0.4)
        for k, (tag, s) in enumerate(lines):
            ry = ta[1] + 50 + k * 68; x = ta[2] - 30
            if tags_on > 0:
                hl = (k == 2 and t >= T(207)) or (k == 3 and t >= T(211))
                w_ = tw(tag, 28, False) + 24
                rrect(d, [x - w_, ry - 22, x, ry + 22], 10, (90, 60, 20) if hl else (50, 46, 80))
                ltr(d, (x - 12, ry), tag, 28, YEL if hl else (200, 190, 255), anchor="rm")
                x -= (w_ + 16) * tags_on
            text(d, (x, ry + 2), s, 32, WHITE, anchor="rm")
        put(img, lay, a)
    for wi, tag, mean, row in ((207, "[whispers]", "پچ‌پچ", 0), (211, "[shouting]", "داد زدن", 1)):
        if t >= T(wi) and t < T(225):
            lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(wi))
            y = box[1] + 360 + row * 70; x = box[0] + 440
            ltr(d, (x - tw(mean, 34) - 70, y), tag, 34, YEL, anchor="rm")
            text(d, (x - tw(mean, 34) - 30, y + 2), "=", 34, WHITE, anchor="mm")
            text(d, (x, y + 2), mean, 34, WHITE, anchor="rm")
            put(img, lay, a)
    if t >= T(225):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(225))
        rrect(d, [ta[0] + 20, ta[3] - 170, ta[2] - 20, ta[3] - 20], 16, PANEL2)
        waveform(d, [ta[0] + 60, ta[3] - 150, ta[2] - 140, ta[3] - 40], min(1, (t - T(226)) / 1.6))
        if t >= T(231):
            cx, cy = ta[2] - 80, ta[3] - 95; d.ellipse([cx - 36, cy - 36, cx + 36, cy + 36], fill=GREEN)
            d.line([(cx, cy - 18), (cx, cy + 12)], fill=WHITE, width=6); d.polygon([(cx - 15, cy + 2), (cx + 15, cy + 2), (cx, cy + 20)], fill=WHITE)
        put(img, lay, a)
    if t >= T(233):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(233))
        b = [box[0] + 40, box[1] + 330, box[0] + 470, box[1] + 470]
        rrect(d, b, 18, (40, 48, 74), YEL, 2)
        ltr(d, (b[0] + 30, b[1] + 40), "narration.mp3", 30, WHITE, anchor="lm")
        text(d, (b[2] - 24, b[1] + 98), "← آپلود توی چتِ Claude", 30, YEL, anchor="rm")
        put(img, lay, a, dy=int(30 * (1 - a)))


NAMES = [(263, "خاموش", 120, 300), (264, "مادربزرگ", 280, 300), (265, "بردیا", 440, 300), (266, "بابای بردیا", 600, 300), (268, "نونوا", 760, 300), (270, "نگهبان", 190, 60)]
def step3(img, t, t0):
    lay, a = step_badge(t, t0, 3, "کاراکترها و استوری‌بورد"); put(img, lay, a)
    if t < T(256):            # word timing
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(245))
        b = [160, 360, 1760, 760]; rrect(d, b, 26, PANEL, LINE)
        text(d, (b[2] - 40, b[1] + 50), "زمانِ تک‌تکِ کلمه‌ها", 40, WHITE, anchor="rm")
        wb = [b[0] + 40, b[1] + 110, b[2] - 40, b[1] + 230]
        span = 6.0
        for i in range(len(WAVE)):
            tt = i / len(WAVE) * 40
            if tt > span: break
            x = wb[2] - (wb[2] - wb[0]) * tt / span; amp = WAVE[i] * 55 + 2; mid = (wb[1] + wb[3]) / 2
            d.line([(x, mid - amp), (x, mid + amp)], fill=(120, 130, 170), width=10)
        prog = max(0, (t - T(251)) / 3.2) * span
        for w in LWORDS[:14]:
            if w["t"] > span: break
            x0 = wb[2] - (wb[2] - wb[0]) * w["t"] / span; x1 = wb[2] - (wb[2] - wb[0]) * w["end"] / span
            if w["t"] <= prog:
                rrect(d, [x1, wb[3] + 20, x0 - 4, wb[3] + 80], 10, (90, 70, 20))
                text(d, ((x0 + x1) / 2, wb[3] + 52), w["w"].strip("،."), 26, YEL)
                ltr(d, ((x0 + x1) / 2, wb[3] + 104), f'{w["t"]:.2f}', 20, DIM)
        px = wb[2] - (wb[2] - wb[0]) * min(prog, span) / span; d.line([(px, wb[1] - 10), (px, wb[3] + 10)], fill=YEL, width=3)
        put(img, lay, a)
    elif t < T(271):          # cast
        lay = layer(); a = appear(t, T(256))
        im = CAST.resize((1320, 510), Image.LANCZOS); x0, y0 = (W - 1320) // 2, 300
        d = ImageDraw.Draw(lay); rrect(d, [x0 - 14, y0 - 14, x0 + 1334, y0 + 524], 24, PANEL, LINE); lay.alpha_composite(im, (x0, y0))
        sx = 1320 / 880
        for wi, s, px, py in NAMES:
            if t >= T(wi):
                g = appear(t, T(wi), 0.2); cx, cy = x0 + px * sx, y0 + (py + 40) * sx * 0.97
                if py < 100: cy = y0 + 40
                w_ = tw(s, 32) + 34; rrect(d, [cx - w_ / 2, cy - 26, cx + w_ / 2, cy + 26], 14, YEL)
                text(d, (cx, cy + 2), s, 32, (30, 24, 10))
        put(img, lay, a)
    elif t < T(286):          # faces
        lay = layer(); a = appear(t, T(271))
        im = FACES.resize((1160, 590), Image.LANCZOS); x0, y0 = (W - 1160) // 2, 300
        d = ImageDraw.Draw(lay); rrect(d, [x0 - 14, y0 - 14, x0 + 1174, y0 + 604], 24, PANEL, LINE); lay.alpha_composite(im, (x0, y0))
        text(d, (x0 - 30, y0 + 40), "برگه‌ی", 44, YEL, anchor="rm"); text(d, (x0 - 30, y0 + 100), "صورت", 44, YEL, anchor="rm")
        put(img, lay, a)
    elif t < T(344):          # storyboard grid
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(286))
        cols, tw_, gap = 16, 84, 8; th = tw_ * 4 // 3
        gx1 = W // 2 + (cols * (tw_ + gap)) // 2; gy0 = 300
        shown = int(max(0, (t - T(287)) / 2.4) * 78)
        for i in range(min(78, shown)):
            r, c = divmod(i, cols); x = gx1 - (c + 1) * (tw_ + gap); y = gy0 + r * (th + gap)
            lay.alpha_composite(board(i, tw_), (x, y))
        if t >= T(297):
            g = appear(t, T(297), 0.3)
            rrect(d, [30, 320, 205, 450], 24, YEL); text(d, (117, 370), "۷۸", 64, (30, 24, 10)); text(d, (117, 425), "نما", 30, (30, 24, 10))
        if t >= T(327):          # a wrong shot circled, then fixed
            i = 20; r, c = divmod(i, cols); x = gx1 - (c + 1) * (tw_ + gap); y = gy0 + r * (th + gap)
            if t < T(338): d.ellipse([x - 22, y - 22, x + tw_ + 22, y + th + 22], outline=RED, width=7); text(d, (x + tw_ / 2, y - 44), "اشتباه؟", 32, RED)
            else: d.rectangle([x - 6, y - 6, x + tw_ + 6, y + th + 6], outline=GREEN, width=7); check(d, x + tw_, y, 24)
        put(img, lay, a)
    else:                      # render
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, T(344))
        box = [260, 300, 1660, 930]; chat_panel(d, box)
        typed = "رندر"[: int(4 * min(1, max(0, (t - T(348)) / 0.6)))] if t < T(350) else ""
        input_bar(d, [box[0] + 30, box[3] - 100, box[2] - 30, box[3] - 24], typed)
        if t >= T(350):
            bubble(d, box[2] - 40, box[1] + 90, "رندر", 34)
            p = min(1, (t - T(350)) / 6.5)
            rrect(d, [box[0] + 60, box[1] + 220, box[2] - 60, box[1] + 270], 25, PANEL2)
            w_ = (box[2] - box[0] - 120) * p; rrect(d, [box[2] - 60 - w_, box[1] + 220, box[2] - 60, box[1] + 270], 25, GREEN)
            ltr(d, ((box[0] + box[2]) // 2, box[1] + 300), f"{int(p * 5287)} / 5287 frames", 26, DIM)
        if t >= T(363):
            for k, s in enumerate(CODE[:6]):
                ltr(d, (box[0] + 60, box[1] + 350 + k * 34), s[:110], 20, (150, 220, 170), anchor="lm")
        put(img, lay, a)


def result(img, t):
    lt = t - RESULT_IN
    bg = RESBG.frame(lt).resize((W, int(W * 4 / 3))).filter(ImageFilter.GaussianBlur(18)).crop((0, 300, W, 300 + H))
    bg = Image.blend(bg, Image.new("RGB", (W, H)), 0.55).convert("RGBA")
    img.alpha_composite(bg)
    fr = RESCLIP.frame(lt).convert("RGBA")
    lay = layer(); d = ImageDraw.Draw(lay)
    x0 = (W - 720) // 2; y0 = 70
    rrect(d, [x0 - 12, y0 - 12, x0 + 732, y0 + 972], 26, (8, 10, 18), (90, 96, 130), 3)
    lay.alpha_composite(fr, (x0, y0))
    text(d, (x0 - 60, 470), "نتیجه", 64, YEL, anchor="rm")
    text(d, (x0 - 60, 560), "«هیچ‌وقت آخرین", 40, WHITE, anchor="rm"); text(d, (x0 - 60, 620), "فانوس رو خاموش نکن»", 40, WHITE, anchor="rm")
    put(img, lay, appear(t, RESULT_IN, 0.5))


def outro(img, t):
    tiles = [(3, "Claude", "داستان"), (6, "ElevenLabs", "صدا"), (10, "اسکیل", "انیمیشن")]
    for k, (wi, a_, b_) in enumerate(tiles):
        if t < TO(wi): continue
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, TO(wi))
        x1 = W // 2 + 690 - k * 470; x0 = x1 - 420
        rrect(d, [x0, 280, x1, 560], 28, PANEL, YEL, 3)
        if a_.isascii(): ltr(d, ((x0 + x1) // 2, 370), a_, 54, WHITE)
        else: text(d, ((x0 + x1) // 2, 375), a_, 54, WHITE)
        text(d, ((x0 + x1) // 2, 480), b_, 44, YEL)
        put(img, lay, a, dy=int(30 * (1 - a)))
    if t >= TO(13):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, TO(13))
        rrect(d, [W // 2 + 30, 640, W // 2 + 420, 740], 50, (200, 40, 40)); text(d, (W // 2 + 225, 692), "سابسکرایب", 44, WHITE)
        rrect(d, [W // 2 - 420, 640, W // 2 - 30, 740], 50, PANEL2, WHITE, 3); text(d, (W // 2 - 225, 692), "لایک", 44, WHITE)
        put(img, lay, a)
    if t >= TO(22):
        lay = layer(); d = ImageDraw.Draw(lay); a = appear(t, TO(22))
        rrect(d, [W // 2 - 620, 790, W // 2 + 620, 900], 30, YEL)
        text(d, (W // 2, 846), "قانونِ عجیبِ دنیای تو چیه؟ بنویس توی کامنت‌ها", 46, (30, 24, 10))
        put(img, lay, a)


# ------------------------------------------------------------------ captions (word by word, the current one highlighted)
def chunks(words):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w["w"][-1] in ".،؟!," or len(cur) >= 7: out.append(cur); cur = []
    if cur: out.append(cur)
    return out
MCH, OCH = chunks(MAIN), chunks(OUTRO)
def captions(img, t):
    for words, chs in ((MAIN, MCH), (OUTRO, OCH)):
        for ch in chs:
            a, b = words[ch[0]]["t"] - 0.15, words[ch[-1]]["end"] + 0.25
            if not (a <= t < b): continue
            d = ImageDraw.Draw(img); size = 50; sp = 16
            ws = [words[i]["w"] for i in ch]; widths = [tw(s, size) for s in ws]
            total = sum(widths) + sp * (len(ws) - 1); x = W / 2 + total / 2; y = 1012
            d.rounded_rectangle([W / 2 - total / 2 - 30, y - 44, W / 2 + total / 2 + 30, y + 42], 22, fill=(0, 0, 0, 150))
            for i, s, w_ in zip(ch, ws, widths):
                cur = words[i]["t"] <= t
                text(d, (x, y), s, size, YEL if cur and t < words[i]["end"] + 0.25 else (WHITE if cur else (200, 200, 210)), anchor="rm", stroke=3)
                x -= w_ + sp
            return


SECTIONS = [(0, hook), (T(32), formula), (T(81), step1), (T(174), step2), (T(240), step3)]
def frame(t):
    img = BG.copy()
    if t < MAIN_END + 0.4:
        cur = [s for s in SECTIONS if s[0] <= t][-1]; t0, fn = cur
        nxt = next((s[0] for s in SECTIONS if s[0] > t), MAIN_END + 0.4)
        f = layer(); fn(f, t) if fn is hook else fn(f, t, t0)
        fade = min(1, (nxt - t) / 0.3) if nxt - t < 0.3 else 1
        put(img, f, fade)
    elif t < OUTRO_T0:
        result(img, t)
    else:
        outro(img, t)
    captions(img, t)
    img = img.convert("RGB")
    if not (RESULT_IN <= t < OUTRO_T0): overlay(img, "آموزش انیمیشن با Claude")
    return img


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--still":
        frame(float(a[1])).save(a[2]); sys.exit()
    t0 = float(a[a.index("--from") + 1]) if "--from" in a else 0; t1 = float(a[a.index("--to") + 1]) if "--to" in a else TOTAL
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(HERE, "out", "tutorial_video.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for n in range(n0, n1):
        p.stdin.write(frame(n / FPS).tobytes())
        if n % 300 == 0: print(f"{n / FPS:.1f}/{t1:.1f}", flush=True)
    p.stdin.close(); p.wait(); print("wrote", out, f"{(n1 - n0) / FPS:.1f} s")
