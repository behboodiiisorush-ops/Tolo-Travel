"""Sound for «۱۲ دقیقه» ep1: the ElevenLabs voices exactly as generated (loudness-matched only) + ElevenLabs effects
on their beats, effects ducked under every line.   python3 audio_t1.py -> out/t1_mix.wav, out/t1_fx.wav, out/t1_voice.wav"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "..", "hostage_school", "ep1"))
from lines_t1 import END, LINES, T, E  # noqa: E402
import beats_t1 as B  # noqa: E402
from audio1 import decode, add, write, SR  # noqa: E402


def S(n):
    x = decode(os.path.join(HERE, "sfx", n + ".mp3"))
    return x / max(1e-4, np.abs(x).max())


def bed(tr, x, t0, t1, g, xf=2.0, src_from=0.0, fade_in=1.0, fade_out=1.0):
    x = x[int(src_from * SR):]
    L, F = len(x), int(xf * SR)
    seg_ = np.zeros(int((t1 - t0) * SR) + 1, np.float32)
    pos = 0
    while pos < len(seg_):
        c = x.copy()
        if pos > 0:
            c[:F] *= np.linspace(0, 1, F)
        c[-F:] *= np.linspace(1, 0, F)
        j = min(len(seg_), pos + L)
        seg_[pos:j] += c[:j - pos]
        pos += L - F
    n_in, n_out = int(fade_in * SR), int(fade_out * SR)
    seg_[:n_in] *= np.linspace(0, 1, n_in)
    seg_[-n_out:] *= np.linspace(1, 0, n_out)
    add(tr, seg_, t0, g)


def voices(n):
    v = np.zeros(n, np.float32)
    op = os.path.join(HERE, "voice_offsets.json")   # a take opening with a gasp starts that much before its slot
    offs = json.load(open(op)) if os.path.exists(op) else {}
    for a, b, who, text, fn in LINES:
        x = decode(os.path.join(HERE, "voices", fn + ".mp3"), ["loudnorm=I=-16:TP=-1.5"])
        x = x / max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, a - offs.get(fn, 0.0))
    return v


def effects(n):
    fx = np.zeros(n, np.float32)
    # the classroom: the glass trembles, a growing rumble; every phone screams; the dam bursts far away
    add(fx, S("glass_rumble"), B.T_GLASS - 0.3, 0.7, max_len=B.T_ALARM - B.T_GLASS + 1.5, fade_out=1.0)
    add(fx, S("phone_alerts"), B.T_ALARM, 0.75, max_len=6.0, fade_out=1.2)
    add(fx, S("dam_burst"), B.T_CRACK - 0.1, 0.95, max_len=8.0, fade_out=2.0)
    add(fx, S("stinger"), B.T_CLOCK - 0.05, 0.8, max_len=3.5, fade_out=1.0)
    # the tension underscore with the ticking clock runs from 12:00 to the black
    bed(fx, S("tension_clock"), B.T_CLOCK, B.T_BLACK, 0.22, fade_in=2.0, fade_out=0.3)
    # out of the class, down the corridor
    add(fx, S("class_panic"), B.T_STAND - 1.5, 0.6, max_len=8.0, fade_out=1.5)
    add(fx, S("corridor_run"), B.T_STAND + 5.0, 0.55, max_len=B.CUT - B.T_STAND - 5.0, fade_out=0.3)
    # the landing: my breath, the door, the extinguisher, the lock, daylight
    add(fx, S("my_breath"), B.CUT, 0.45, max_len=B.T_DOOR - B.CUT, fade_out=1.0)
    add(fx, S("door_bang"), B.CUT + 0.2, 0.8, max_len=4.0, fade_out=0.5)
    for h in B.HITS:
        add(fx, S("extinguisher_hit"), h - 0.05, 0.95, max_len=1.5, fade_out=0.2)
    add(fx, S("lock_break_door"), B.T_LOCK - 0.05, 0.9, max_len=4.0, fade_out=0.8)
    # the roof: wind and sirens, the far roar of the flood growing
    bed(fx, S("roof_wind"), B.T_DOOR + 0.2, B.T_BLACK, 0.4, fade_in=0.8, fade_out=1.0)
    bed(fx, S("flood_roar"), B.T_DOOR + 0.5, B.T_BLACK, 0.5, fade_in=4.0, fade_out=0.5)
    add(fx, S("phone_ring"), B.T_RING, 0.7, max_len=B.T_EAR - B.T_RING + 0.3, fade_out=0.2)
    add(fx, S("footsteps_roof"), B.T_BACK, 0.75, max_len=5.0, fade_out=0.6)
    add(fx, S("stinger"), B.T_BLACK - 0.1, 0.8, max_len=4.0, fade_out=1.5)
    fx[int((B.T_BLACK + 3.5) * SR):] *= 0.0
    return fx


def tracks():
    n = int((END + 0.5) * SR)
    v = voices(n)
    fx = effects(n)
    idx = np.arange(n)
    duck = np.ones(n, np.float32)
    for a, b, who, text, fn in LINES:
        i, j = int(max(0.0, a - 0.1) * SR), int((b + 0.15) * SR)
        duck[i:j] = np.minimum(duck[i:j], 0.22)
    sm = int(0.08 * SR)
    c2 = np.concatenate([[0.0], np.cumsum(duck, dtype=np.float64)])
    lo, hi = np.maximum(idx - sm, 0), np.minimum(idx + sm, n)
    duck = ((c2[hi] - c2[lo]) / (hi - lo)).astype(np.float32)
    return v, fx, fx * duck


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    v, fx_raw, fx = tracks()
    write(os.path.join(HERE, "out", "t1_fx.wav"), fx_raw)
    write(os.path.join(HERE, "out", "t1_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "t1_voice.wav"), v)
    for a, b, who, text, fn in LINES:
        i, j = int(a * SR), int(b * SR)
        r = np.sqrt((fx[i:j] ** 2).mean()) + 1e-9
        print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / r + 1e-9), 1))
    print("ok", len(v) / SR)
