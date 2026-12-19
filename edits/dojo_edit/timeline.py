"""Timeline of the «Dojo» editorial edit — shared by upscale.py, render.py and audio.py.

Clips (120 fps, interpolated from the user's 30 fps phone footage):
  kA  karate frames 392-462  (low kick ~idx 104, side kick ~idx 232)
  kB  karate frames 638-674  (high kick, impact ~idx 68)
  kC  karate frames 1066-1094 (knee ~idx 56)
  kD  karate frames 1248-1274 (front kick ~idx 76)
  m120 mountain shadow-boxing (punches idx ~168, 188, 413, 437)
A speed ramp is a list of (idx_from, idx_to, n_frames); idx_from == idx_to is a freeze.
"""
FPS = 30
W, H = 1080, 1920

SHOTS = [
    dict(kind='intro', n=75),
    dict(kind='letters', n=60, clip='kC', ramp=[(0, 100, 60)], word='KIAI'),
    dict(kind='action', clip='kB', num='01', en='High kick', fa='لگد بالا', nav=0,
         c=(165, 300), z=1.55, ramp=[(0, 44, 11), (44, 68, 24), (68, 68, 16), (68, 135, 17)]),
    dict(kind='action', clip='kA', num='02', en='Low kick', fa='لگد پایین', nav=0,
         c=(200, 300), z=1.55, ramp=[(40, 80, 10), (80, 104, 24), (104, 104, 14), (104, 160, 15)]),
    dict(kind='action', clip='kA', num='03', en='Side kick', fa='لگد بغل', nav=0,
         c=(190, 300), z=1.55, ramp=[(180, 212, 8), (212, 232, 20), (232, 232, 14), (232, 271, 10)]),
    dict(kind='mountain', clip='m120', nav=2, c=(180, 320), z=1.0,
         ramp=[(80, 150, 18), (150, 168, 18), (168, 168, 8), (168, 188, 20), (188, 188, 10),
               (188, 390, 25), (390, 413, 23), (413, 413, 8), (413, 437, 24), (437, 437, 14), (437, 497, 14)],
         hits={168: ((300, 330), 'Jab', '1,438 N', '≈147 kg'), 188: ((270, 430), 'Body', '1,893 N', '≈193 kg'),
               413: ((280, 330), 'Jab', '1,438 N', '≈147 kg'), 437: ((270, 420), 'Body', '2,027 N', '≈207 kg')}),
    dict(kind='action', clip='kC', num='04', en='Knee', fa='ضربه زانو', nav=1, fast=True,
         c=(150, 300), z=1.6, ramp=[(20, 44, 6), (44, 56, 12), (56, 56, 6)]),
    dict(kind='action', clip='kD', num='05', en='Front kick', fa='لگد جلو', nav=0, fast=True,
         c=(215, 300), z=1.6, ramp=[(40, 68, 7), (68, 76, 8), (76, 76, 7)]),
    dict(kind='outro', n=84),
]

# stills used on the paper collage (intro + outro)
STILLS = [('kB', 68), ('kA', 104), ('m120', 437), ('kC', 56), ('kD', 76), ('kA', 232)]
NAV = ['Kick', 'Knee', 'Punch', 'Breathe']


def ramp_frames(ramp):
    """list of (idx float, freeze bool, seg index)"""
    out = []
    for si, (a, b, n) in enumerate(ramp):
        for k in range(n):
            u = k / n
            out.append((a + (b - a) * u, a == b, si))
    return out


def plan():
    """one entry per output frame: dict(shot, si, lf, n, idx, clip, freeze, hit)"""
    frames = []
    for s_i, s in enumerate(SHOTS):
        if 'ramp' in s:
            rf = ramp_frames(s['ramp'])
            s['n'] = len(rf)
        s['start'] = len(frames)
        for lf in range(s['n']):
            e = dict(shot=s, si=s_i, lf=lf, n=s['n'], clip=s.get('clip'), idx=None, freeze=False, seg=None)
            if 'ramp' in s:
                idx, fr, seg = rf[lf]
                e.update(idx=int(round(idx)), freeze=fr, seg=seg)
            frames.append(e)
    return frames


def hits(frames=None):
    """output frame numbers of impacts (first frame of each freeze)"""
    frames = frames or plan()
    out = []
    for i, e in enumerate(frames):
        if e['freeze'] and (i == 0 or not frames[i - 1]['freeze'] or frames[i - 1]['seg'] != e['seg']):
            out.append(i)
    return out


def needed():
    need = set()
    for e in plan():
        if e['idx'] is not None:
            need.add((e['clip'], e['idx']))
    for c, i in STILLS:
        need.add((c, i))
    return sorted(need)


if __name__ == '__main__':
    fr = plan()
    print('frames', len(fr), 'seconds', len(fr) / FPS)
    print('hits', [round(h / FPS, 2) for h in hits(fr)])
    print('upscale', len(needed()))
    for s in SHOTS:
        print(s['kind'], s.get('num', ''), s['start'], s['n'])
