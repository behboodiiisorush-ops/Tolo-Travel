"""«تهران؛ ساعت ۲۵» قسمت ۱ — vertical Short (1080x1920) in the narrated style the user asked for:
energetic narrator (ElevenLabs «Irani», audio/narr) + short character lines (audio/voice),
word-by-word highlighted captions, clock badge, hook first, two interactive questions at the end.
Same "alive" look as render.py: depth parallax, dust, leaves, rain, flicker, phone shake, metro sway.
python3 render_short.py [--still t1,t2,...] [--workers 4] [--audio-only]
"""
import sys, os, subprocess, math, json, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, XF = 1080, 1920, 25, 0.35
FONT = os.path.join(HERE, '../../../blender/fonts/Vazirmatn-FD-ExtraBold.ttf')
U = 'img/user/'
NW = json.load(open(os.path.join(HERE, 'audio/girl/words.json')))   # one narrator: «Rashnow», energetic young woman
LIFT = {'img/new_arman.png': (0.55, 1.15), 'img/new_call.png': (0.8, 1.05)}
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')

def dur_of(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', p]).decode())

def apath(name):
    return os.path.join(HERE, 'audio/girl', name + '.mp3')

# ---------------- timeline ----------------
SHOTS, SAYS, SFX, BADGE, CARDS = [], [], [], [], []
T = 0.0
def shot(img, x=(.5, .5), y=(.5, .5), z=(1.0, 1.08), par=14, fx=(), at=None):
    t = T if at is None else at
    SHOTS.append(dict(img=img, t=t, x=x, y=y, z=z, par=par, fx=list(fx)))
def say(name, pre=0.15, post=0.1, upto=None):
    """place a line at T+pre; upto = index of last word to keep (cuts the audio after it)"""
    global T
    t0 = T + pre
    words = NW[name]
    if upto is not None:
        words = words[:upto + 1]
        d = words[-1][2] + 0.25
    else:
        d = dur_of(apath(name))
    SAYS.append(dict(name=name, t=t0, d=d, words=[(w, t0 + a, t0 + b) for w, a, b in words]))
    T = t0 + d + post
    return t0
def word_t(name, i):
    s = [x for x in SAYS if x['name'] == name][-1]
    return s['words'][i][1]
def gap(s):
    global T
    T += s
def sfx(name, at, gain=0.8, length=None, fout=0.3):
    SFX.append((name, at, gain, length, fout))
def badge(clock):
    BADGE.append((T, clock))

A, C = 'img/new_arman.png', 'img/new_call.png'
OF, CF = 'img/new_office.png', 'img/new_cafe.png'
def at(name, i):  # absolute time of word i of the line just placed
    return word_t(name, i) - 0.08
# 1 hook
shot(A, x=(.46, .46), y=(.5, .42), z=(1.0, 1.15), par=10, fx=['rain', 'flicker'])
say('g01', pre=0.25, post=0.3)
sfx('hit', at('g01', 12), 0.7)
HOOK_END = T
TITLE = (-9, -9)
# 3 alarm
badge('07:30')
shot(U + '01.png', x=(.22, .42), z=(1.0, 1.08), fx=['dust'])
sfx('alarm', T, 0.45, 4.0, 0.8)
say('g03', pre=0.25, post=0.2)
# 4 stretch -> phone buzz
shot(U + '04.png', x=(.52, .55), y=(.5, .45), z=(1.04, 1.12), fx=['dust'])
say('g04', pre=0.1, post=0.2)
tc = at('g04', 12)
shot(U + '02.png', x=(.5, .58), z=(1.0, 1.1), fx=['dust'], at=tc)
sfx('message', tc + 0.1, 0.8)
# 5 phone screen
shot(U + '03.png', x=(.58, .62), y=(.5, .45), z=(1.0, 1.12), par=8, fx=['dust'])
say('g05', pre=0.15, post=0.15)
# 6 kitchen
badge('07:45')
shot(U + '05.png', x=(.24, .7), z=(1.0, 1.04), fx=['dust'])
say('g06', pre=0.15, post=0.1)
shot(U + '07.png', x=(.68, .45), z=(1.04, 1.0), fx=['dust'])
say('g08', pre=0.1, post=0.2)
# 7 street + metro
badge('08:10')
shot(U + '08.png', x=(.42, .5), z=(1.0, 1.1), par=20, fx=['leaves'])
say('g09', pre=0.15, post=0.15)
shot(U + '11.png', x=(.45, .5), y=(.5, .45), z=(1.0, 1.08), fx=['sway'])
say('g10', pre=0.15, post=0.2)
# 8 office
badge('09:05')
shot(OF, x=(.55, .45), z=(1.0, 1.04), fx=['dust'])
say('g11', pre=0.15, post=0.15)
shot(OF, x=(.3, .3), y=(.5, .45), z=(1.08, 1.16), fx=['dust'], at=at('g11', 6))
shot(OF, x=(.84, .84), y=(.5, .45), z=(1.05, 1.12), fx=['dust'])
say('g12', pre=0.05, post=0.2, upto=8)
# 9 cafe
badge('17:40')
shot(CF, x=(.4, .55), z=(1.0, 1.05), fx=['dust'])
say('g13', pre=0.15, post=0.15)
shot(CF, x=(.64, .64), y=(.45, .42), z=(1.12, 1.22), par=8, at=at('g13', 12))
shot(CF, x=(.2, .2), y=(.45, .4), z=(1.1, 1.22), par=8)
say('g14', pre=0.1, post=0.15)
# 10 sunset
badge('19:10')
shot(U + '10.png', x=(.3, .6), z=(1.0, 1.06), par=18, fx=['leaves'])
say('g15', pre=0.15, post=0.15)
# 11 the call
badge('23:00')
shot(C, x=(.48, .48), y=(.5, .45), z=(1.0, 1.1), fx=['flicker', 'ring'])
RING = (T, T + 4.6)
sfx('ring', T + 0.1, 0.55, 4.8, 0.5)
say('g16', pre=0.2, post=0.2)
shot(A, x=(.46, .46), y=(.5, .45), z=(1.0, 1.1), fx=['rain', 'flicker'])
say('g17', pre=0.15, post=0.2)
shot(C, x=(.47, .47), y=(.45, .42), z=(1.25, 1.35), par=8, fx=['flicker'])
say('g18', pre=0.1, post=0.2)
shot(A, x=(.46, .46), y=(.42, .38), z=(1.3, 1.45), par=8, fx=['rain', 'flicker'])
say('g19', pre=0.1, post=0.2)
shot(C, x=(.47, .47), y=(.38, .36), z=(1.55, 1.7), par=6, fx=['flicker'])
sfx('hit', T + 0.05, 0.9)
say('g20', pre=0.15, post=0.2)
# 12 the question (user's three options)
shot(C, x=(.47, .47), y=(.45, .45), z=(1.1, 1.15), par=4, fx=['dim'])
q0 = say('g21', pre=0.2, post=0.2)
CARDS.append(dict(t0=at('g21', 3), t1=T + 0.3, q='نازنین چیکار کنه؟',
                  o=['بیخیال بشه: «برام مهم نیست!»', 'بره پیش آرمان ببینه داستان چیه', 'کلاً آرمانو بلاک کنه'],
                  ot=[at('g21', 6), at('g21', 16), at('g21', 24)]))
TARGET = 179.0   # 2:59 — must stay under the Shorts limit
END = (T, TARGET)
assert TARGET - T >= 1.5, T
T = TARGET
DUR = T
def st(name):
    return [x for x in SAYS if x['name'] == name][-1]['t']
# ---- motion graphics on top of the pictures (kind, t0, t1, params) ----
MG = [
    ('alarm', st('g03') - 0.4, at('g03', 10), {}),
    ('tag', at('g03', 10), st('g04') + 2.0, dict(text='نازنین', sub='۲۵ ساله', x=540, y=620, col=(255, 120, 170))),
    ('notif', tc + 0.05, tc + 3.2, dict(i=0, title='صاحبخونه', body='اجاره رو یادت نره!')),
    ('notif', tc + 0.55, tc + 3.2, dict(i=1, title='سارا', body='باز دیر نکنیا!')),
    ('stamp', at('g05', 3), at('g05', 8), dict(text='مهلت: امروز!', x=540, y=640, ang=-12, col=(225, 40, 40))),
    ('stamp', at('g05', 14), at('g05', 17), dict(text='جلسه داریم!', x=540, y=640, ang=9, col=(255, 170, 0))),
    ('tag', at('g06', 4), st('g08') - 0.1, dict(text='مامان مهناز', sub='۵۰ ساله', x=540, y=560, col=(120, 200, 255))),
    ('burst', at('g09', 6), at('g09', 6) + 1.0, dict(text='بوق!', x=300, y=560, ang=-10)),
    ('route', at('g09', 10) - 0.3, st('g10') - 0.1, {}),
    ('metro', st('g10') + 0.2, st('g11') - 0.2, dict(t_next=at('g10', 12))),
    ('tag', at('g11', 6), st('g12') - 0.1, dict(text='سارا', sub='۲۶ ساله — بهترین دوست', x=540, y=560, col=(255, 190, 60))),
    ('burst', at('g11', 8), at('g11', 8) + 1.0, dict(text='ویـــژ!', x=780, y=820, ang=8)),
    ('tag', st('g12') + 0.6, st('g13') - 0.2, dict(text='امیر', sub='۲۸ ساله — همیشه آروم', x=540, y=560, col=(120, 230, 160))),
    ('arman', st('g14') - 0.05, at('g14', 14) + 0.6, dict(t_years=at('g14', 3))),
    ('think', at('g15', 7), st('g15') + 7.0, {}),
    ('call', st('g16') - 0.1, at('g16', 9) + 0.6, dict(t_unknown=at('g16', 6))),
    # --- extra infographics so every picture moves ---
    ('bill', at('g01', 6), at('g01', 11), {}),
    ('ringicon', at('g01', 12), st('g01') + NW['g01'][-1][2] + 0.3, {}),
    ('meter', at('g04', 2), at('g04', 12), dict(label='شارژ صبحگاهی', a=0.05, b=1.0, col=(80, 220, 120), y=1100)),
    ('meter', at('g05', 18), st('g06') - 0.1, dict(label='موجودی حساب', a=0.6, b=0.03, col=(235, 60, 60), y=1100)),
    ('checklist', at('g08', 8), st('g09') - 0.1, dict(items=['چای داغ', 'نون و پنیر', 'بزن بیرون!'],
                                                      ts=[at('g08', 9), at('g08', 13), at('g08', 18)])),
    ('gauge', st('g09') + 0.1, at('g09', 10) - 0.35, dict(t_red=at('g09', 7))),
    ('missed', at('g11', 14), st('g12') - 0.1, {}),
    ('meter', at('g12', 4), st('g13') - 0.1, dict(label='آرامش امیر', a=0.2, b=1.0, col=(120, 230, 160), y=1100)),
    ('weather', st('g13'), at('g13', 12), {}),
    ('ecg', at('g13', 17), st('g14') + 0.4, dict(t_jump=at('g13', 18))),
    ('days', at('g14', 15), st('g15') - 0.1, {}),
    ('calltimer', st('g17'), st('g21') - 0.2, {}),
    ('meter', at('g18', 1), st('g19') - 0.1, dict(label='عصبانیت', a=0.3, b=1.0, col=(235, 60, 60), y=1100)),
    ('stamp', at('g19', 16), at('g19', 18) + 0.5, dict(text='دروغ!', x=540, y=1050, ang=-10, col=(225, 40, 40))),
    ('burst', at('g20', 2), st('g21') - 0.2, dict(text='کی؟!', x=540, y=1050, ang=6)),
]
for i, s in enumerate(SHOTS):
    s['d'] = (SHOTS[i + 1]['t'] if i + 1 < len(SHOTS) else DUR) - s['t']

# ---------------- picture ----------------
_cache = {}
def load(path):
    if path not in _cache:
        im = np.asarray(Image.open(os.path.join(HERE, path)).convert('RGB'), np.float32) / 255
        if path in LIFT:
            g, k = LIFT[path]
            im = np.clip(im ** g * k, 0, 1)
        dp = np.asarray(Image.open(os.path.join(HERE, 'depth', os.path.basename(path))).convert('L'), np.float32) / 255
        dp = cv2.GaussianBlur(cv2.resize(dp, (im.shape[1], im.shape[0])), (0, 0), 4)
        _cache[path] = ((im * 255).astype(np.uint8), dp)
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
    sc = max(W / sw, H / sh) * 1.1 * z            # output px per source px
    k = 1 / sc
    cx = (s['x'][0] + (s['x'][1] - s['x'][0]) * p) * sw
    cy = (s['y'][0] + (s['y'][1] - s['y'][0]) * p) * sh
    hw, hh = W / 2 * k, H / 2 * k
    cx = min(max(cx, hw + 8), sw - hw - 8); cy = min(max(cy, hh + 8), sh - hh - 8)
    ox = oy = 0.0
    if 'sway' in s['fx']:
        ox = 7 * math.sin(lt * 1.7); oy = 5 * math.sin(lt * 3.1 + 1)
    if 'ring' in s['fx'] and lt < RING[1] - s['t']:
        ox += 4 * math.sin(lt * 90); oy += 3 * math.sin(lt * 77)
    mx = cx + (GX - W / 2 + ox) * k
    my = cy + (GY - H / 2 + oy) * k
    d = cv2.remap(dp, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    par = s['par'] * k
    mx = mx - (d - 0.5) * par * (p * 2 - 1) * 2
    my = my - (d - 0.5) * par * 0.3 * math.sin(lt * 0.6)
    out = cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
    return fx(s, lt, out)

def fx(s, lt, out):
    f = s['fx']
    r = np.random.default_rng(zlib.crc32((s['img'] + str(round(s['t'], 2))).encode()))
    if 'dust' in f:
        n = 60
        px, py = r.random(n) * W, r.random(n) * H
        sp, ph, sz = 8 + r.random(n) * 16, r.random(n) * 6.28, 1.5 + r.random(n) * 3
        lay = np.zeros((H, W), np.float32)
        for i in range(n):
            x = (px[i] + 10 * math.sin(lt * 0.5 + ph[i])) % W
            y = (py[i] - sp[i] * lt) % H
            cv2.circle(lay, (int(x), int(y)), int(sz[i]), 0.35 + 0.35 * math.sin(lt * 1.3 + ph[i]), -1, cv2.LINE_AA)
        out = out + cv2.GaussianBlur(lay, (0, 0), 1.8)[..., None] * np.array([1.0, .85, .6], np.float32) * 0.5
    if 'leaves' in f:
        n = 12
        px, sp, ph = r.random(n) * W * 1.3, 70 + r.random(n) * 80, r.random(n) * 6.28
        off, sz = r.random(n) * H, 10 + r.random(n) * 12
        cols = [(.93, .62, .15), (.85, .42, .1), (.95, .78, .25), (.7, .3, .08)]
        lay = out.copy()
        for i in range(n):
            y = (off[i] + sp[i] * lt) % (H + 80) - 40
            x = px[i] - 0.15 * W + 45 * math.sin(lt * 1.2 + ph[i]) - 30 * lt
            sq = abs(math.sin(lt * 2 + ph[i]))
            cv2.ellipse(lay, (int(x) % W, int(y)), (int(sz[i]), max(3, int(sz[i] * .45 * (.4 + sq)))),
                        (lt * 90 + ph[i] * 57) % 360, 0, 360, cols[i % 4], -1, cv2.LINE_AA)
        out = out * 0.1 + lay * 0.9
    if 'rain' in f:
        n = 380
        px, py, sp = r.random(n) * W * 1.2, r.random(n) * H, 1300 + r.random(n) * 700
        lay = np.zeros((H, W), np.float32)
        for i in range(n):
            y = (py[i] + sp[i] * lt) % (H + 100) - 50
            x = (px[i] - 0.12 * (py[i] + sp[i] * lt)) % (W * 1.2)
            cv2.line(lay, (int(x), int(y)), (int(x - 6), int(y + 44)), 0.5, 1, cv2.LINE_AA)
        out = out + cv2.GaussianBlur(lay, (0, 0), .7)[..., None] * np.array([.7, .8, .95], np.float32) * 0.45
    if 'flicker' in f:
        out = out * (1 + .025 * math.sin(lt * 7.3) + .02 * math.sin(lt * 13.1 + 2) + .015 * math.sin(lt * 23.7))
    if 'dim' in f:
        out = cv2.GaussianBlur(out, (0, 0), 6) * 0.45
    return out

_vig = None
def vignette():
    global _vig
    if _vig is None:
        d = np.sqrt(((GX - W / 2) / (W / 2)) ** 2 + ((GY - H / 2) / (H / 2)) ** 2)
        _vig = (1 - 0.3 * np.clip(d - 0.6, 0, 1) ** 1.4)[..., None].astype(np.float32)
    return _vig

# ---------------- overlays ----------------
_font = {}
def font(sz):
    if sz not in _font:
        _font[sz] = ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)
    return _font[sz]
def tw(dr, txt, f):
    b = dr.textbbox((0, 0), txt, font=f, direction='rtl', language='fa')
    return b[2] - b[0], b
def ctext(dr, txt, sz, cx, cy, col, a=1.0, stroke=None):
    f = font(sz)
    w, b = tw(dr, txt, f)
    st = stroke if stroke is not None else max(3, sz // 14)
    dr.text((cx - w / 2 - b[0], cy - (b[1] + b[3]) / 2), txt, font=f, fill=(*col, int(255 * a)), direction='rtl',
            language='fa', stroke_width=st, stroke_fill=(0, 0, 0, int(230 * a)))

def chunks(words, n=4):
    """group words into caption lines: break after punctuation or every n words"""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or w[0][-1] in '…!?؟.،:»':
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CAPS = []
for s in SAYS:
    for c in chunks(s['words']):
        CAPS.append((c[0][1] - 0.05, c[-1][2] + 0.12, c))

def captions(dr, t):
    for a, b, c in CAPS:
        if not (a <= t < b): continue
        f = font(74)
        sp = 20
        ws = [tw(dr, w[0], f) for w in c]
        total = sum(x[0] for x in ws) + sp * (len(c) - 1)
        x = W / 2 + total / 2                       # RTL: first word at the right
        y = 1390
        pop = min(1, (t - a) / 0.12)
        for (w, wa, wb), (wd, bb) in zip(c, ws):
            on = wa - 0.03 <= t < wb + 0.05
            col = (255, 214, 0) if on else (255, 255, 255)
            sz_off = 6 if on else 0
            ff = font(74 + sz_off) if on else f
            dr.text((x - wd - bb[0] - sz_off / 2, y - (bb[1] + bb[3]) / 2 - sz_off / 2), w[0] if False else w,
                    font=ff, fill=(*col, int(255 * pop)), direction='rtl', language='fa',
                    stroke_width=7, stroke_fill=(0, 0, 0, int(240 * pop)))
            x -= wd + sp

def rrect(dr, box, r, fill, outline=None, width=0):
    dr.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def badge_draw(dr, t):
    cur = None
    for bt, cl in BADGE:
        if t >= bt - 0.01: cur = (bt, cl)
    if cur is None or t >= CARDS[0]['t0']: return
    a = min(1, (t - BADGE[0][0]) / 0.4)
    pulse = max(0, 1 - (t - cur[0]) / 0.5)
    x1, y1 = W - 40, 150
    rrect(dr, (x1 - 300, y1, x1, y1 + 112), 26, (15, 15, 25, int(190 * a)), (255, 214, 0, int(255 * a)), 4)
    # clock icon
    cx, cy = x1 - 62, y1 + 56
    dr.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), outline=(255, 214, 0, int(255 * a)), width=5)
    hh = int(cur[1][:2]) % 12 + int(cur[1][3:]) / 60
    for ang, L in ((hh / 12 * 6.283, 14), (int(cur[1][3:]) / 60 * 6.283, 21)):
        dr.line((cx, cy, cx + L * math.sin(ang), cy - L * math.cos(ang)), fill=(255, 214, 0, int(255 * a)), width=4)
    ctext(dr, cur[1].translate(FA), 54 + int(10 * pulse), x1 - 185, y1 + 52, (255, 255, 255), a, 0)
    ctext(dr, 'قسمت ۱', 34, x1 - 150, y1 + 140, (255, 214, 0), a, 4)

def cards_draw(dr, t):
    for c in CARDS:
        if not (c['t0'] <= t < c['t1']): continue
        a = min(1, (t - c['t0']) / 0.3, (c['t1'] - t) / 0.3)
        rrect(dr, (60, 430, W - 60, 600), 34, (255, 214, 0, int(240 * a)))
        ctext(dr, c['q'], 60, W / 2, 515, (20, 20, 30), a, 0)
        for i, (opt, ot) in enumerate(zip(c['o'], c['ot'])):
            if t < ot - 0.1: continue
            b = min(1, (t - ot + 0.1) / 0.25) * a
            y0 = 660 + i * 210
            slide = int((1 - b) * 120)
            rrect(dr, (60 + slide, y0, W - 60 + slide, y0 + 170), 34, (20, 20, 35, int(225 * b)), (255, 255, 255, int(255 * b)), 4)
            dr.ellipse((W - 200 + slide, y0 + 25, W - 80 + slide, y0 + 145), fill=(255, 214, 0, int(255 * b)))
            ctext(dr, str(i + 1).translate(FA), 76, W - 140 + slide, y0 + 82, (20, 20, 30), b, 0)
            ctext(dr, opt, 52, (60 + W - 220) / 2 + slide, y0 + 85, (255, 255, 255), b, 4)

# ---------------- motion graphics ----------------
def backout(x):
    x = min(max(x, 0), 1)
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
_spr = {}
def sprite(key, w, h, draw):
    if key not in _spr:
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        draw(ImageDraw.Draw(im), w, h)
        _spr[key] = im
    return _spr[key]
def paste(lay, im, cx, cy, sc=1.0, a=1.0, ang=0.0):
    if sc <= 0.02 or a <= 0.01: return
    if sc != 1: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if ang: im = im.rotate(ang, Image.BICUBIC, expand=True)
    if a < 1:
        arr = np.array(im); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); im = Image.fromarray(arr)
    lay.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def env(t, t0, t1, fi=0.25, fo=0.25):
    return max(0, min(1, (t - t0) / fi, (t1 - t) / fo))

def mg_draw(lay, dr, t):
    for kind, t0, t1, p in MG:
        if not (t0 <= t < t1): continue
        lt, a = t - t0, env(t, t0, t1)
        sc = backout(lt / 0.35)
        if kind == 'tag':
            def d(g, w, h, p=p):
                rrect(g, (6, 6, w - 6, h - 36), 30, (15, 15, 25, 215), (*p['col'], 255), 5)
                g.polygon([(w / 2 - 22, h - 38), (w / 2 + 22, h - 38), (w / 2, h - 6)], fill=(*p['col'], 255))
                ctext(g, p['text'], 64, w / 2, 62, p['col'], 1, 0)
                ctext(g, p['sub'], 36, w / 2, 128, (235, 235, 235), 1, 0)
            paste(lay, sprite(('tag', p['text']), 560, 210, d), p['x'], p['y'] + 8 * math.sin(lt * 2.2), sc, a)
        elif kind == 'alarm':
            def d(g, w, h):
                rrect(g, (10, 10, w - 10, h - 10), 40, (20, 10, 12, 225), (255, 60, 60, 255), 6)
                ctext(g, '۰۷:۳۰', 150, w / 2, h / 2 - 8, (255, 70, 70), 1, 0)
            sh = 9 * math.sin(lt * 70) * (0.6 + 0.4 * math.sin(lt * 5))
            cx, cy = 540, 600
            for k in range(3):
                ph = (lt * 1.6 + k / 3) % 1
                r = 230 + ph * 170
                dr.ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), outline=(255, 70, 70, int(200 * (1 - ph) * a)), width=6)
            paste(lay, sprite('alarm', 520, 240, d), cx + sh, cy, sc, a, 2.5 * math.sin(lt * 60))
            ctext(dr, 'دیرت شد!', 64, cx, cy + 190, (255, 214, 0), a * (0.75 + 0.25 * math.sin(lt * 8)), 7)
        elif kind == 'notif':
            def d(g, w, h, p=p):
                rrect(g, (4, 4, w - 4, h - 4), 36, (245, 245, 250, 240))
                g.ellipse((w - 140, 30, w - 40, 130), fill=(60, 200, 90, 255))
                g.rounded_rectangle((w - 118, 58, w - 62, 98), 10, fill=(255, 255, 255, 255))
                g.polygon([(w - 106, 96), (w - 88, 96), (w - 110, 114)], fill=(255, 255, 255, 255))
                f = font(44); tx = w - 170
                wd, b = tw(g, p['title'], f)
                g.text((tx - wd - b[0], 34), p['title'], font=f, fill=(20, 20, 30, 255), direction='rtl', language='fa')
                f2 = font(38); wd, b = tw(g, p['body'], f2)
                g.text((tx - wd - b[0], 92), p['body'], font=f2, fill=(70, 70, 80, 255), direction='rtl', language='fa')
                f3 = font(28); g.text((40, 40), 'الان', font=f3, fill=(130, 130, 140, 255), direction='rtl', language='fa')
            y = 330 + p['i'] * 190
            slide = (1 - min(1, backout(lt / 0.4))) * -260
            paste(lay, sprite(('notif', p['i']), 960, 165, d), 540, y + slide, 1, a)
        elif kind in ('stamp', 'burst'):
            if kind == 'stamp':
                def d(g, w, h, p=p):
                    g.rounded_rectangle((10, 10, w - 10, h - 10), 24, outline=(*p['col'], 255), width=12)
                    g.rounded_rectangle((30, 30, w - 30, h - 30), 14, outline=(*p['col'], 255), width=4)
                    ctext(g, p['text'], 92, w / 2, h / 2, p['col'], 1, 0)
                im = sprite(('stamp', p['text']), 700, 220, d)
                s2 = 1 + 1.4 * max(0, 1 - lt / 0.18)   # slams down from big
            else:
                def d(g, w, h, p=p):
                    pts = []
                    for k in range(24):
                        r = (w / 2 - 6) if k % 2 == 0 else w / 2 * 0.72
                        an = k / 24 * 6.283
                        pts.append((w / 2 + r * math.cos(an), h / 2 + r * 0.62 * math.sin(an)))
                    g.polygon(pts, fill=(255, 214, 0, 255), outline=(0, 0, 0, 255), width=6)
                    ctext(g, p['text'], 84, w / 2, h / 2, (200, 20, 20), 1, 0)
                im = sprite(('burst', p['text']), 460, 300, d)
                s2 = sc * (1 + 0.05 * math.sin(lt * 18))
            paste(lay, im, p['x'], p['y'], s2, a, p['ang'])
        elif kind == 'route':
            x0, y0, x1, y1 = 90, 300, W - 90, 760
            rrect(dr, (x0, y0, x1, y1), 36, (245, 240, 228, int(235 * a)), (30, 30, 40, int(255 * a)), 5)
            for gx in range(x0 + 60, x1, 110):
                dr.line((gx, y0 + 10, gx, y1 - 10), fill=(210, 200, 185, int(255 * a)), width=3)
            for gy in range(y0 + 50, y1, 100):
                dr.line((x0 + 10, gy, x1 - 10, gy), fill=(210, 200, 185, int(255 * a)), width=3)
            pts = [(x1 - 130, y1 - 110), (x1 - 300, y1 - 150), (x1 - 380, y0 + 230), (x0 + 330, y0 + 190), (x0 + 140, y0 + 120)]
            prog = ease(min(1, lt / max(0.5, (t1 - t0) - 0.6)))
            segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
            L = sum(segs) * prog; cur = pts[0]
            for i, sl in enumerate(segs):
                if L <= 0: break
                f = min(1, L / sl)
                nxt = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
                dr.line((pts[i], nxt), fill=(230, 50, 60, int(255 * a)), width=12)
                cur = nxt; L -= sl
            for (px, py), lab, col in ((pts[0], 'خونه', (60, 120, 230)), (pts[-1], 'متروی صادقیه', (230, 50, 60))):
                dr.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(*col, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=5)
                ctext(dr, lab, 42, px + (0 if lab == 'خونه' else 120), py + 52 if lab == 'خونه' else py - 52, (30, 30, 40), a, 0)
            pr = 20 + 6 * math.sin(lt * 10)
            dr.ellipse((cur[0] - pr, cur[1] - pr, cur[0] + pr, cur[1] + pr), fill=(255, 214, 0, int(255 * a)), outline=(0, 0, 0, int(255 * a)), width=4)
            ctext(dr, 'دیرش شده… ' + str(max(0, 12 - int(lt * 1.6))).translate(FA) + ' دقیقه', 40, (x0 + x1) / 2, y1 - 40, (200, 30, 40), a, 0)
        elif kind == 'metro':
            y = 560
            rrect(dr, (60, y - 150, W - 60, y + 130), 36, (15, 15, 25, int(215 * a)), (230, 50, 60, int(255 * a)), 5)
            names = ['صادقیه', 'طرشت', 'شریف', 'آزادی', 'انقلاب']
            xs = [W - 140 - i * 200 for i in range(5)]
            dr.line((xs[-1], y, xs[0], y), fill=(230, 50, 60, int(255 * a)), width=14)
            nx = 1 + (1 if t >= p['t_next'] else 0)
            prog = min(1, lt / max(0.5, p['t_next'] - t0)) if t < p['t_next'] else 1 + min(1, (t - p['t_next']) / 1.2)
            tx = xs[0] + (xs[1] - xs[0]) * min(prog, 1) + (xs[2] - xs[1]) * max(0, prog - 1)
            for i, (x, nm) in enumerate(zip(xs, names)):
                hot = i == min(2, int(prog) + 1) and (t * 3) % 1 < 0.6
                dr.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(255, 214, 0, int(255 * a)) if hot else (255, 255, 255, int(255 * a)), outline=(230, 50, 60, int(255 * a)), width=6)
                ctext(dr, nm, 36, x, y + 70, (255, 255, 255), a, 0)
            rrect(dr, (tx - 46, y - 92, tx + 46, y - 44), 14, (255, 214, 0, int(255 * a)))
            ctext(dr, 'شما', 30, tx, y - 69, (20, 20, 30), a, 0)
            if t >= p['t_next'] - 0.2:
                ctext(dr, 'ایستگاه بعدی ←', 46, 540, y - 112, (255, 214, 0), a * (0.5 + 0.5 * ((t * 3) % 1 < 0.6)), 0)
        elif kind == 'arman':
            cx, cy = 540, 540
            gl = 1 if (lt * 7) % 1 < 0.25 else 0
            for off, col in (((-10 * gl - 4, 0), (255, 40, 80)), ((10 * gl + 4, 0), (40, 220, 255))):
                ctext(dr, 'آرمان', int(190 * min(1, sc)), cx + off[0], cy, col, a * 0.7, 0)
            ctext(dr, 'آرمان', int(190 * min(1, sc)), cx, cy, (255, 255, 255), a, 8)
            if t >= p['t_years'] - 0.1:
                b = env(t, p['t_years'] - 0.1, t1)
                yrs = min(3, 1 + int((t - p['t_years']) * 4))
                rrect(dr, (300, cy + 150, 780, cy + 270), 30, (230, 50, 60, int(230 * b)))
                ctext(dr, str(yrs).translate(FA) + ' سال بی‌خبری', 54, cx, cy + 210, (255, 255, 255), b, 0)
        elif kind == 'think':
            for k, q in enumerate(['چرا الان؟', 'چرا بعد از این همه مدت؟', '؟']):
                tk = t0 + k * 1.6
                if t < tk: continue
                b = env(t, tk, t1) * 0.95
                yy = 520 + k * 150 - (t - tk) * 12
                xx = [380, 640, 820][k]
                ctext(dr, q, [70, 58, 130][k], xx, yy, (255, 255, 255), b, 7)
        elif kind not in ('tag', 'alarm', 'notif', 'stamp', 'burst', 'route', 'metro', 'arman', 'think', 'call'):
            mg_extra(lay, dr, kind, t, t0, t1, p, lt, a, sc)
        elif kind == 'call':
            cx, cy = 540, 640
            def d(g, w, h):
                rrect(g, (4, 4, w - 4, h - 4), 50, (20, 22, 30, 230), (255, 255, 255, 90), 3)
                g.ellipse((w / 2 - 90, 60, w / 2 + 90, 240), fill=(90, 95, 110, 255))
                ctext(g, '؟', 120, w / 2, 148, (255, 255, 255), 1, 0)
                g.ellipse((150, h - 190, 290, h - 50), fill=(230, 50, 60, 255))
                g.ellipse((w - 290, h - 190, w - 150, h - 50), fill=(50, 200, 90, 255))
                for xx, rot in ((220, 135), (w - 220, -45)):
                    g.arc((xx - 40, h - 160, xx + 40, h - 80), 200 + rot, 340 + rot, fill=(255, 255, 255, 255), width=14)
            for k in range(3):
                ph = (lt * 1.2 + k / 3) % 1
                r = 100 + ph * 160
                dr.ellipse((cx - r, cy - 290 - r, cx + r, cy - 290 + r), outline=(50, 200, 90, int(170 * (1 - ph) * a)), width=5)
            paste(lay, sprite('call', 620, 700, d), cx, cy + 60, sc, a, 1.5 * math.sin(lt * 40) if lt % 1.2 < 0.6 else 0)
            lab = 'شماره‌ی ناشناس' if t >= p['t_unknown'] - 0.1 else 'تماس ورودی…'
            ctext(dr, lab, 54, cx, cy + 80, (255, 255, 255), a, 0)
            ctext(dr, '۲۳:۰۰', 40, cx, cy + 150, (180, 180, 190), a, 0)

LOGO = os.path.join(HERE, '../../../blender/brand/agetobudi_logo_round.png')
_logo = None
def logo_draw(lay, t):
    """channel logo, always on screen: round, bobbing up and down, a full spin every 7 s"""
    global _logo
    if _logo is None:
        im = Image.open(LOGO).convert('RGBA').resize((190, 190), Image.LANCZOS)
        m = Image.new('L', (190, 190), 0); ImageDraw.Draw(m).ellipse((1, 1, 188, 188), fill=255)
        a = np.minimum(np.asarray(im)[..., 3], np.asarray(m)); im.putalpha(Image.fromarray(a))
        _logo = im
    ph = (t % 7.0) / 7.0
    spin = 360 * ease(min(1, max(0, (ph - 0.82) / 0.18)))       # spin during the last 1.3 s of each 7 s
    ang = spin + 6 * math.sin(t * 1.6)
    bob = 14 * math.sin(t * 2.4)
    sc = 1 + 0.05 * math.sin(t * 2.4 + 1.2)
    a = min(1, t / 0.6, (DUR - t) / 0.6)
    paste(lay, _logo, 40 + 95, 40 + 95 + bob, sc, a, -ang)

def mg_extra(lay, dr, kind, t, t0, t1, p, lt, a, sc):
    Y, R, G, WH, K = (255, 214, 0), (235, 60, 60), (80, 220, 120), (255, 255, 255), (15, 15, 25)
    if kind == 'bill':
        def d(g, w, h):
            rrect(g, (6, 6, w - 6, h - 6), 26, (250, 246, 235, 245), (40, 40, 50, 255), 4)
            for k in range(0, w, 34):
                g.polygon([(k, h - 6), (k + 17, h - 24), (k + 34, h - 6)], fill=(0, 0, 0, 0))
            ctext(g, 'قبض اجاره', 46, w / 2, 52, (40, 40, 50), 1, 0)
            g.line((40, 92, w - 40, 92), fill=(180, 170, 150, 255), width=3)
            ctext(g, '؟؟؟ تومن', 70, w / 2, 150, (30, 30, 40), 1, 0)
            ctext(g, 'سررسید: امروز!', 44, w / 2, 232, (210, 30, 30), 1, 0)
        sh = 5 * math.sin(lt * 40) if lt > 0.4 else 0
        paste(lay, sprite('bill', 460, 290, d), 540 + sh, 1050, sc, a, 4 * math.sin(lt * 3))
    elif kind == 'ringicon':
        cx, cy = 540, 1060
        for k in range(3):
            ph = (lt * 1.5 + k / 3) % 1
            r = 80 + ph * 110
            dr.arc((cx - r, cy - r, cx + r, cy + r), 300, 60, fill=(*R, int(230 * (1 - ph) * a)), width=7)
            dr.arc((cx - r, cy - r, cx + r, cy + r), 120, 240, fill=(*R, int(230 * (1 - ph) * a)), width=7)
        j = 6 * math.sin(lt * 60)
        dr.rounded_rectangle((cx - 45 + j, cy - 80, cx + 45 + j, cy + 80), 18, fill=(*K, int(240 * a)), outline=(*WH, int(255 * a)), width=5)
        dr.rounded_rectangle((cx - 33 + j, cy - 62, cx + 33 + j, cy + 52), 8, fill=(*R, int(255 * a)))
        ctext(dr, '؟', 64, cx + j, cy - 6, WH, a, 0)
    elif kind == 'meter':
        y = p['y']; x0, x1 = 130, W - 130
        f = p['a'] + (p['b'] - p['a']) * ease(min(1, max(0, lt - 0.2) / 1.6))
        if p['b'] > p['a'] and f > 0.97: f = min(1.0, f + 0.02 * math.sin(lt * 20))
        rrect(dr, (x0 - 30, y - 105, x1 + 30, y + 60), 30, (*K, int(205 * a)))
        ctext(dr, p['label'], 44, (x0 + x1) / 2 + 60, y - 62, WH, a, 0)
        ctext(dr, (str(int(round(f * 100))) + '٪').translate(FA), 48, x0 + 70, y - 62, p['col'], a, 0)
        rrect(dr, (x0, y - 22, x1, y + 28), 25, (60, 60, 75, int(255 * a)))
        if f > 0.02:
            rrect(dr, (x0, y - 22, x0 + (x1 - x0) * f, y + 28), 25, (*p['col'], int(255 * a)))
        blink = p['b'] < p['a'] and f < 0.1 and (t * 3) % 1 < 0.5
        if blink: dr.rounded_rectangle((x0 - 6, y - 28, x1 + 6, y + 34), 28, outline=(*R, int(255 * a)), width=5)
    elif kind == 'checklist':
        x0, x1, y0 = 200, W - 200, 930
        n = len(p['items'])
        rrect(dr, (x0, y0, x1, y0 + 70 + n * 95), 30, (250, 246, 235, int(240 * a)), (40, 40, 50, int(255 * a)), 4)
        ctext(dr, 'صبحونه‌ی سریع', 42, W / 2, y0 + 40, (40, 40, 50), a, 0)
        for i, (it, ti) in enumerate(zip(p['items'], p['ts'])):
            yy = y0 + 115 + i * 95
            bx = x1 - 90
            dr.rounded_rectangle((bx - 26, yy - 26, bx + 26, yy + 26), 8, outline=(40, 40, 50, int(255 * a)), width=5)
            if t >= ti:
                b = min(1, (t - ti) / 0.25)
                pts = [(bx - 16, yy), (bx - 4, yy + 14), (bx + 20, yy - 18)]
                q = pts[:2] if b < 0.5 else pts
                dr.line(q, fill=(30, 170, 70, int(255 * a)), width=9, joint='curve')
            ctext(dr, it, 46, (x0 + bx - 40) / 2, yy, (40, 40, 50) if t < ti else (30, 140, 60), a, 0)
    elif kind == 'gauge':
        cx, cy, r = 540, 1170, 190
        rrect(dr, (cx - 260, cy - 250, cx + 260, cy + 70), 34, (*K, int(205 * a)))
        segs = [(G, 180, 240), (Y, 240, 300), (R, 300, 360)]
        for col, s0, s1 in segs:
            dr.arc((cx - r, cy - r, cx + r, cy + r), s0, s1, fill=(*col, int(255 * a)), width=34)
        v = ease(min(1, lt / 1.2)) * 0.45
        if t >= p['t_red']: v = 0.45 + 0.5 * ease(min(1, (t - p['t_red']) / 0.6))
        v += 0.02 * math.sin(lt * 25)
        an = math.radians(180 + 180 * min(v, 1))
        dr.line((cx, cy, cx + (r - 30) * math.cos(an), cy + (r - 30) * math.sin(an)), fill=(*WH, int(255 * a)), width=10)
        dr.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(*WH, int(255 * a)))
        ctext(dr, 'ترافیک: ' + ('سنگین!' if t >= p['t_red'] else 'شلوغ'), 46, cx, cy + 35, R if t >= p['t_red'] else Y, a, 0)
    elif kind == 'missed':
        n = min(3, 1 + int(lt / 0.45))
        rrect(dr, (170, 960, W - 170, 1150), 34, (*K, int(215 * a)), (*R, int(255 * a)), 4)
        dr.ellipse((W - 300, 995, W - 190, 1105), fill=(*R, int(255 * a)))
        dr.arc((W - 280, 1015, W - 210, 1085), 200 + 135, 340 + 135, fill=(*WH, int(255 * a)), width=12)
        ctext(dr, str(n).translate(FA) + ' تماس از دست رفته', 48, 470, 1025, WH, a, 0)
        ctext(dr, 'رئیس', 40, 470, 1095, (*R,), a, 0)
    elif kind == 'weather':
        x0, y0 = 200, 330
        rrect(dr, (x0, y0, W - 200, y0 + 150), 75, (*K, int(200 * a)))
        cx, cy = x0 + 110, y0 + 70
        for ox, oy, rr in ((-30, 8, 34), (8, -10, 44), (44, 8, 32)):
            dr.ellipse((cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr), fill=(220, 225, 235, int(255 * a)))
        for k in range(5):
            yy = cy + 40 + ((lt * 120 + k * 23) % 50)
            xx = cx - 45 + k * 22
            dr.line((xx, yy, xx - 5, yy + 16), fill=(120, 180, 255, int(255 * a)), width=5)
        ctext(dr, 'عصر • بارون نم‌نم • ۱۲°', 46, (x0 + 220 + W - 200) / 2, y0 + 75, WH, a, 0)
    elif kind == 'ecg':
        x0, x1, y = 140, W - 140, 1080
        rrect(dr, (x0 - 30, y - 120, x1 + 30, y + 110), 30, (*K, int(210 * a)))
        fast = t >= p['t_jump']
        bpm = 72 if not fast else min(150, 72 + int((t - p['t_jump']) * 160))
        per = 1.0 if not fast else 0.42
        pts = []
        for i in range(0, x1 - x0, 6):
            xx = x0 + i
            ph = ((i / 220.0) - lt / per) % 1
            yy = y - 10
            if 0.45 < ph < 0.5: yy -= 90 * math.sin((ph - 0.45) / 0.05 * math.pi)
            elif 0.5 < ph < 0.55: yy += 40 * math.sin((ph - 0.5) / 0.05 * math.pi)
            pts.append((xx, yy))
        dr.line(pts, fill=(*R, int(255 * a)), width=6)
        hb = 1 + 0.25 * max(0, math.sin(lt / per * 6.283))
        hx, hy, hr = x0 + 40, y - 80, 16 * hb
        dr.ellipse((hx - 2 * hr, hy - hr, hx, hy + hr), fill=(*R, int(255 * a)))
        dr.ellipse((hx, hy - hr, hx + 2 * hr, hy + hr), fill=(*R, int(255 * a)))
        dr.polygon([(hx - 2 * hr + 2, hy + 4), (hx + 2 * hr - 2, hy + 4), (hx, hy + 2.6 * hr)], fill=(*R, int(255 * a)))
        ctext(dr, ('ضربان قلب: ' + str(bpm)).translate(FA), 42, W / 2 + 80, y - 80, WH, a, 0)
    elif kind == 'days':
        n = int(1095 * ease(min(1, lt / 1.6)))
        rrect(dr, (170, 960, W - 170, 1170), 34, (*K, int(215 * a)), (*R, int(255 * a)), 4)
        ctext(dr, str(n).translate(FA) + ' روز', 96, W / 2, 1040, Y, a, 0)
        ctext(dr, 'بدون حتی یه پیام', 44, W / 2, 1125, WH, a, 0)
    elif kind == 'calltimer':
        el = int(lt)
        rrect(dr, (200, 300, W - 200, 420), 60, (*K, int(215 * a)), (*G, int(255 * a)), 4)
        dr.ellipse((W - 300, 320, W - 220, 400), fill=(*G, int(255 * a)))
        ctext(dr, 'آ', 50, W - 260, 360, WH, a, 0)
        ctext(dr, 'آرمان', 44, 650, 360, WH, a, 0)
        ctext(dr, ('%02d:%02d' % (el // 60, el % 60)).translate(FA), 42, 480, 360, G, a, 0)
        for k in range(7):
            hgt = 8 + 26 * abs(math.sin(lt * 7 + k * 1.3)) * (0.5 + 0.5 * math.sin(lt * 2.1 + k))
            xx = 260 + k * 18
            dr.rounded_rectangle((xx, 360 - hgt, xx + 9, 360 + hgt), 4, fill=(*G, int(255 * a)))

def overlay(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    logo_draw(lay, t)
    dr = ImageDraw.Draw(lay)
    if t < HOOK_END + 0.2:
        a = min(1, t / 0.5, (HOOK_END + 0.2 - t) / 0.3)
        ctext(dr, 'تهران؛ ساعت ۲۵', 92, W / 2, 300, (255, 255, 255), a)
        ctext(dr, 'قسمت ۱ — ساعت ۷:۳۰', 54, W / 2, 400, (255, 214, 0), a)
    if TITLE[0] <= t < TITLE[1]:
        a = min(1, (t - TITLE[0]) / 0.4, (TITLE[1] - t) / 0.4)
        rrect(dr, (90, 760, W - 90, 1110), 40, (10, 10, 20, int(170 * a)))
        ctext(dr, 'تهران؛ ساعت ۲۵', 104, W / 2, 870, (255, 255, 255), a)
        ctext(dr, 'قسمت ۱ — ساعت ۷:۳۰', 64, W / 2, 1010, (255, 214, 0), a)
    badge_draw(dr, t)
    mg_draw(lay, dr, t)
    dr = ImageDraw.Draw(lay)
    cards_draw(dr, t)
    captions(dr, t)
    if END[0] + 0.3 <= t:
        a = min(1, (t - END[0] - 0.3) / 0.5)
        ctext(dr, 'ادامه دارد…', 86, W / 2, 1180, (255, 255, 255), a)
    arr = np.asarray(lay, np.float32) / 255
    return arr[..., :3], arr[..., 3:]

_grain = None
def frame(t):
    global _grain
    if _grain is None:
        _grain = np.random.default_rng(1).normal(0, 1, (4, H // 2, W // 2)).astype(np.float32)
    out = np.zeros((H, W, 3), np.float32)
    for i, s in enumerate(SHOTS):
        a, b = s['t'] - XF / 2, s['t'] + s['d'] + XF / 2
        if not (a <= t < b): continue
        w = 1.0
        if i > 0: w = min(w, (t - a) / XF)
        if i < len(SHOTS) - 1: w = min(w, (b - t) / XF)
        out += shot_frame(s, t - s['t']) * max(0, min(1, w))
    out *= vignette()
    out *= min(1, t / 0.4, (DUR - t) / 0.8)
    out += cv2.resize(_grain[int(t * FPS) % 4], (W, H), interpolation=cv2.INTER_NEAREST)[..., None] * 0.016
    rgb, al = overlay(t)
    out = out * (1 - al) + rgb * al
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def render_part(args):
    k, f0, f1 = args
    path = os.path.join(HERE, f'out/short_part{k:02d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                          '-b:v', '3600k', '-maxrate', '5000k', '-bufsize', '8000k', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    for n in range(f0, f1):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
    return path

# ---------------- sound ----------------
SR = 48000
def load_audio(p):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def place(mix, clip, at, gain=1.0, fin=0.0, fout=0.0, length=None):
    if length is not None: clip = clip[:int(length * SR)]
    clip = clip * gain; n = len(clip)
    if fin: clip[:int(fin * SR)] *= np.linspace(0, 1, int(fin * SR))[:, None]
    if fout: clip[n - int(fout * SR):] *= np.linspace(1, 0, int(fout * SR))[:, None]
    i = int(at * SR); j = min(len(mix), i + n)
    if j > i: mix[i:j] += clip[:j - i]
def amb(mix, name, a, b, gain):
    c = load_audio(os.path.join(HERE, 'audio/sfx', name + '.mp3'))
    t = a
    while t < b - 0.5:
        L = min(len(c) / SR, b - t)
        f = min(0.8, L / 3)
        place(mix, c, t, gain, fin=f, fout=f, length=L)
        t += max(L - f, 0.5)
def pad(mix, a, b, gain, base=55):
    t = np.arange(int((b - a) * SR)) / SR
    env = np.minimum(1, np.minimum(t / 3, (b - a - t) / 2))
    sig = sum(np.sin(2 * np.pi * base * m * t + i) * w for i, (m, w) in
              enumerate([(1, 1), (1.498, .6), (2, .5), (2.378, .35), (3, .2)]))
    sig *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)) * env * gain
    place(mix, np.stack([sig, np.roll(sig, 400)], 1).astype(np.float32), a)
def shot_t(img, n=0):
    return [s['t'] for s in SHOTS if s['img'] == img][n]
def shot_end(img, n=0):
    s = [s for s in SHOTS if s['img'] == img][n]
    return s['t'] + s['d']

def build_audio():
    mix = np.zeros((int((DUR + 1) * SR), 2), np.float32)
    amb(mix, 'rain_city', 0, HOOK_END + 0.3, 0.35)
    pad(mix, 0, HOOK_END + 0.5, 0.05, 49)
    amb(mix, 'street', HOOK_END - 0.2, shot_t(U + '01.png') + 0.4, 0.5)
    amb(mix, 'kitchen', shot_t(U + '01.png') - 0.2, shot_t(U + '05.png'), 0.1)
    amb(mix, 'kitchen', shot_t(U + '05.png') - 0.3, shot_t(U + '08.png') + 0.3, 0.4)
    amb(mix, 'street', shot_t(U + '08.png') - 0.3, shot_t(U + '11.png') + 0.4, 0.55)
    amb(mix, 'metro', shot_t(U + '11.png') - 0.3, shot_t('img/new_office.png') + 0.3, 0.55)
    amb(mix, 'office', shot_t('img/new_office.png') - 0.3, shot_t('img/new_cafe.png') + 0.3, 0.3)
    amb(mix, 'cafe', shot_t('img/new_cafe.png') - 0.3, shot_t(U + '10.png') + 0.4, 0.3)
    amb(mix, 'street', shot_t(U + '10.png') - 0.3, shot_t(C) + 0.3, 0.35)
    amb(mix, 'rain_city', shot_t(C) - 0.2, DUR - 1, 0.2)
    for n in (1, 2):
        amb(mix, 'rain_city', shot_t(A, n) - 0.1, shot_end(A, n) + 0.1, 0.3)
    pad(mix, shot_t('img/new_cafe.png', 1), shot_t(U + '10.png') + 4, 0.03, 55)
    pad(mix, shot_t(C), DUR - 0.5, 0.045, 49)
    for name, at, g, L, fo in SFX:
        place(mix, load_audio(os.path.join(HERE, 'audio/sfx', name + '.mp3')), at, g, fout=fo, length=L)
    for s in SAYS:
        g = 1.15
        place(mix, load_audio(apath(s['name'])), s['t'], g, fout=0, length=s['d'])
    mix *= 0.89 / np.abs(mix).max()
    mix = mix[:int(DUR * SR)]
    mix[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
    path = os.path.join(HERE, 'out/short_mix.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                    '-c:a', 'pcm_s16le', path], input=mix.tobytes(), check=True)
    return path

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    a = sys.argv[1:]
    print('duration', round(DUR, 1), 'shots', len(SHOTS))
    if '--still' in a:
        for x in a[a.index('--still') + 1].split(','):
            Image.fromarray(frame(float(x))).save(os.path.join(HERE, f'out/still_{float(x):06.1f}.jpg'), quality=88)
        sys.exit()
    wav = build_audio()
    if '--audio-only' in a: sys.exit()
    nw = int(a[a.index('--workers') + 1]) if '--workers' in a else 4
    N = int(DUR * FPS)
    with Pool(nw) as pool:
        parts = pool.map(render_part, [(k, N * k // nw, N * (k + 1) // nw) for k in range(nw)])
    lst = os.path.join(HERE, 'out/short_parts.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    final = os.path.join(HERE, 'out/tehran25_ep01_short.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', final],
                   check=True)
    print(final, DUR, os.path.getsize(final) / 1e6, 'MB')
