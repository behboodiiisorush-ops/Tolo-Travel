# «ترس برادر مرگ است» — edit list and hit times (source is 30 fps)
FPS = 30
EDIT = [('seg', 24, 312), ('slow', 312, 325, 3.0), ('seg', 325, 435), ('slow', 435, 448, 3.0),
        ('seg', 448, 462), ('end', 80)]
HITS_SRC = [3.57, 4.17, 6.72, 8.08, 8.45, 9.0, 9.48, 9.73, 10.58, 11.84, 12.8, 13.36, 13.68, 14.1, 14.71]
WORDS = [(2.17, 'ترس'), (4.17, 'برادرِ'), (6.72, 'مرگ'), (8.08, 'است')]
TL = []
for e in EDIT:
    if e[0] == 'seg':
        TL += [dict(src=float(i), part='seg') for i in range(e[1], e[2])]
    elif e[0] == 'slow':
        n = int(round((e[2] - e[1]) * e[3]))
        TL += [dict(src=e[1] + j / e[3], part='slow') for j in range(n)]
    else:
        TL += [dict(src=462.0, part='end', j=j) for j in range(e[1])]
NF = len(TL)


def out_frame(t_src, parts=('seg', 'slow')):
    s = t_src * FPS
    best = None
    for i, d in enumerate(TL):
        if d['part'] in parts and abs(d['src'] - s) < (0.5 if d['part'] == 'seg' else 0.2):
            return i
    return best


HITS = [(out_frame(t), t) for t in HITS_SRC]
HITS = [(f, t) for f, t in HITS if f is not None]
SLOW = {f for f, t in HITS if TL[f]['part'] == 'slow'}
WORD_AT = [(out_frame(t), w) for t, w in WORDS]
END0 = next(i for i, d in enumerate(TL) if d['part'] == 'end')
if __name__ == '__main__':
    print(NF, NF / FPS, HITS, WORD_AT, END0, SLOW)
