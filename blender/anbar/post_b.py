"""Post for «انبار آتش‌گرفته» v2 (ONE image, POV, vertical 1080x1920 Short):
  frames/B (540x960 POV) upscaled; my phone's screen gets the call UI drawn on the corners from screen_b.json
  (آرین on the line, call timer, battery 5% -> 4 -> 3 -> 2% -> 1% -> dead); only the bright screen pixels are
  replaced, so my thumb stays in front of it. A battery pill under the title keeps the % in sight all the time.
  Persian captions, question card, branding (moving logo), 4 s hook.
Sound: the ElevenLabs takes (voices_fit_b) + effects from blender/sfx_library, bed ducked about -13 dB under lines.
    python3 post_b.py [--test 30,700,950,1500,1720] [--keep]
    out/anbarb_final_hook.mp4 (sound + captions)  out/anbarb_silent_hook.mp4 (no sound)"""
import json, math, os, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from lines_b import LINES, NAMES, FPS, QUESTION_TEXT, T, E  # noqa: E402
from brand import overlay, studio_signature, prepend_hook  # noqa: E402
TITLE = "انبار آتش‌گرفته"
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
FONT_R = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-Regular.ttf")
W, H = 1080, 1920
SRC, TMP, OUT = os.environ.get("SRC_B", os.path.join(HERE, "frames", "B")), os.path.join(HERE, "post_tmp_b"), os.path.join(HERE, "out")
LIB = os.path.join(HERE, "..", "sfx_library")
BEATS = json.load(open(os.path.join(HERE, "beats_b.json")))
SCR = json.load(open(os.path.join(HERE, "screen_b.json")))
T_COLLAPSE, T_KNOCK0, T_KNOCK1 = BEATS["T_COLLAPSE"], BEATS["T_KNOCK0"], BEATS["T_KNOCK1"]
T_DEAD, T_OPEN, END_FILM = BEATS["T_DEAD"], BEATS["T_OPEN"], BEATS["END"]
N_FR = len(SCR)
END_FILM = (N_FR - 1) / FPS
END = END_FILM + 4.2
COL = {"me": (255, 205, 120), "arian": (130, 200, 255)}
FA_DIG = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
BATT = [(0.0, 5), (12.0, 4), (27.0, 3), (T("b09_me_two") - 0.6, 2), (T("b13_me_one") - 0.8, 1)]
CALL0 = 107.0                                         # the call has been running 1:47 when the film starts
_fc = {}


def font(s, reg=False):
    k = (s, reg)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT_R if reg and os.path.exists(FONT_R) else FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        tt = (cur + " " + w).strip()
        if d.textlength(tt, font=f, direction="rtl", language="fa") > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = tt
    lines.append(cur)
    return lines


def batt(t):
    v = BATT[0][1]
    for a, x in BATT:
        if t >= a:
            v = x
    return 0 if t >= T_DEAD else v


def screen_dim(t):
    """the same stutter as the screen emission in film_b.py"""
    keys = [(0, 1.0), (T("b13_me_one") - 0.1, 1.0), (T("b13_me_one") + 0.3, 0.6), (T("b13_me_one") + 0.5, 1.0),
            (T_DEAD - 0.6, 0.9), (T_DEAD - 0.35, 0.3), (T_DEAD - 0.2, 0.8), (T_DEAD, 0.0)]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= t <= b:
            return va + (vb - va) * (t - a) / max(b - a, 1e-6)
    return keys[-1][1]


# ------------------------------------------------------------------ the phone UI (portrait, 360x754)
SW, SH = 360, 754


def battery_icon(d, x, y, w, h, pct, red):
    d.rounded_rectangle((x, y, x + w, y + h), radius=4, outline=(240, 240, 240), width=3)
    d.rectangle((x + w, y + h * 0.3, x + w + 4, y + h * 0.7), fill=(240, 240, 240))
    fillw = max(3, int((w - 8) * max(pct, 3) / 100.0 * 3))          # exaggerated so 1-5 % is still visible
    d.rectangle((x + 4, y + 4, x + 4 + min(fillw, w - 8), y + h - 4), fill=(235, 45, 40) if red else (90, 220, 110))


def phone_ui(t):
    im = Image.new("RGB", (SW, SH), (14, 18, 26))
    d = ImageDraw.Draw(im)
    for y in range(SH):                                                       # dark blue gradient
        c = int(14 + 22 * y / SH)
        d.line((0, y, SW, y), fill=(c // 2, c // 2 + 4, c + 12))
    p = batt(t)
    red = p <= 2
    blink = red and int(t * 3) % 2 == 0
    # status bar
    d.text((26, 22), "23:41".translate(FA_DIG), font=font(26), fill=(235, 235, 235))
    battery_icon(d, SW - 86, 24, 46, 22, p, red)
    fa(d, (SW - 96, 35), f"{p}٪".translate(FA_DIG), font(26), (255, 80, 70) if red else (235, 235, 235), anchor="rm")
    # caller
    d.ellipse((SW // 2 - 78, 130, SW // 2 + 78, 286), fill=(70, 110, 160))
    fa(d, (SW // 2, 206), "آ", font(92), (240, 245, 255), anchor="mm")
    fa(d, (SW // 2, 344), NAMES["arian"], font(58), (255, 255, 255), anchor="mm")
    s = int(CALL0 + t)
    d.text((SW // 2, 404), f"{s // 60:02d}:{s % 60:02d}".translate(FA_DIG), font=font(34), fill=(170, 230, 180), anchor="mm")
    if red:                                                                    # low-battery warning
        bx = (24, 450, SW - 24, 540)
        d.rounded_rectangle(bx, radius=18, fill=(200, 30, 30) if blink else (120, 20, 20))
        fa(d, (SW // 2, 476), "باتری خیلی ضعیف است", font(26), (255, 255, 255), anchor="mm")
        fa(d, (SW // 2, 516), f"{p}٪".translate(FA_DIG), font(36), (255, 255, 255), anchor="mm")
    # buttons
    for k, x in enumerate((SW // 2 - 110, SW // 2, SW // 2 + 110)):
        d.ellipse((x - 34, 584, x + 34, 652), fill=(60, 66, 80))
    d.ellipse((SW // 2 - 44, 668, SW // 2 + 44, 740), fill=(225, 45, 45))
    d.rounded_rectangle((SW // 2 - 22, 698, SW // 2 + 22, 712), radius=6, fill=(255, 255, 255))
    return im


def persp_coeffs(dst, src):
    """PIL PERSPECTIVE data mapping output pixels (dst quad) to input pixels (src quad)"""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


LIFT = [min(255, int(255 * (v / 255) ** 0.85 * 1.05)) for v in range(256)] * 3


def load(f):
    p = os.path.join(SRC, f"f_{f:04d}.png")
    if not os.path.exists(p):
        return Image.new("RGB", (W, H), (40, 30, 25))
    return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)


def put_screen(img, f, t):
    pts = SCR.get(str(f))
    if not pts or any(z <= 0 for _, _, z in pts):
        return
    q = [(x * W, y * H) for x, y, _ in pts]
    if max(x for x, _ in q) < 0 or min(x for x, _ in q) > W or max(y for _, y in q) < 0 or min(y for _, y in q) > H:
        return
    dim = screen_dim(t)
    if dim <= 0.01:
        return
    ui = phone_ui(t)
    if dim < 0.99:
        ui = ui.point(lambda v: int(v * dim))
    co = persp_coeffs(q, [(0, 0), (SW, 0), (SW, SH), (0, SH)])
    warped = ui.transform((W, H), Image.PERSPECTIVE, co, Image.BICUBIC)
    quad = Image.new("L", (W, H), 0)
    ImageDraw.Draw(quad).polygon(q, fill=255)
    a = np.asarray(img).astype(np.int16)
    bright = (a.min(axis=2) > 120) & ((a.max(axis=2) - a.min(axis=2)) < 60)   # the glowing screen, not my thumb
    m = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    m = Image.fromarray((np.asarray(m).astype(np.uint16) * np.asarray(quad) // 255).astype(np.uint8))
    img.paste(warped, (0, 0), m)


def pill(d, t):
    """the battery % under the title, all the time; red and blinking at 2 % and 1 %"""
    p = batt(t)
    red = p <= 2
    x1, y = W - 46, 205
    if t >= T_DEAD:
        fa(d, (x1 - 10, y), "گوشی خاموش شد", font(44), (255, 70, 60), anchor="rm", stroke_width=5, stroke_fill=(0, 0, 0))
        return
    on = not red or int(t * 3) % 2 == 0
    w = 230 if red else 190
    d.rounded_rectangle((x1 - w, y - 38, x1, y + 38), radius=38, fill=(190, 25, 25) if red and on else (15, 15, 18),
                        outline=(255, 255, 255), width=3)
    battery_icon(d, x1 - w + 22, y - 16, 52, 32, p, red)
    fa(d, (x1 - 22, y + 2), f"{p}٪".translate(FA_DIG), font(52), (255, 255, 255), anchor="rm")


def caption(img, t):
    d = ImageDraw.Draw(img)
    for a, b, who, text, fn in LINES:
        if not (a <= t <= b + 0.25):
            continue
        f, fs = font(64), font(38)
        lines = wrap(d, text, f, W - 150)
        y = H - 300 - 84 * (len(lines) - 1)
        tag = "آرین (پشت تلفن)" if who == "arian" else "من"
        fa(d, (W // 2, y - 78), tag, fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for k, ln in enumerate(lines):
            fa(d, (W // 2, y + k * 84), ln, f, (255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


def frame(i, t):
    f = min(i + 1, N_FR)
    if t >= END_FILM:                                           # question card over the last picture
        img = load(N_FR).point(LIFT).point(lambda v: int(v * 0.3))
        d = ImageDraw.Draw(img)
        c = int(255 * seg(t, END_FILM, END_FILM + 0.6))
        for k, ln in enumerate(wrap(d, QUESTION_TEXT, font(90), W - 140)):
            fa(d, (W // 2, H // 2 - 60 + k * 116), ln, font(90), (c, c, c), anchor="mm", stroke_width=6,
               stroke_fill=(0, 0, 0))
        return img
    img = load(f).point(LIFT)
    put_screen(img, f, t)
    d = ImageDraw.Draw(img)
    pill(d, t)
    return img


# ------------------------------------------------------------------ sound
SR = 48000
NS = int(END * SR) + SR


def snd(path, gain_db=0.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32) * (10 ** (gain_db / 20))


def put(buf, x, t, fade=0.0, length=None, fade_in=0.0):
    a = int(t * SR)
    x = x[:int(length * SR)].copy() if length else x.copy()
    if fade:
        n = min(len(x), int(fade * SR))
        x[-n:] *= np.linspace(1, 0, n)
    if fade_in:
        n = min(len(x), int(fade_in * SR))
        x[:n] *= np.linspace(0, 1, n)
    b = min(len(buf), a + len(x))
    if b > a:
        buf[a:b] += x[:b - a]


def loop(x, t0, t1, buf):
    t = t0
    while t < t1:
        put(buf, x, t, length=min(len(x) / SR, t1 - t))
        t += len(x) / SR - 0.05


def L(rel):
    return os.path.join(LIB, rel)


def mix():
    voice = np.zeros(NS, np.float32)
    for a, b, who, text, fn in LINES:
        put(voice, snd(os.path.join(HERE, "voices_fit_b", fn + ".wav")), a)
    tt = np.arange(NS) / SR
    fx = np.zeros(NS, np.float32)
    fire = np.zeros(NS, np.float32)                       # the fire roars louder and louder
    loop(snd(L("fire_explosion/flight2__campfire.mp3"), -6), 0.0, T_OPEN + 1.0, fire)
    loop(snd(L("fire_explosion/flight2__engine_burn.mp3"), -13), 0.0, T_OPEN + 1.0, fire)
    fire *= (0.6 + 0.5 * np.clip(tt / 60.0, 0, 1)) * (1 - 0.6 * np.clip((tt - T_OPEN) / 1.5, 0, 1))
    fx += fire
    breath = np.zeros(NS, np.float32)                     # my own panting, right at the mic
    loop(snd(L("voice_fx/hostage1__pov_panting.mp3"), -12), 0.0, T_OPEN + 2.5, breath)
    fx += breath
    music = np.zeros(NS, np.float32)
    loop(snd(L("music/flight__music_tension.mp3"), -13), 0.0, T_DEAD, music)
    music *= 0.7 + 0.5 * np.clip((tt - 40) / 30.0, 0, 1)
    nfade = int(0.25 * SR)
    music[int(T_DEAD * SR) - nfade:int(T_DEAD * SR)] *= np.linspace(1, 0, nfade)
    for t0 in (T_KNOCK0 - 6.0, T_KNOCK0 + 0.0, T_KNOCK0 + 6.0, T_KNOCK0 + 12.0):          # the heart speeds up
        put(fx, snd(L("music/hostage1__heartbeat_riser.mp3"), -9), t0, fade=0.5)
    put(fx, snd(L("impact/flight__impact.mp3"), 0), T_COLLAPSE + 0.55)                     # the rack comes down
    put(fx, snd(L("impact/yakh__b_break.mp3"), -2), T_COLLAPSE + 0.65)
    put(fx, snd(L("fire_explosion/yakh__b_burst.mp3"), -4), T_COLLAPSE + 0.8)
    put(fx, snd(L("heart_tension/hostage1__whoosh.mp3"), -6), T_COLLAPSE + 0.3)
    knock = snd(L("door/twelve__door_bang.mp3"), -6)                                      # Arian banging outside
    k_ = T_KNOCK0
    while k_ < T_KNOCK1 - 0.3:
        dist = 1.0 - 0.6 * (1 - (k_ - T_KNOCK0) / max(T_KNOCK1 - T_KNOCK0, 1))            # louder as I get closer
        put(fx, knock * dist, k_, fade=0.2, length=min(3.0, T_KNOCK1 - k_))
        k_ += 4.2
    beep = snd(L("phone/door_noir__send.mp3"), -6)
    for a, p in BATT[1:]:                                                                  # every % lost: a beep
        put(fx, beep, a, fade=0.3, length=0.9 if p > 2 else 1.6)
    put(fx, snd(L("heart_tension/sayeh__powerout.mp3"), -6), T_DEAD - 0.4)                # the phone dies
    put(fx, snd(L("phone/hostage2__call_end.mp3"), -6), T_DEAD)
    put(fx, snd(L("heart_tension/hostage1__tinnitus.mp3"), -20), T_DEAD + 0.2, fade=1.5, length=3.5)
    put(fx, snd(L("door/hostage1__handle_rattle.mp3"), -4), T_OPEN - 1.0, length=1.2, fade=0.2)
    put(fx, snd(L("door/last_seat__apt_door.mp3"), -2), T_OPEN - 0.1)                     # the door gives way
    put(fx, snd(L("heart_tension/sayeh__whoosh.mp3"), -5), T_OPEN + 0.1)
    loop(snd(L("ambience/twelve__roof_wind.mp3"), -14), T_OPEN, END_FILM, fx)
    vabs = np.abs(voice)                                                                   # duck about -13 dB
    k = int(0.15 * SR)
    env = np.convolve(vabs, np.ones(k) / k, mode="same") > 0.004
    env = np.convolve(env.astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.776 * np.clip(env * 1.5, 0, 1)
    bed = (fx + music) * duck
    sting = np.zeros(NS, np.float32)
    put(sting, snd(L("music/door_noir__stinger.mp3"), -6), END_FILM)
    out = voice + bed + sting
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, "anbarb_mix_raw.wav")
    pcm = np.clip(out[:int(END * SR)], -1, 1)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())
    final = os.path.join(OUT, "anbarb_mix.wav")
    st = subprocess.run(["ffmpeg", "-v", "info", "-i", wav, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(st[st.rindex("{"):st.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af",
                    f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
                    f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:linear=true,"
                    f"aformat=sample_rates=48000:channel_layouts=stereo", final], check=True)
    on = env > 0.5
    vs = 20 * np.log10(np.sqrt(np.mean(voice[on] ** 2)) + 1e-9)
    bs = 20 * np.log10(np.sqrt(np.mean(bed[on] ** 2)) + 1e-9)
    print(f"speech over bed: {vs - bs:.1f} dB", flush=True)
    return final


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out, flush=True)


def main():
    if "--audio" in sys.argv:
        mix()
        return
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(i, t)
        overlay(img, TITLE, t)
        studio_signature(img)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=92)
        caption(img, t)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=92)
        if i % 240 == 0:
            print("post", i, "/", n, flush=True)
    if test:
        return
    wav = mix()
    c, nn = os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "n_%05d.jpg")
    fin, sil, cln = (os.path.join(OUT, x) for x in ("anbarb_final.mp4", "anbarb_silent.mp4", "anbarb_clean.mp4"))
    encode(c, fin, wav)
    encode(c, sil)
    encode(nn, cln, wav)
    t0 = T_COLLAPSE - 0.6
    sub = "گوشیم ۲٪ شارژ داره..."
    prepend_hook(fin, t0, os.path.join(OUT, "anbarb_final_hook.mp4"), TITLE, sub, hook_src=cln)
    prepend_hook(sil, t0, os.path.join(OUT, "anbarb_silent_hook.mp4"), TITLE, sub)
    if "--keep" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
