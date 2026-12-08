"""Sound for «آخرین صندلی»: the ElevenLabs voices exactly as generated (loudness-matched only) + ElevenLabs effects on
their beats, effects ducked under every line.   python3 audio_ls.py -> out/ls_mix.wav, out/ls_fx.wav, out/ls_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "hostage_school", "ep1"))
from lines_ls import (END, LINES, CUT, T_ZIP, T_DOOR, T_BLOCK, T_SHUT, T_GO, T_GLASS, T_POCKET, T_BLACK,  # noqa: E402
                      T_LEAVE)
from audio1 import decode, add, write, SR  # noqa: E402


def S(n):
    x = decode(os.path.join(HERE, "sfx", n + ".mp3"))
    return x / max(1e-4, np.abs(x).max())


def bed(tr, x, t0, t1, g, xf=2.0, fade_in=1.0, fade_out=1.0):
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
    for a, b, who, text, fn in LINES:
        x = decode(os.path.join(HERE, "voices", fn + ".mp3"), ["loudnorm=I=-16:TP=-1.5"])
        x = x / max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, a)
    return v


def effects(n):
    fx = np.zeros(n, np.float32)
    # home: the room (far sirens through the window), the zip, the front door
    bed(fx, S("home_room"), 0.0, CUT, 0.35, fade_in=0.3, fade_out=0.2)
    add(fx, S("zipper"), T_ZIP - 0.1, 0.8, max_len=2.0, fade_out=0.3)
    add(fx, S("footsteps"), T_LEAVE + 0.5, 0.45, max_len=CUT - T_LEAVE - 0.5, fade_out=0.2)
    add(fx, S("apt_door"), T_DOOR - 0.15, 0.8, max_len=3.0, fade_out=0.4)
    # the street at the bus
    bed(fx, S("street"), CUT, T_BLACK + 1.0, 0.5, fade_in=0.05, fade_out=1.5)
    add(fx, S("footsteps"), CUT, 0.55, max_len=6.0, fade_out=0.8)
    add(fx, S("stinger"), T_BLOCK - 0.05, 0.85, max_len=3.5, fade_out=1.0)
    add(fx, S("bus_door"), T_SHUT - 0.2, 0.85, max_len=3.0, fade_out=0.5)
    add(fx, S("bus_leave"), T_GO - 0.3, 0.8, max_len=12.0, fade_out=4.0)
    add(fx, S("hand_glass"), T_GLASS + 0.1, 0.8, max_len=1.5, fade_out=0.2)
    bed(fx, S("sad_pad"), T_GO, T_BLACK + 4.0, 0.3, fade_in=3.0, fade_out=2.0)
    add(fx, S("paper"), T_POCKET + 0.2, 0.8, max_len=2.5, fade_out=0.4)
    add(fx, S("stinger"), T_BLACK - 0.1, 0.6, max_len=4.0, fade_out=1.5)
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
    write(os.path.join(HERE, "out", "ls_fx.wav"), fx_raw)
    write(os.path.join(HERE, "out", "ls_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "ls_voice.wav"), v)
    for a, b, who, text, fn in LINES:
        i, j = int(a * SR), int(b * SR)
        r = np.sqrt((fx[i:j] ** 2).mean()) + 1e-9
        print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / r + 1e-9), 1))
    print("ok", len(v) / SR)
