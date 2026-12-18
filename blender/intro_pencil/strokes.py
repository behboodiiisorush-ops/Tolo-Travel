# Extract pencil strokes (ordered contours) from the channel logo.
import cv2, numpy as np, json
im = cv2.imread('../brand/agetobudi_logo.png', cv2.IMREAD_UNCHANGED)
rgb = im[:, :, :3]
g = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY)
g = cv2.bilateralFilter(g, 9, 60, 9)
g = cv2.GaussianBlur(g, (3, 3), 0)
e = cv2.Canny(g, 60, 150)
cs, _ = cv2.findContours(e, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
keep = []
seen = set()
for c in sorted(cs, key=lambda c: -len(c)):
    # an edge contour runs out and back over the same pixels: keep each pixel once
    run = []
    def flush():
        if len(run) >= 2:
            r = np.array(run, np.int32).reshape(-1, 1, 2)
            L = cv2.arcLength(r, False)
            if L >= 40:
                keep.append((L, cv2.approxPolyDP(r, 0.8, False)[:, 0, :]))
    for x, y in c[:, 0, :]:
        k = (int(x), int(y))
        if k in seen:
            flush(); run = []
            continue
        seen.add(k); run.append(k)
    flush()
# ring first, then by distance from centre outward-in? order: big first, then spatial sweep
cx = cy = 627
def key(item):
    L, p = item
    m = p.mean(0)
    return (-(L > 1500), m[1] // 140, m[0])   # ring(s) first, then rows top->bottom
keep.sort(key=key)
out = [p.tolist() for L, p in keep]
tot = sum(L for L, p in keep)
print(len(out), 'strokes, total length', int(tot))
json.dump(out, open('strokes.json', 'w'))
vis = np.full_like(rgb, 235)
for p in out:
    cv2.polylines(vis, [np.array(p, np.int32)], False, (60, 60, 60), 1, cv2.LINE_AA)
cv2.imwrite('strokes_preview.png', vis)
