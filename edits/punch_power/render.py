"""Punch-power edit: the mountain shadow-boxing clip with slow motion on every punch,
a freeze, and an estimated power read-out in a different graphic style per punch.
usage: python3 render.py [--still t1,t2,...]
Values are estimates (effective mass x measured hand speed / contact time), labelled as such."""
import cv2, numpy as np, subprocess, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '../../blender/fonts/Vazirmatn-FD-ExtraBold.ttf')
W, H, FPS = 1080, 1920, 30
SFX = os.path.join(HERE, '../../quiz/driving/episodes/ep05/audio/raw')

# ---- the punches (source frame at 29.92 fps, fist position in the 360x640 source) ----
SRC_FPS = 29.917
PUNCHES = [
    dict(f=42,  fist=(300, 330), name='جَب',        m=2.5, v=6.4),
    dict(f=47,  fist=(270, 430), name='مشت به بدن', m=3.2, v=7.1),
    dict(f=103, fist=(280, 330), name='جَب',        m=2.5, v=6.9),
    dict(f=109, fist=(270, 420), name='مشت به بدن', m=3.2, v=7.6),
]
DT = 0.012  # contact time (s)
for p in PUNCHES:
    p['s'] = p['f'] / SRC_FPS
    p['N'] = p['m'] * p['v'] / DT
    p['kg'] = p['N'] / 9.81
    p['kmh'] = p['v'] * 3.6
    p['J'] = 0.5 * p['m'] * p['v'] ** 2
STRONG = max(range(4), key=lambda i: PUNCHES[i]['N'])

# ---- timeline: list of segments (src_from, src_to, speed) / ('freeze', punch, dur) ----
FREEZE = 1.7
segs = [('play', 0.0, 1.30, 1.0)]
P = PUNCHES
segs += [('play', 1.30, P[0]['s'], 0.25), ('freeze', 0, FREEZE), ('play', P[0]['s'], 1.50, 0.5),
         ('play', 1.50, P[1]['s'], 0.25), ('freeze', 1, FREEZE), ('play', P[1]['s'], 1.66, 0.5),
         ('play', 1.66, 3.28, 1.35),
         ('play', 3.28, P[2]['s'], 0.25), ('freeze', 2, FREEZE), ('play', P[2]['s'], 3.55, 0.5),
         ('play', 3.55, P[3]['s'], 0.25), ('freeze', 3, FREEZE), ('play', P[3]['s'], 4.12, 1.0),
         ('summary', 4.12, 4.2)]
frames = []   # (src_time, kind, idx, local_t)
t_marks = {}  # events for sound / overlays: punch i -> output time of freeze start
for sg in segs:
    if sg[0] == 'play':
        _, a, b, sp = sg; n = max(1, round((b - a) / sp * FPS))
        for k in range(n): frames.append((a + (b - a) * k / n, 'play', sp, k / FPS))
    elif sg[0] == 'freeze':
        _, i, d = sg; t_marks[i] = len(frames) / FPS
        for k in range(round(d * FPS)): frames.append((PUNCHES[i]['s'], 'freeze', i, k / FPS))
    else:
        t_marks['summary'] = len(frames) / FPS
        for k in range(round(sg[2] * FPS)): frames.append((sg[1], 'summary', 0, k / FPS))
DUR = len(frames) / FPS

# ---- source frames (120 fps interpolated) ----
cap = cv2.VideoCapture(os.path.join(HERE, 'src/m120.mp4')); SRC = []
while True:
    ok, fr = cap.read()
    if not ok: break
    SRC.append(fr)
def src_frame(s):
    return SRC[min(len(SRC) - 1, max(0, round(s * 120)))]

# ---- helpers ----
_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
    return _fc[sz]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lin(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eout(x): return 1 - (1 - x) ** 3
def eback(x):
    c = 1.9; x = x - 1; return 1 + (c + 1) * x ** 3 + c * x ** 2
def fa(n, d=0):
    s = f'{n:,.{d}f}' if d else f'{round(n):,}'
    return s.replace(',', '٬').replace('.', '٫')
def ctext(dr, xy, s, sz, fill, anchor='mm', stroke=0, sfill=(0, 0, 0)):
    dr.text(xy, s, font=font(sz), fill=fill, anchor=anchor, direction='rtl' if any('\u0600' <= c <= '\u06ff' for c in s) else None,
            stroke_width=stroke, stroke_fill=sfill)
def rrect(dr, box, r, fill, outline=None, w=0): dr.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)
def glow_layer(img, rad=18):
    g = img.filter(ImageFilter.GaussianBlur(rad)); return Image.alpha_composite(g, img)

YEL = (255, 210, 60); RED = (255, 70, 70); WHITE = (255, 255, 255); CYAN = (60, 220, 255)

def fist_xy(i, zoom=1.0):
    x, y = PUNCHES[i]['fist']
    return W / 2 + (x * 3 - W / 2) * zoom, H / 2 + (y * 3 - H / 2) * zoom

# ---- per-punch styles ----
def chips(dr, i, lt, y=1640):
    p = PUNCHES[i]
    items = [f'{fa(p["N"])} نیوتن', f'{fa(p["kg"])} کیلوگرم', f'{fa(p["kmh"])} km/h', f'{fa(p["J"])} ژول']
    for k, s in enumerate(items):
        a = eout(lin(lt, 0.55 + k * 0.08, 0.85 + k * 0.08))
        if a <= 0: continue
        cx = 905 - k * 243; yy = y + (1 - a) * 60
        rrect(dr, (cx - 112, yy - 38, cx + 112, yy + 38), 38, (10, 14, 28, int(200 * a)), (255, 255, 255, int(90 * a)), 2)
        ctext(dr, (cx, yy), s, 34, (255, 255, 255, int(255 * a)))

def style_gauge(ov, dr, i, lt):   # speedometer needle in Newtons
    p = PUNCHES[i]; cx, cy, R = 540, 560, 300
    a = eout(lin(lt, 0, .35))
    rrect(dr, (cx - R - 40, cy - R - 40, cx + R + 40, cy + 130), 60, (8, 12, 26, int(190 * a)))
    for k in range(41):
        ang = math.pi + math.pi * k / 40; c = (int(80 + 175 * k / 40), int(220 - 150 * k / 40), 90, int(255 * a))
        r1, r2 = R - (34 if k % 5 == 0 else 18), R
        dr.line((cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)), fill=c, width=8 if k % 5 == 0 else 4)
    for k, lab in enumerate(['0', '1000', '2000', '3000']):
        ang = math.pi + math.pi * k / 3
        ctext(dr, (cx + (R - 80) * math.cos(ang), cy + (R - 80) * math.sin(ang)), lab, 30, (255, 255, 255, int(200 * a)))
    k = eout(lin(lt, .2, 1.0)); val = p['N'] * k + 18 * math.sin(lt * 40) * (1 - lin(lt, .9, 1.3)) * (k > .9)
    val = p['N'] if k > .99 and lt > 1.3 else val
    ang = math.pi + math.pi * val / 3000
    dr.line((cx, cy, cx + (R - 40) * math.cos(ang), cy + (R - 40) * math.sin(ang)), fill=(255, 60, 60, int(255 * a)), width=12)
    dr.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(255, 255, 255, int(255 * a)))
    ctext(dr, (cx, cy + 75), f'{fa(val)} نیوتن', 72, (255, 255, 255, int(255 * a)), stroke=3)

def style_bar(ov, dr, i, lt):     # vertical power bar in kilograms
    p = PUNCHES[i]; x0, y0, x1, y1 = 120, 300, 230, 1100
    a = eout(lin(lt, 0, .3)); fill = eout(lin(lt, .15, 1.0)) * p['kg'] / 250
    rrect(dr, (x0 - 14, y0 - 14, x1 + 14, y1 + 14), 30, (8, 12, 26, int(200 * a)), (255, 255, 255, int(120 * a)), 3)
    n = 20
    for k in range(n):
        if k / n >= fill: break
        yy = y1 - (k + 1) * (y1 - y0) / n
        c = (int(60 + 195 * k / n), int(230 - 170 * k / n), 80, int(255 * a))
        rrect(dr, (x0 + 8, yy + 4, x1 - 8, yy + (y1 - y0) / n - 4), 8, c)
    for k, lab in enumerate(['۵۰', '۱۰۰', '۱۵۰', '۲۰۰', '۲۵۰']):
        yy = y1 - (k + 1) * (y1 - y0) / 5
        ctext(dr, (x1 + 60, yy), lab, 30, (255, 255, 255, int(180 * a)))
    s = eback(lin(lt, .7, 1.1))
    if s > 0:
        big = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
        ctext(bd, (450, 120), f'{fa(p["kg"])} کیلوگرم', 110, YEL + (255,), stroke=6)
        ctext(bd, (450, 245), 'معادل وزنی که روی هدف می‌کوبه', 40, WHITE + (255,), stroke=3)
        big = big.resize((max(1, int(900 * s)), max(1, int(300 * s))))
        ov.alpha_composite(big, (int(620 - big.width / 2), int(560 - big.height / 2)))

def style_speed(ov, dr, i, lt):   # speed in km/h with speed lines
    p = PUNCHES[i]; a = eout(lin(lt, 0, .3)); fx, fy = fist_xy(i, 1 + .12 * eout(lin(lt, 0, FREEZE)))
    rng = np.random.default_rng(7)
    for k in range(26):
        yy = fy + rng.uniform(-180, 180); L = rng.uniform(200, 520); off = ((lt * 2600 + rng.uniform(0, 900)) % 1400) - 200
        x2 = fx - 80 - off; dr.line((x2 - L, yy, x2, yy), fill=(255, 255, 255, int(150 * a * rng.uniform(.4, 1))), width=int(rng.uniform(3, 8)))
    k = eout(lin(lt, .15, .9)); v = p['kmh'] * k
    s = eback(lin(lt, .1, .5))
    if s > 0:
        big = Image.new('RGBA', (1000, 360), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
        bd.text((500, 170), f'{fa(v)}', font=font(220), fill=CYAN + (255,), anchor='mm', stroke_width=8, stroke_fill=(0, 20, 40))
        ctext(bd, (500, 315), 'کیلومتر بر ساعت — سرعت مشت', 46, WHITE + (255,), stroke=3)
        big = big.resize((max(1, int(1000 * s)), max(1, int(360 * s))))
        ov.alpha_composite(glow_layer(big, 14), (int(540 - big.width / 2), int(470 - big.height / 2)))

def style_energy(ov, dr, i, lt):  # energy + strongest stamp
    p = PUNCHES[i]; a = eout(lin(lt, 0, .3))
    rrect(dr, (90, 300, 990, 640), 50, (8, 12, 26, int(200 * a)), (255, 80, 80, int(200 * a)), 4)
    ctext(dr, (540, 370), 'انرژی ضربه', 50, (255, 255, 255, int(230 * a)))
    k = eout(lin(lt, .15, .9))
    ctext(dr, (540, 480), f'{fa(p["J"] * k)} ژول', 120, (255, 90, 90, int(255 * a)), stroke=5)
    for b in range(5):
        on = lin(lt, .3 + b * .1, .4 + b * .1)
        rrect(dr, (300 + b * 100, 565, 380 + b * 100, 605), 10, (255, 200 - b * 30, 60, int(255 * a * on)) if on > 0 else (60, 60, 80, int(200 * a)))
    if i == STRONG:
        s = eback(lin(lt, .8, 1.15))
        if s > 0:
            st = Image.new('RGBA', (760, 220), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((10, 10, 750, 210), 30, outline=(255, 60, 60, 255), width=12)
            ctext(sd, (380, 112), 'قوی‌ترین مشت!', 110, (255, 60, 60, 255))
            st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
            st = st.resize((max(1, int(st.width * s)), max(1, int(st.height * s))))
            ov.alpha_composite(st, (int(540 - st.width / 2), int(1090 - st.height / 2)))

STYLES = [style_gauge, style_bar, style_speed, style_energy]

def impact(ov, dr, i, lt, zoom):
    fx, fy = fist_xy(i, zoom)
    for k in range(3):
        r = eout(lin(lt, k * .08, .5 + k * .08)); al = 1 - r
        if 0 < r < 1:
            R = 60 + 320 * r; dr.ellipse((fx - R, fy - R, fx + R, fy + R), outline=(255, 230, 120, int(230 * al)), width=int(14 * al) + 2)
    rng = np.random.default_rng(i + 3)
    for k in range(18):
        ang = rng.uniform(0, 2 * math.pi); r = eout(lin(lt, 0, .45)) * rng.uniform(120, 340); al = 1 - lin(lt, .2, .6)
        if al > 0:
            x2, y2 = fx + r * math.cos(ang), fy + r * math.sin(ang)
            dr.line((x2 - 30 * math.cos(ang), y2 - 30 * math.sin(ang), x2, y2), fill=(255, 255, 220, int(255 * al)), width=6)

def header(dr, t, kind, idx):
    # intro title, then a small counter
    a = eout(lin(t, .1, .5)) * (1 - lin(t, 1.3, 1.6))
    if a > 0:
        rrect(dr, (70, 230, 1010, 470), 50, (8, 12, 26, int(200 * a)))
        ctext(dr, (540, 310), 'قدرت هر مشتش چقدره؟', 80, (255, 255, 255, int(255 * a)))
        ctext(dr, (540, 405), 'با تحلیل سرعت حرکت توی ویدیو', 42, YEL + (int(255 * a),))
    if kind == 'freeze':
        ctext(dr, (540, 175), f'مشت {fa(idx + 1)} از ۴ — {PUNCHES[idx]["name"]}', 50, (255, 255, 255, 255), stroke=4)

def summary(ov, dr, lt):
    a = eout(lin(lt, 0, .5))
    rrect(dr, (60, 330, 1020, 1560), 60, (8, 12, 26, int(225 * a)), (255, 255, 255, int(80 * a)), 3)
    ctext(dr, (540, 430), 'کارنامه‌ی مشت‌ها', 76, (255, 255, 255, int(255 * a)))
    cols = [960, 620, 470, 330, 180]; heads = ['مشت', 'نیرو (N)', 'کیلوگرم', 'km/h', 'ژول']
    for c, h in zip(cols, heads): ctext(dr, (c, 540), h, 36, YEL + (int(255 * a),), anchor='rm' if c == 960 else 'mm')
    for i, p in enumerate(PUNCHES):
        r = eout(lin(lt, .3 + i * .15, .6 + i * .15)); y = 640 + i * 150
        if r <= 0: continue
        hl = i == STRONG
        rrect(dr, (100, y - 58, 980, y + 58), 30, ((255, 60, 60, int(90 * r)) if hl else (255, 255, 255, int(25 * r))))
        vals = [f'{fa(i + 1)}. {p["name"]}', fa(p['N']), fa(p['kg']), fa(p['kmh']), fa(p['J'])]
        for c, v in zip(cols, vals): ctext(dr, (c + (1 - r) * 80, y), v, 38 if c == 960 else 46, (255, 255, 255, int(255 * r)), anchor='rm' if c == 960 else 'mm')
    r = lin(lt, 1.3, 1.8)
    if r > 0:
        ctext(dr, (540, 1300), f'میانگین: {fa(sum(p["N"] for p in PUNCHES) / 4)} نیوتن', 56, (255, 255, 255, int(255 * r)))
        ctext(dr, (540, 1400), 'تو چند نیوتن می‌زنی؟ تو کامنت بگو!', 48, YEL + (int(255 * r),))
    ctext(dr, (540, 1500), 'اعداد تخمینی‌اند (جرم مؤثر دست × سرعت ÷ زمان برخورد)', 28, (200, 200, 210, int(200 * a)))

def render_frame(n):
    s, kind, idx, lt = frames[n]; t = n / FPS
    img = src_frame(s)
    zoom = 1.0; cx, cy = W / 2, H / 2
    if kind == 'freeze':
        zoom = 1 + .12 * eout(lin(lt, 0, FREEZE))
    elif kind == 'summary':
        zoom = 1.05
    big = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    big = cv2.addWeighted(big, 1.4, cv2.GaussianBlur(big, (0, 0), 2.2), -0.4, 0)
    if kind == 'freeze':
        fx, fy = fist_xy(idx)
        shake = (1 - lin(lt, 0, .35)) * 14
        M = np.float32([[zoom, 0, (1 - zoom) * fx + shake * math.sin(lt * 90)], [0, zoom, (1 - zoom) * fy + shake * math.cos(lt * 77)]])
        big = cv2.warpAffine(big, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        big = (big * (1 - .25 * lin(lt, 0, .3))).astype(np.uint8)
    elif kind == 'summary':
        big = cv2.GaussianBlur(big, (0, 0), 1 + 14 * lin(lt, 0, .5)); big = (big * (1 - .35 * lin(lt, 0, .5))).astype(np.uint8)
    base = Image.fromarray(cv2.cvtColor(big, cv2.COLOR_BGR2RGB)).convert('RGBA')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    if kind == 'play' and idx < 1:  # slow-motion label
        ctext(dr, (540, 1760), 'اسلوموشن ×۴' if idx == .25 else 'اسلوموشن ×۲', 40, (255, 255, 255, 220), stroke=3)
    if kind == 'freeze':
        impact(ov, dr, idx, lt, zoom)
        STYLES[idx](ov, dr, idx, lt)
        chips(dr, idx, lt)
    header(dr, t, kind, idx)
    if kind == 'summary':
        summary(ov, dr, lt)
    out = Image.alpha_composite(base, ov).convert('RGB')
    return np.asarray(out)

def build_audio(path):
    SR = 48000; N = int(DUR * SR) + SR; mix = np.zeros(N)
    def load(f):
        d = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
        return np.frombuffer(d, np.float32).astype(float)
    def place(x, t, g=1.0):
        i = int(t * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
    # original wind sound, slowed segments keep their source audio at 1x only
    org = load(os.path.join(HERE, 'src/mountain.mov'))
    pos = 0
    for (s, kind, idx, lt) in frames:
        i = int(s * SR); j = int(pos * SR); seg = org[i:i + SR // FPS]
        if kind == 'play' and idx >= 1: mix[j:j + len(seg)] += seg * .5
        else: mix[j:j + len(seg)] += seg * .15
        pos += 1 / FPS
    hit, whoosh, tick, ding, card = (load(f'{SFX}/{n}_a.mp3') for n in ('hit', 'whoosh', 'tick', 'ding', 'card'))
    place(card, 0.1, .7)
    for i in range(4):
        t0 = t_marks[i]
        place(whoosh, max(0, t0 - .5), .6); place(hit, t0, 1.0)
        for k in range(4): place(tick, t0 + .55 + k * .08, .35)
        if i == STRONG: place(ding, t0 + .8, .7)
    place(whoosh, t_marks['summary'], .6)
    for i in range(4): place(card, t_marks['summary'] + .3 + i * .15, .4)
    place(ding, t_marks['summary'] + 1.3, .6)
    # low pulse under the freezes
    tt = np.arange(N) / SR
    for i in range(4):
        t0 = t_marks[i]; env = np.clip((tt - t0) / .05, 0, 1) * np.exp(-np.clip(tt - t0, 0, None) * 3) * (tt >= t0)
        mix += .35 * env * np.sin(2 * np.pi * 48 * tt)
    mix = mix[:int(DUR * SR)]
    mix *= .89 / max(1e-6, np.abs(mix).max())
    fo = int(.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
    (mix * 32767).astype(np.int16).tofile(path + '.raw')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', path + '.raw', path], check=True)
    os.remove(path + '.raw')

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    if '--still' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]
        for t in ts:
            Image.fromarray(render_frame(min(len(frames) - 1, int(t * FPS)))).save(os.path.join(HERE, f'out/still_{t:05.2f}.png'))
        print('dur', DUR, 'marks', t_marks); sys.exit()
    wav = os.path.join(HERE, 'out/mix.wav'); build_audio(wav)
    out = os.path.join(HERE, 'out/punch_power.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                           '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(len(frames)):
        ff.stdin.write(render_frame(n).tobytes())
    ff.stdin.close(); ff.wait(); print('done', out, DUR)
