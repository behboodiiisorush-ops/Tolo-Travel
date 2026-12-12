"""«۳۰ روز کابل» قسمت اول — slideshow film from the user's 23 images + their narration (untouched).
python3 render.py [--still t1,t2,...] [--workers 4]
shots.json: [{"img":n,"t":start,"z":[z0,z1],"c":[[x0,y0],[x1,y1]]}, ...]  (each shot lasts until the next starts)
"""
import json, sys, subprocess, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, FADE = 1920, 1080, 30, 0.8
FONT = os.path.join(HERE, '../../blender/fonts/Vazirmatn-FD-ExtraBold.ttf')
AUDIO = os.path.join(HERE, 'audio/narration_raw.mp3')
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                     '-of', 'csv=p=0', AUDIO]).decode()) + 1.5
SHOTS = json.load(open(os.path.join(HERE, 'shots.json')))
for i, s in enumerate(SHOTS):
    s['end'] = SHOTS[i + 1]['t'] if i + 1 < len(SHOTS) else DUR

_cache = {}
def img(n):
    if n not in _cache:
        _cache[n] = Image.open(os.path.join(HERE, f'img/raw_{n:02d}.png')).convert('RGB')
    return _cache[n]

def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def shot_frame(s, t):
    im = img(s['img'])
    sw, sh = im.size
    a, b = s['t'] - FADE / 2, s['end'] + FADE / 2
    p = ease((t - a) / (b - a))
    z0, z1 = s.get('z', [1.0, 1.12])
    (x0, y0), (x1, y1) = s.get('c', [[.5, .5], [.5, .5]])
    z = z0 + (z1 - z0) * p
    cx, cy = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    # crop box keeps 16:9 of the output
    cw = sw / z
    ch = cw * H / W
    if ch > sh:
        ch = sh / z; cw = ch * W / H
    l = min(max(cx * sw - cw / 2, 0), sw - cw)
    tp = min(max(cy * sh - ch / 2, 0), sh - ch)
    k = cw / W
    return im.transform((W, H), Image.AFFINE, (k, 0, l, 0, k, tp), resample=Image.BICUBIC)

_vig = None
def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W]
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _vig = (1 - 0.32 * np.clip(d - 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)
    return _vig

def text_layer(lines, alpha):
    """lines: [(text,size,y,color)]"""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    for txt, size, y, col in lines:
        f = ImageFont.truetype(FONT, size)
        d.text((W / 2, y), txt, font=f, fill=col, anchor='mm', direction='rtl', language='fa')
        ds.text((W / 2, y + 4), txt, font=f, fill=(0, 0, 0, 230), anchor='mm', direction='rtl', language='fa')
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    out = Image.alpha_composite(sh, lay)
    if alpha < 1:
        a = np.array(out); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); out = Image.fromarray(a)
    return out

TITLE = (0.5, 5.5)   # seconds the title card shows
END_T = DUR - 5.0

def frame(t):
    act = [s for s in SHOTS if s['t'] - FADE / 2 <= t < s['end'] + FADE / 2]
    acc = None
    for s in act:
        w = 1.0
        if t < s['t'] + FADE / 2 and s is not SHOTS[0]:
            w = ease((t - (s['t'] - FADE / 2)) / FADE)
        f = np.asarray(shot_frame(s, t), np.float32)
        acc = f if acc is None else acc * (1 - w) + f * w
    acc = acc * vignette()
    # fade from / to black
    acc *= ease(t / 1.0) * ease((DUR - t) / 1.5)
    out = Image.fromarray(np.clip(acc, 0, 255).astype(np.uint8))
    a0, a1 = TITLE
    if a0 <= t <= a1:
        al = min(ease((t - a0) / 0.8), ease((a1 - t) / 0.8))
        dark = Image.new('RGBA', (W, H), (0, 0, 0, int(110 * al)))
        out = Image.alpha_composite(out.convert('RGBA'), dark)
        out = Image.alpha_composite(out, text_layer([
            ('۳۰ روز کابل', 170, 470, (255, 236, 200, 255)),
            ('قسمت اول: آخرین امید', 70, 640, (255, 255, 255, 255))], al)).convert('RGB')
    if t >= END_T:
        al = ease((t - END_T) / 1.0)
        out = Image.alpha_composite(out.convert('RGBA'), text_layer([
            ('ادامه دارد…', 110, 540, (255, 236, 200, 255))], al)).convert('RGB')
    return out

def render_part(args):
    i, f0, f1 = args
    path = os.path.join(HERE, f'out/part{i}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                          '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for n in range(f0, f1):
        p.stdin.write(frame(n / FPS).tobytes())
        if i == 0 and n % 300 == 0:
            print(f'part0 {n - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); p.wait()
    return path

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    args = sys.argv[1:]
    if '--still' in args:
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for t in args[args.index('--still') + 1].split(','):
            frame(float(t)).save(os.path.join(HERE, f'stills/s_{float(t):07.2f}.jpg'), quality=85)
        sys.exit()
    nw = int(args[args.index('--workers') + 1]) if '--workers' in args else 4
    N = int(DUR * FPS)
    cuts = [N * k // nw for k in range(nw + 1)]
    with Pool(nw) as pool:
        parts = pool.map(render_part, [(k, cuts[k], cuts[k + 1]) for k in range(nw)])
    lst = os.path.join(HERE, 'out/parts.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    final = os.path.join(HERE, 'out/kabul30_ep01.mp4')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
                           '-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                           '-af', 'adelay=0', '-t', f'{DUR:.2f}', final])
    print('done', final)
