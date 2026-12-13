"""«تهران؛ ساعت ۲۵» قسمت ۱ — short (~2:50) from the 15 stills, made "alive":
depth parallax (Depth-Anything maps in depth/), slow camera, dust motes, falling leaves,
rain, lamp flicker, phone shake, metro sway, grain. Voices + SFX from ElevenLabs in audio/.
python3 render.py [--still t1,t2,...] [--workers 4] [--audio-only]
"""
import sys, os, subprocess, math, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, XF = 1920, 1080, 25, 0.6
FONT = os.path.join(HERE, '../../../blender/fonts/Vazirmatn-FD-ExtraBold.ttf')
U = 'img/user/'
# shot: img, dur, zoom z0->z1, centre c0->c1, parallax px, fx, lines [(voicefile, at, subtitle)]
SHOTS = [
 dict(img=U+'09.png', d=12, z=(1.0, 1.10), c=((.45, .5), (.55, .5)), par=22, fx=['leaves'], title=True),
 dict(img=U+'01.png', d=8, z=(1.0, 1.14), c=((.45, .5), (.38, .5)), par=14, fx=['dust'],
      lines=[('01_naz_wake', 3.4, 'هوم… وای! ساعت هفت و نیمه؟!')]),
 dict(img=U+'04.png', d=8, z=(1.06, 1.0), c=((.5, .45), (.5, .5)), par=16, fx=['dust']),
 dict(img=U+'02.png', d=6, z=(1.0, 1.12), c=((.5, .5), (.55, .45)), par=12, fx=['dust']),
 dict(img=U+'03.png', d=8, z=(1.0, 1.2), c=((.6, .5), (.62, .42)), par=10, fx=['dust'],
      lines=[('02_naz_rent', 1.2, 'اجاره؟ تا امروز؟! آخه از کجا بیارم…')]),
 dict(img=U+'05.png', d=7, z=(1.0, 1.1), c=((.5, .5), (.5, .45)), par=14, fx=['dust'],
      lines=[('03_mah_what', 1.0, 'چی شده مادر؟ باز صاحبخونه پیام داده؟')]),
 dict(img=U+'06.png', d=6, z=(1.12, 1.2), c=((.3, .45), (.32, .42)), par=12, fx=['dust'],
      lines=[('04_naz_yes', 0.8, 'آره مامان… اجاره رو می‌خواد.')]),
 dict(img=U+'07.png', d=7.5, z=(1.12, 1.22), c=((.66, .45), (.64, .42)), par=12, fx=['dust'],
      lines=[('05_mah_dont', 0.8, 'غصه نخور عزیزم. خدا بزرگه، یه کاریش می‌کنیم.')]),
 dict(img=U+'08.png', d=12, z=(1.0, 1.12), c=((.5, .5), (.5, .45)), par=24, fx=['leaves']),
 dict(img=U+'11.png', d=13, z=(1.0, 1.1), c=((.5, .5), (.52, .45)), par=16, fx=['sway']),
 dict(img='img/new_office.png', d=10, z=(1.0, 1.08), c=((.5, .5), (.5, .5)), par=18, fx=['dust'],
      lines=[('06_sara_where', 0.8, 'دختر کجایی تو؟! رئیس سه بار سراغتو گرفت!'),
             ('07_amir_calm', 5.4, 'نگران نباش. فایلا آماده‌ست.')]),
 dict(img='img/new_cafe.png', d=10, z=(1.0, 1.1), c=((.5, .5), (.45, .5)), par=16, fx=['dust'],
      lines=[('08_sara_arman', 2.5, 'یه چیزی بگم… قول بده عصبانی نشی… آرمان برگشته.')]),
 dict(img='img/new_cafe.png', d=9, z=(1.65, 1.8), c=((.2, .35), (.2, .33)), par=10, fx=[],
      lines=[('09_naz_arman', 0.6, 'آرمان؟… بعد از سه سال؟'),
             ('10_naz_bitter', 5.0, 'همونی که بدون یه کلمه گذاشت و رفت؟')]),
 dict(img=U+'10.png', d=13, z=(1.0, 1.12), c=((.5, .5), (.55, .45)), par=22, fx=['leaves']),
 dict(img='img/new_call.png', d=7, z=(1.0, 1.15), c=((.5, .5), (.48, .45)), par=12, fx=['flicker', 'ring'],
      lines=[('11_naz_allo', 5.0, 'الو؟')]),
 dict(img='img/new_arman.png', d=7.5, z=(1.0, 1.12), c=((.5, .5), (.48, .42)), par=14, fx=['rain', 'flicker'],
      lines=[('12_arm_back', 0.8, 'نازنین… منم. آرمان. برگشتم تهران.')]),
 dict(img='img/new_call.png', d=6, z=(1.55, 1.7), c=((.47, .42), (.47, .4)), par=8, fx=['flicker'],
      lines=[('13_naz_angry', 0.6, 'تو؟… چطور جرأت می‌کنی به من زنگ بزنی؟!')]),
 dict(img='img/new_arman.png', d=7.5, z=(1.5, 1.7), c=((.46, .38), (.46, .36)), par=8, fx=['rain', 'flicker'],
      lines=[('14_arm_truth', 0.6, 'اون چیزی که سه سال پیش بهت گفتم… دروغ بود. من خودم نرفتم.')]),
 dict(img='img/new_call.png', d=4.5, z=(2.0, 2.25), c=((.47, .36), (.47, .35)), par=6, fx=['flicker'],
      lines=[('15_naz_what', 0.8, 'یعنی چی…؟')]),
 dict(img=None, d=6, end=True),
]
t = 0
for s in SHOTS:
    s['t'] = t; t += s['d']
DUR = t
LIFT = {'img/new_arman.png': (0.55, 1.15), 'img/new_call.png': (0.8, 1.05)}  # gamma, gain (too dark)

_cache = {}
def load(path):
    if path not in _cache:
        im = np.asarray(Image.open(os.path.join(HERE, path)).convert('RGB'), np.float32) / 255
        if path in LIFT:
            g, k = LIFT[path]
            im = np.clip(im ** g * k, 0, 1)
        # cover 16:9 at 1.15x output so zoom/parallax never runs out of pixels
        sh, sw = im.shape[:2]
        sc = max(W / sw, H / sh) * 1.15
        im = cv2.resize(im, (round(sw * sc), round(sh * sc)), interpolation=cv2.INTER_CUBIC)
        dp = np.asarray(Image.open(os.path.join(HERE, 'depth', os.path.basename(path))).convert('L'), np.float32) / 255
        dp = cv2.GaussianBlur(cv2.resize(dp, (im.shape[1], im.shape[0])), (0, 0), 6)
        _cache[path] = (im, dp)
    return _cache[path]

def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)

def shot_frame(s, lt):
    im, dp = load(s['img'])
    sh, sw = im.shape[:2]
    p = ease((lt + XF / 2) / (s['d'] + XF))
    z = s['z'][0] + (s['z'][1] - s['z'][0]) * p
    (x0, y0), (x1, y1) = s['c']
    cx, cy = (x0 + (x1 - x0) * p) * sw, (y0 + (y1 - y0) * p) * sh
    k = 1 / z  # output px -> source px (source is already 1.15x cover)
    hw, hh = W / 2 * k, H / 2 * k
    cx = min(max(cx, hw + 30), sw - hw - 30); cy = min(max(cy, hh + 30), sh - hh - 30)
    ox, oy = 0.0, 0.0
    if 'sway' in s['fx']:
        ox = 6 * math.sin(lt * 1.7); oy = 4 * math.sin(lt * 3.1 + 1)
    if 'ring' in s['fx'] and 0.3 < lt < 4.8:
        ox += 3 * math.sin(lt * 90); oy += 2 * math.sin(lt * 77)
    mx = cx + (GX - W / 2 + ox) * k
    my = cy + (GY - H / 2 + oy) * k
    d = cv2.remap(dp, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ph = (p * 2 - 1)
    par = s['par'] * k
    mx = mx - (d - 0.5) * par * ph * 2
    my = my - (d - 0.5) * par * 0.25 * math.sin(lt * 0.6)
    out = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return fx(s, lt, out)

def rng_for(s):
    return np.random.default_rng(zlib.crc32((s['img'] + str(s['t'])).encode()))

def fx(s, lt, out):
    f = s['fx']
    r = rng_for(s)
    if 'dust' in f:
        n = 70
        px, py = r.random(n) * W, r.random(n) * H
        sp, ph, sz = 6 + r.random(n) * 14, r.random(n) * 6.28, 1.2 + r.random(n) * 2.5
        lay = np.zeros((H, W), np.float32)
        for i in range(n):
            x = (px[i] + 9 * math.sin(lt * 0.5 + ph[i])) % W
            y = (py[i] - sp[i] * lt) % H
            a = 0.35 + 0.35 * math.sin(lt * 1.3 + ph[i])
            cv2.circle(lay, (int(x), int(y)), int(sz[i]), a, -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 1.6)[..., None]
        out = out + lay * np.array([1.0, 0.85, 0.6], np.float32) * 0.55
    if 'leaves' in f:
        n = 14
        px, sp, ph = r.random(n) * W * 1.2, 50 + r.random(n) * 70, r.random(n) * 6.28
        off, sz = r.random(n) * H, 7 + r.random(n) * 9
        cols = [(0.93, 0.62, 0.15), (0.85, 0.42, 0.1), (0.95, 0.78, 0.25), (0.7, 0.3, 0.08)]
        lay = out.copy()
        for i in range(n):
            y = (off[i] + sp[i] * lt) % (H + 60) - 30
            x = px[i] - 0.15 * W + 40 * math.sin(lt * 1.2 + ph[i]) - 25 * lt
            ang = (lt * 90 + ph[i] * 57) % 360
            sq = abs(math.sin(lt * 2 + ph[i]))
            cv2.ellipse(lay, (int(x) % W, int(y)), (int(sz[i]), max(2, int(sz[i] * 0.45 * (0.4 + sq)))),
                        ang, 0, 360, cols[i % 4], -1, cv2.LINE_AA)
        out = out * 0.1 + lay * 0.9
    if 'rain' in f:
        n = 420
        px, py, sp = r.random(n) * W * 1.1, r.random(n) * H, 900 + r.random(n) * 500
        lay = np.zeros((H, W), np.float32)
        for i in range(n):
            y = (py[i] + sp[i] * lt) % (H + 80) - 40
            x = (px[i] - 0.12 * (py[i] + sp[i] * lt)) % (W * 1.1)
            cv2.line(lay, (int(x), int(y)), (int(x - 5), int(y + 34)), 0.5, 1, cv2.LINE_AA)
        out = out + cv2.GaussianBlur(lay, (0, 0), 0.7)[..., None] * np.array([0.7, 0.8, 0.95], np.float32) * 0.45
    if 'flicker' in f:
        fl = 1 + 0.025 * math.sin(lt * 7.3) + 0.02 * math.sin(lt * 13.1 + 2) + 0.015 * math.sin(lt * 23.7)
        out = out * fl
    return out

_vig = None
def vignette():
    global _vig
    if _vig is None:
        d = np.sqrt(((GX - W / 2) / (W / 2)) ** 2 + ((GY - H / 2) / (H / 2)) ** 2)
        _vig = (1 - 0.35 * np.clip(d - 0.5, 0, 1) ** 1.4)[..., None].astype(np.float32)
    return _vig

_font = {}
def font(sz):
    if sz not in _font:
        _font[sz] = ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
    return _font[sz]

def text_rgba(items):
    """items: [(text, size, y_centre, (r,g,b), alpha)] -> premultiplied float layer + alpha"""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    for txt, sz, y, col, a in items:
        if a <= 0: continue
        f = font(sz)
        bb = dr.textbbox((0, 0), txt, font=f, direction='rtl', language='fa')
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        yy = y - (bb[3] + bb[1]) / 2
        A = int(255 * a)
        for dx, dy in ((3, 3), (2, 2), (0, 3), (3, 0)):
            dr.text((x + dx, yy + dy), txt, font=f, fill=(0, 0, 0, int(A * 0.7)), direction='rtl', language='fa')
        dr.text((x, yy), txt, font=f, fill=(*col, A), direction='rtl', language='fa',
                stroke_width=max(2, sz // 22), stroke_fill=(0, 0, 0, int(A * 0.8)))
    arr = np.asarray(lay, np.float32) / 255
    return arr[..., :3], arr[..., 3:]

def fade_in_out(t, a, b, f=0.5):
    return max(0, min(1, (t - a) / f, (b - t) / f))

def overlays(t):
    items = []
    s0 = SHOTS[0]
    items.append(('تهران؛ ساعت ۲۵', 120, H * 0.42, (255, 255, 255), fade_in_out(t, 1.5, 9.5, 0.8)))
    items.append(('قسمت ۱ — ساعت ۷:۳۰', 58, H * 0.56, (255, 214, 140), fade_in_out(t, 2.6, 9.5, 0.8)))
    for s in SHOTS:
        for fn, at, sub in s.get('lines', []):
            a = s['t'] + at
            b = a + VOICE_LEN.get(fn, 3) + 0.4
            al = fade_in_out(t, a - 0.1, b, 0.2)
            if al > 0:
                items.append((sub, 50, H - 95, (255, 255, 255), al))
    e = SHOTS[-1]
    items.append(('ادامه دارد…', 84, H * 0.5, (255, 255, 255), fade_in_out(t, e['t'] + 0.8, DUR - 0.3, 0.7)))
    return [i for i in items if i[4] > 0]

def dur_of(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', p]).decode())
VOICE_LEN = {os.path.basename(p)[:-4]: dur_of(os.path.join(HERE, 'audio/voice', p))
             for p in os.listdir(os.path.join(HERE, 'audio/voice'))}

_grain = None
def frame(t):
    global _grain
    if _grain is None:
        _grain = np.random.default_rng(1).normal(0, 1, (4, H // 2, W // 2)).astype(np.float32)
    out = np.zeros((H, W, 3), np.float32)
    wsum = 0
    for i, s in enumerate(SHOTS):
        a, b = s['t'] - XF / 2, s['t'] + s['d'] + XF / 2
        if not (a <= t < b) or s.get('end'):
            continue
        w = min(1, (t - a) / XF, (b - t) / XF) if 0 < i else min(1, (b - t) / XF)
        if i == 0: w = min(w, t / 1.2)  # fade from black
        if i == len(SHOTS) - 2: w = min(w, (b - t) / XF)
        out += shot_frame(s, t - s['t']) * w
        wsum += w
    out *= vignette()
    g = cv2.resize(_grain[int(t * FPS) % 4], (W, H), interpolation=cv2.INTER_NEAREST)
    out += g[..., None] * 0.018
    items = overlays(t)
    if items:
        rgb, al = text_rgba(items)
        out = out * (1 - al) + rgb * al
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def render_part(args):
    k, f0, f1 = args
    path = os.path.join(HERE, f'out/part{k:02d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                          '-crf', '20', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for n in range(f0, f1):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
    return path

# ---------------- audio ----------------
SR = 48000
def load_audio(p):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def place(mix, clip, at, gain=1.0, fin=0.0, fout=0.0, length=None):
    if length is not None:
        clip = clip[:int(length * SR)]
    clip = clip * gain
    n = len(clip)
    if fin: clip[:int(fin * SR)] *= np.linspace(0, 1, int(fin * SR))[:, None]
    if fout: clip[n - int(fout * SR):] *= np.linspace(1, 0, int(fout * SR))[:, None]
    i = int(at * SR)
    j = min(len(mix), i + n)
    mix[i:j] += clip[:j - i]

def amb(mix, name, a, b, gain):
    c = load_audio(os.path.join(HERE, 'audio/sfx', name + '.mp3'))
    t = a
    while t < b:
        L = min(len(c) / SR, b - t)
        place(mix, c, t, gain, fin=1.0, fout=1.0, length=L)
        t += L - 1.0
        if L < len(c) / SR: break

def pad(mix, a, b, gain):
    t = np.arange(int((b - a) * SR)) / SR
    env = np.minimum(1, np.minimum(t / 4, (b - a - t) / 3))
    sig = sum(np.sin(2 * np.pi * f * t + i) * w for i, (f, w) in
              enumerate([(55, 1), (82.4, .6), (110, .5), (130.8, .35), (164.8, .2)]))
    sig *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)) * env * gain
    place(mix, np.stack([sig, np.roll(sig, 400)], 1).astype(np.float32), a)

def build_audio():
    mix = np.zeros((int((DUR + 1) * SR), 2), np.float32)
    T = [s['t'] for s in SHOTS]
    sfx = lambda n: load_audio(os.path.join(HERE, 'audio/sfx', n + '.mp3'))
    amb(mix, 'street', 0, T[1] + 0.5, 0.55)
    amb(mix, 'kitchen', T[1] - 0.3, T[5], 0.12)          # quiet morning room tone
    amb(mix, 'kitchen', T[5] - 0.5, T[8] + 0.5, 0.45)
    place(mix, sfx('alarm'), T[1] + 0.2, 0.55, fout=0.8, length=4.0)
    place(mix, sfx('message'), T[3] + 0.8, 0.8)
    amb(mix, 'street', T[8] - 0.5, T[9] + 0.6, 0.6)
    amb(mix, 'metro', T[9] - 0.5, T[10] + 0.5, 0.6)
    amb(mix, 'office', T[10] - 0.4, T[11] + 0.4, 0.35)
    amb(mix, 'cafe', T[11] - 0.4, T[13] + 0.5, 0.35)
    amb(mix, 'street', T[13] - 0.5, T[14] + 0.4, 0.4)
    amb(mix, 'rain_city', T[13] + 5, T[14] + 0.5, 0.25)
    amb(mix, 'rain_city', T[14] - 0.2, DUR - 4, 0.22)    # night rain under the call (indoor = soft)
    place(mix, sfx('ring'), T[14] + 0.3, 0.75, fout=0.4, length=4.6)
    for k in (15, 17):                                    # Arman outside in the rain: louder
        amb(mix, 'rain_city', T[k] - 0.2, T[k] + SHOTS[k]['d'] + 0.2, 0.35)
    pad(mix, T[11] + 2, T[13] - 1, 0.035)
    pad(mix, T[14] + 4.5, DUR - 0.5, 0.05)
    place(mix, sfx('hit'), T[18] + 3.4, 0.9)
    for s in SHOTS:
        for fn, at, _ in s.get('lines', []):
            place(mix, load_audio(os.path.join(HERE, 'audio/voice', fn + '.mp3')), s['t'] + at, 1.0)
    pk = np.abs(mix).max()
    mix *= 0.89 / pk
    mix = mix[:int(DUR * SR)]
    mix[-int(2 * SR):] *= np.linspace(1, 0, int(2 * SR))[:, None]
    path = os.path.join(HERE, 'out/mix.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    '-c:a', 'pcm_s16le', path], input=mix.tobytes(), check=True)
    return path

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    a = sys.argv[1:]
    if '--still' in a:
        for x in a[a.index('--still') + 1].split(','):
            Image.fromarray(frame(float(x))).save(os.path.join(HERE, f'out/still_{float(x):06.1f}.jpg'), quality=88)
        sys.exit()
    wav = build_audio()
    if '--audio-only' in a: sys.exit()
    nw = int(a[a.index('--workers') + 1]) if '--workers' in a else 4
    N = int(DUR * FPS)
    chunks = [(k, N * k // nw, N * (k + 1) // nw) for k in range(nw)]
    with Pool(nw) as pool:
        parts = pool.map(render_part, chunks)
    lst = os.path.join(HERE, 'out/parts.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    final = os.path.join(HERE, 'out/tehran25_ep01.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', final], check=True)
    print(final, DUR)
