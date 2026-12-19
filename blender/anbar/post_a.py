"""Post for «انبار آتش‌گرفته» (vertical 1080x1920 Short):
  split screen — top: کیان (frames/K), bottom: آرین (frames/A); the half of whoever is speaking grows (60/40);
  a 90 s countdown in the seam; Persian captions inside the speaker's half; Kian's phone dies -> his half goes
  black «تماس قطع شد», then Arian fills the screen (A frames from 1777 are 540x960); question card; branding.
Sound: the ElevenLabs takes (voices_fit) + effects from blender/sfx_library (Soundsnap files replace them when
the user sends them: put them in SFX below), music/fx ducked about -13 dB under every line.
    python3 post_a.py [--test 100,900,1700,1900] [--keep]
    out/anbar_final.mp4 (sound + captions)  out/anbar_silent.mp4 (captions, no sound)
    out/anbar_final_hook.mp4 / anbar_silent_hook.mp4 (4 s hook in front: what gets delivered)"""
import math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from lines_a import LINES, NAMES, FPS, QUESTION_TEXT, T, E  # noqa: E402
from brand import overlay, studio_signature, prepend_hook  # noqa: E402
TITLE = "انبار آتش‌گرفته"
FONT = os.path.join(HERE, "..", "fonts", "Vazirmatn-FD-ExtraBold.ttf")
W, H = 1080, 1920
SRC, TMP, OUT = os.path.join(HERE, "frames"), os.path.join(HERE, "post_tmp"), os.path.join(HERE, "out")
LIB = os.path.join(HERE, "..", "sfx_library")
SPLIT_END = 1776                    # last frame with both halves (A frames after this are 540x960)
END_FILM = 90.6                     # rendered picture ends; the question card holds to END
END = 94.0
T_DEAD = E("14_arian_left") + 1.6
T_BLACKK = T_DEAD - 0.75            # Kian's half cuts to black
T_COLLAPSE = T("07_kian_blocked") - 0.75
T_BURST = 79.8
COL = {"kian": (255, 130, 110), "arian": (130, 190, 255)}
_fc = {}


def font(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]


def fa(d, xy, text, f, fill, **kw):
    d.text(xy, text, font=f, fill=fill, direction="rtl", language="fa", **kw)


def seg(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


FA_DIG = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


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


# ------------------------------------------------------------------ who holds the bigger half (smoothed)
def active(t):
    who = "kian"
    for a, b, w, text, fn in LINES:
        if t >= a - 0.25:
            who = w
    return who


SHARE = []
s_ = 0.6
for i in range(int(END * FPS) + 1):
    t = i / FPS
    want = 0.6 if active(t) == "kian" else 0.4
    s_ += (want - s_) * 0.16
    SHARE.append(s_)


def load(cam, f, size):
    p = os.path.join(SRC, cam, f"f_{f:04d}.png")
    if not os.path.exists(p):                              # (test runs before the render is in)
        return Image.new("RGB", size, (40, 30, 25) if cam == "K" else (20, 25, 40))
    im = Image.open(p).convert("RGB").resize(size, Image.LANCZOS)
    if cam == "K":                                         # inside: lift the dark smoke a little (gamma 0.8)
        im = im.point(LIFT)
    return im


LIFT = [min(255, int(255 * (v / 255) ** 0.8 * 1.08)) for v in range(256)] * 3


def band(img, h):
    """centre crop of a 1080x1200 half to height h"""
    y0 = (img.height - h) // 2
    return img.crop((0, y0, W, y0 + h))


def caption_in(d, t, x0, y_bottom, maxw):
    for a, b, who, text, fn in LINES:
        if not (a <= t <= b + 0.25):
            continue
        f, fs = font(62), font(38)
        lines = wrap(d, text, f, maxw)
        y = y_bottom - 80 * (len(lines) - 1)
        fa(d, (W // 2, y - 74), NAMES[who], fs, COL[who], anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        for k, ln in enumerate(lines):
            fa(d, (W // 2, y + k * 80), ln, f, (255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


def timer(d, t, cy):
    left = max(0.0, 90.0 - t)
    sec = int(math.ceil(left - 1e-6))
    txt = f"{sec // 60:02d}:{sec % 60:02d}".translate(FA_DIG)
    red = left < 20 or (left < 30 and int(t * 2) % 2 == 0)
    f = font(64)
    w = 250
    d.rounded_rectangle((W // 2 - w // 2, cy - 46, W // 2 + w // 2, cy + 46), radius=46,
                        fill=(180, 20, 20) if red else (12, 12, 14), outline=(255, 255, 255), width=4)
    d.text((W // 2, cy + 2), txt, font=f, fill=(255, 255, 255), anchor="mm")


def frame(i, t, captions=True):
    f = i + 1
    if t >= END_FILM:                                       # question card over the last picture, darkened
        img = load("A", int(END_FILM * FPS), (W, H)).point(lambda v: int(v * 0.3))
        d = ImageDraw.Draw(img)
        al = seg(t, END_FILM, END_FILM + 0.6)
        c = int(255 * al)
        for k, ln in enumerate(wrap(d, QUESTION_TEXT, font(92), W - 140)):
            fa(d, (W // 2, H // 2 - 60 + k * 118), ln, font(92), (c, c, c), anchor="mm", stroke_width=6,
               stroke_fill=(0, 0, 0))
        return img
    if f > SPLIT_END:                                       # Arian alone
        img = load("A", f, (W, H))
        d = ImageDraw.Draw(img)
        timer(d, t, 300)
        if captions:
            caption_in(d, t, 0, H - 330, W - 160)
        return img
    s = SHARE[i]
    ht = int(H * s) - 4
    hb = H - ht - 8
    top = band(load("K", f, (W, 1200)), ht)
    bot = band(load("A", f, (W, 1200)), hb)
    if t >= T_BLACKK:                                       # his phone is dead
        top = Image.new("RGB", top.size, (0, 0, 0))
    elif t >= T_BLACKK - 0.5 and int(t * 16) % 3 == 0:      # flicker before it dies
        top = top.point(lambda v: int(v * 0.25))
    img = Image.new("RGB", (W, H), (0, 0, 0))
    img.paste(top, (0, 0))
    img.paste(bot, (0, ht + 8))
    d = ImageDraw.Draw(img)
    d.rectangle((0, ht, W, ht + 8), fill=(230, 230, 230))
    if t >= T_BLACKK:
        fa(d, (W // 2, ht // 2), "تماس قطع شد", font(84), (235, 60, 50), anchor="mm")
    timer(d, t, ht + 4)
    if captions:
        caption_in(d, t, 0, ht - 110, W - 160)              # Kian's lines sit in his half, Arian's in his
        cap = [ln for ln in LINES if ln[0] <= t <= ln[1] + 0.25]
        if cap and cap[0][2] == "arian":
            pass
    return img


def caption(img, t, i):
    d = ImageDraw.Draw(img)
    f = i + 1
    cap = [ln for ln in LINES if ln[0] <= t <= ln[1] + 0.25]
    if not cap or t >= END_FILM:
        return
    who = cap[0][2]
    if f > SPLIT_END:
        caption_in(d, t, 0, H - 330, W - 160)
    else:
        ht = int(H * SHARE[i]) - 4
        caption_in(d, t, 0, ht - 120 if who == "kian" else H - 170, W - 160)


# ------------------------------------------------------------------ sound
SR = 48000
NS = int(END * SR) + SR


def snd(path, gain_db=0.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32) * (10 ** (gain_db / 20))


def put(buf, x, t, fade=0.0, length=None):
    a = int(t * SR)
    if length:
        x = x[:int(length * SR)].copy()
    if fade:
        n = min(len(x), int(fade * SR))
        x = x.copy()
        x[-n:] *= np.linspace(1, 0, n)
    b = min(len(buf), a + len(x))
    if b > a:
        buf[a:b] += x[:b - a]


def loop(x, t0, t1, buf, gain_env=None):
    t = t0
    while t < t1:
        put(buf, x, t, fade=0.0, length=min(len(x) / SR, t1 - t))
        t += len(x) / SR - 0.05


def L(rel):
    return os.path.join(LIB, rel)


def mix():
    voice = np.zeros(NS, np.float32)
    for a, b, who, text, fn in LINES:
        put(voice, snd(os.path.join(HERE, "voices_fit", fn + ".wav")), a)
    fx = np.zeros(NS, np.float32)
    # fire bed: louder while we're inside with Kian, keeps going under the whole film
    fire = np.zeros(NS, np.float32)
    loop(snd(L("fire_explosion/flight2__campfire.mp3"), -8), 0.0, END_FILM, fire)
    loop(snd(L("fire_explosion/flight2__engine_burn.mp3"), -16), 0.0, END_FILM, fire)
    tt = np.arange(NS) / SR
    grow = 0.55 + 0.45 * np.clip(tt / 60.0, 0, 1)
    fire *= grow
    fx += fire
    wind = np.zeros(NS, np.float32)                       # the night outside
    loop(snd(L("ambience/twelve__roof_wind.mp3"), -20), 0.0, END_FILM, wind)
    fx += wind
    music = np.zeros(NS, np.float32)
    loop(snd(L("music/twelve__tension_clock.mp3"), -15), 0.0, T_BLACKK, music)
    music[int((T_BLACKK - 0.3) * SR):int(T_BLACKK * SR)] *= np.linspace(1, 0, int(0.3 * SR) + 0)[:len(music[int((T_BLACKK - 0.3) * SR):int(T_BLACKK * SR)])]
    put(fx, snd(L("impact/flight__impact.mp3"), -2), T_COLLAPSE + 0.55)          # the rack comes down
    put(fx, snd(L("impact/yakh__b_break.mp3"), -4), T_COLLAPSE + 0.65)
    put(fx, snd(L("fire_explosion/yakh__b_burst.mp3"), -6), T_COLLAPSE + 0.8)    # flames flare up on it
    knock = snd(L("door/twelve__door_bang.mp3"), -4)
    k_ = E("10_arian_knock") + 0.3
    while k_ < E("14_arian_left") + 0.2 - 0.2:                                  # same bursts as the animation
        burst = min(3.0, E("14_arian_left") + 0.2 - k_)
        put(fx, knock, k_, fade=0.2, length=burst)
        k_ += burst + 1.2
    put(fx, snd(L("heart_tension/sayeh__heart.mp3"), -10), 62.0, fade=1.0, length=11.0)
    put(fx, snd(L("heart_tension/sayeh__powerout.mp3"), -8), E("13_kian_battery") - 0.4)    # the battery fails
    put(fx, snd(L("phone/hostage2__call_end.mp3"), -6), T_BLACKK)                         # call dropped
    put(fx, snd(L("heart_tension/hostage1__tinnitus.mp3"), -22), T_BLACKK + 0.3, fade=2.0, length=5.5)
    put(fx, snd(L("door/hostage1__door_kick.mp3"), -2), T_BURST - 0.05)                   # the door bursts open
    put(fx, snd(L("heart_tension/sayeh__whoosh.mp3"), -4), T_BURST)
    put(fx, snd(L("fire_explosion/yakh__b_gas.mp3"), -10), T_BURST + 0.2, fade=2.0)
    put(fx, snd(L("music/door_noir__stinger.mp3"), -6), END_FILM)                         # the question
    fx[int(END_FILM * SR):] *= 0.0 + np.linspace(1, 0, NS - int(END_FILM * SR)) ** 0.5 * 0
    # duck music + fx about -13 dB under every line
    vabs = np.abs(voice)
    k = int(0.15 * SR)
    env = np.convolve(vabs, np.ones(k) / k, mode="same") > 0.004
    env = np.convolve(env.astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1.0 - 0.776 * np.clip(env * 1.5, 0, 1)
    bed = (fx + music) * duck
    # put the stinger back undimmed after the film (it was zeroed above with the rest of fx)
    sting = np.zeros(NS, np.float32)
    put(sting, snd(L("music/door_noir__stinger.mp3"), -6), END_FILM)
    out = voice + bed + sting
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, "anbar_mix_raw.wav")
    import wave
    pcm = np.clip(out[:int(END * SR)], -1, 1)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())
    final = os.path.join(OUT, "anbar_mix.wav")
    st = subprocess.run(["ffmpeg", "-v", "info", "-i", wav, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    import json
    j = json.loads(st[st.rindex("{"):st.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af",
                    f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
                    f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:linear=true,"
                    f"aformat=sample_rates=48000:channel_layouts=stereo", final], check=True)
    # speech must sit >= 10 dB over the bed while a line runs
    on = env > 0.5
    vs = 20 * np.log10(np.sqrt(np.mean(voice[on] ** 2)) + 1e-9)
    bs = 20 * np.log10(np.sqrt(np.mean(bed[on] ** 2)) + 1e-9)
    print(f"speech over bed: {vs - bs:.1f} dB", flush=True)
    return final


def encode(pattern, out, audio=None):
    a = ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", pattern] + a + ["-c:v", "libx264",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
    print(out, flush=True)


def main():
    test = [int(v) for v in sys.argv[sys.argv.index("--test") + 1].split(",")] if "--test" in sys.argv else None
    if "--audio" in sys.argv:
        mix()
        return
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(OUT, exist_ok=True)
    n = int(END * FPS)
    for i in (test or range(n)):
        t = i / FPS
        img = frame(i, t, captions=False)
        overlay(img, TITLE, t)
        studio_signature(img)
        img.save(os.path.join(TMP, f"n_{i:05d}.jpg"), quality=92)
        caption(img, t, i)
        img.save(os.path.join(TMP, f"c_{i:05d}.jpg"), quality=92)
        if i % 240 == 0:
            print("post", i, "/", n, flush=True)
    if test:
        return
    wav = mix()
    c, nn = os.path.join(TMP, "c_%05d.jpg"), os.path.join(TMP, "n_%05d.jpg")
    fin, sil, cln = (os.path.join(OUT, x) for x in ("anbar_final.mp4", "anbar_silent.mp4", "anbar_clean.mp4"))
    encode(c, fin, wav)
    encode(c, sil)
    encode(nn, cln, wav)
    t0 = T_COLLAPSE - 0.6                      # the hook: the burning rack falls across his way, he screams
    prepend_hook(fin, t0, os.path.join(OUT, "anbar_final_hook.mp4"), TITLE, "۹۰ ثانیه وقت داره...", hook_src=cln)
    prepend_hook(sil, t0, os.path.join(OUT, "anbar_silent_hook.mp4"), TITLE, "۹۰ ثانیه وقت داره...")
    if "--keep" not in sys.argv:
        shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    main()
