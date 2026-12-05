"""Fit the v4 voice clips onto the already rendered beats (times_v2_old.py) without a re-render:
a line that does not fit its slot is sped up at most 8 % (atempo) and moved by < 1 s; writes times.py."""
import subprocess, sys
exec(open('times_v2_old.py').read())
OLD = TIMES
keys = list(OLD)
d = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                   capture_output=True, text=True).stdout)
prev, out = -1, {}
for i, k in enumerate(keys):
    s = OLD[k][0]
    nxt = OLD[keys[i + 1]][0] if i + 1 < len(keys) else 99
    p = f"voices/clips/{k}.wav"
    nd = d(p)
    slot = nxt - 0.25 - s
    if nd > slot:
        tempo = min(1.08, nd / slot)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-af", f"atempo={tempo:.4f}", "/tmp/t.wav"], check=True)
        subprocess.run(["mv", "/tmp/t.wav", p], check=True)
        nd = d(p)
    st = max(min(s, nxt - 0.25 - nd), prev + 0.25, 0.15)
    out[k] = (round(st, 2), round(st + nd, 2))
    prev = st + nd
    print(f"{k:7s} {s:6.2f} -> {st:6.2f} ({st - s:+.2f})  len {nd:.2f}")
END = max(OLD.values(), key=lambda v: v[1])[1]
with open("times.py", "w") as f:
    f.write("# written by fit_locked.py (v4 voices on the rendered beats)\nTIMES = {\n" +
            "".join(f"    {k!r}: {v},\n" for k, v in out.items()) + "}\n")
