# Shared timeline for the fight Short: which source frame each output frame shows,
# and the strikes with their estimated force (physics estimate, not a measurement).
SFPS = 29.97          # source fps
FPS = 30              # output fps

# (time in source seconds, type)
STRIKES_SRC = [
    (2.488, 'P'), (3.636, 'LK'), (6.440, 'MK'), (7.480, 'P'),
    (13.773, 'BP'), (17.398, 'P'), (17.806, 'MK'), (18.216, 'LK'), (19.239, 'MK'),
    (19.858, 'BP'), (20.742, 'BP'),
    (37.518, 'P'), (38.040, 'LK'), (38.836, 'MK'), (40.831, 'MK'), (41.847, 'BP'),
    (43.964, 'MK'), (44.902, 'KN'), (45.638, 'BP'),
    (59.858, 'P'), (60.279, 'MK'), (61.602, 'BP'), (63.019, 'P'),
]
# loudness of the hit in the original sound (dB), used to scale the speed a little
LOUD = [-13.0, -22.9, -19.0, -24.1, -29.2, -21.6, -11.9, -21.6, -13.4, -24.5, -16.7,
        -16.1, -22.8, -17.9, -15.6, -16.9, -13.8, -22.5, -11.6, -12.5, -16.4, -17.1, -9.6]

NAME = {'P': 'مشت مستقیم', 'BP': 'مشت به بدن', 'LK': 'لو کیک', 'MK': 'میدل کیک', 'KN': 'زانو'}
# effective mass (kg), typical speed (m/s); contact time 10 ms
PHYS = {'P': (2.8, 8.5), 'BP': (3.0, 7.6), 'LK': (4.5, 9.5), 'MK': (4.5, 11.5), 'KN': (5.5, 7.2)}
T_CONTACT = 0.010


def estimate(kind, loud):
    m, v = PHYS[kind]
    s = min(1, max(0, (loud + 30) / 21))
    v = v * (0.9 + 0.2 * s)
    F = m * v / T_CONTACT
    return dict(F=int(round(F / 10) * 10), kgf=int(round(F / 9.81)), kmh=int(round(v * 3.6)))


# ---- edit list -------------------------------------------------------------------
# ('seg', a, b): play source frames a..b at normal speed
# ('slow', a, b, k): play source frames a..b at 1/k speed (frame blending)
# ('end', n): end card
EDIT = [
    ('slow', 522, 548, 2.0, 'hook'),
    ('seg', 45, 246),
    ('seg', 396, 641),
    ('slow', 526, 552, 3.0, 'replay1'),
    ('seg', 1097, 1385),
    ('slow', 1305, 1328, 3.0, 'replay2'),
    ('seg', 1777, 1906),
    ('end', 135),
]

TL = []          # per output frame: dict(src=float, part=name)
for e in EDIT:
    if e[0] == 'seg':
        for i in range(e[1], e[2] + 1):
            TL.append(dict(src=float(i), part='seg', a=e[1]))
    elif e[0] == 'slow':
        n = int(round((e[2] - e[1]) * e[3]))
        for j in range(n):
            TL.append(dict(src=e[1] + j / e[3], part=e[4]))
    else:
        for j in range(e[1]):
            TL.append(dict(src=1906.0, part='end', j=j))
NF = len(TL)

# strikes on the output timeline (only in the normal-speed parts)
HITS = []        # (output frame, strike index)
for k, (t, kind) in enumerate(STRIKES_SRC):
    sf = t * SFPS
    for of, d in enumerate(TL):
        if d['part'] == 'seg' and abs(d['src'] - sf) < 0.5:
            HITS.append((of, k)); break
EST = [estimate(k, l) for (t, k), l in zip(STRIKES_SRC, LOUD)]
BEST = max(range(len(EST)), key=lambda i: EST[i]['F'])

# slow-motion impact frames (for the replay sound and the big number)
def slow_impacts():
    out = []
    for of, d in enumerate(TL):
        if d['part'] in ('hook', 'replay1', 'replay2'):
            for k, (t, kind) in enumerate(STRIKES_SRC):
                if abs(d['src'] - t * SFPS) < 0.17:
                    if not out or out[-1][1] != k or of - out[-1][0] > 3:
                        out.append((of, k, d['part']))
    return out
SLOW_HITS = slow_impacts()

if __name__ == '__main__':
    print('frames', NF, NF / FPS)
    for of, k in HITS:
        print(of, STRIKES_SRC[k], EST[k])
    print('best', BEST, STRIKES_SRC[BEST], EST[BEST])
    print('slow', SLOW_HITS)
    for i, d in enumerate(TL):
        if i == 0 or d['part'] != TL[i - 1]['part']:
            print('part', d['part'], 'from', i)
