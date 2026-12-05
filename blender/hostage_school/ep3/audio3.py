"""Sound for ep3 «پدر» (70 s POV): ElevenLabs voices (one fixed voice per character, voices/<fn>.mp3, only
loudness-matched) + ElevenLabs effects (ep3/sfx and the ep1/ep2 libraries) + Arian's breathing; effects fully ducked
under every line.   out/s3_mix.wav (voices + effects)   out/s3_fx.wav (effects only)   out/s3_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(os.path.dirname(HERE), "ep1")
sys.path.insert(0, HERE)
sys.path.insert(1, EP1)
from lines3 import END, LINES, STEPS  # noqa: E402
from audio1 import decode, add, write, SR, S as S1  # noqa: E402


def S(n):
    p = os.path.join(HERE, "sfx", n + ".mp3")
    if not os.path.exists(p):
        p = os.path.join(os.path.dirname(HERE), "ep2", "sfx", n + ".mp3")
    if not os.path.exists(p):
        return S1(n)
    x = decode(p)
    return x / max(1e-4, np.abs(x).max())


def voices(n):
    v = np.zeros(n, np.float32)
    for a, b, who, text, fn in LINES:
        p = os.path.join(HERE, "voices", fn + ".mp3")
        if not os.path.exists(p):
            print("no voice yet:", fn)
            continue
        x = decode(p, ["loudnorm=I=-16:TP=-1.5"])
        x = x / max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, a)
    return v


def effects(n):
    fx = np.zeros(n, np.float32)
    br = np.zeros(n, np.float32)                       # my breathing, close
    add(br, S("pov_panting"), 0.0, 0.45, src_from=2.0, max_len=7.0, fade_out=0.8)
    add(br, S("pov_hold_breath"), 7.0, 0.55, fade_in=0.5, max_len=11.0, fade_out=0.8)
    add(br, S("pov_panting"), 18.0, 0.3, src_from=6.0, fade_in=1.0, max_len=13.0, fade_out=0.6)
    add(br, S("pov_gasp"), 30.6, 0.6, max_len=2.0, fade_out=0.6)
    add(br, S("pov_hold_breath"), 35.8, 0.5, fade_in=0.4, max_len=8.0, fade_out=0.3)
    add(br, S("pov_gasp"), 44.05, 0.7, max_len=2.0, fade_out=0.6)
    add(br, S("pov_panting"), 46.0, 0.4, src_from=4.0, fade_in=0.6, max_len=14.0, fade_out=0.8)
    add(br, S("pov_hold_breath"), 60.0, 0.6, fade_in=0.4, max_len=END - 60.0, fade_out=0.8)
    add(fx, S("sneak_steps"), 7.0, 0.7, src_from=1.0, fade_in=0.3, max_len=6.4, fade_out=0.5)
    add(fx, S("yard_air"), 12.5, 0.55, fade_in=1.5, max_len=31.7, fade_out=0.25)
    add(fx, S("pulled_down"), 43.9, 1.0, max_len=3.0, fade_out=0.5)
    add(fx, S("sneak_steps"), 40.6, 0.35, src_from=6.0, fade_in=0.3, max_len=3.2, fade_out=0.3)   # the teacher coming
    add(fx, S("stairs_boots"), STEPS, 0.8, fade_in=0.6, max_len=END - STEPS - 2.4, fade_out=1.2)
    add(fx, S("heartbeat"), 30.0, 0.32, fade_in=1.5, max_len=14.0, fade_out=0.4)
    add(fx, S("heartbeat"), 58.5, 0.4, fade_in=1.5, max_len=END - 58.5, fade_out=1.0)
    add(fx, S("music_tension"), 0.0, 0.2, src_from=10.0, fade_in=0.5, max_len=14.0, fade_out=2.0)
    add(fx, S("music_tension"), 19.0, 0.2, src_from=0.0, fade_in=2.0, max_len=25.0, fade_out=0.3)
    add(fx, S("music_tension"), 46.0, 0.22, src_from=14.0, fade_in=1.5, max_len=END - 46.0, fade_out=1.5)
    add(fx, S("whoosh"), END - 2.3, 0.6, max_len=2.0, fade_out=0.8)
    return fx + br


def tracks():
    n = int((END + 0.5) * SR)
    v = voices(n)
    fx = effects(n)
    k = int(0.25 * SR)
    idx = np.arange(n)
    c = np.concatenate([[0.0], np.cumsum(np.abs(v), dtype=np.float64)])
    env = (c[np.minimum(idx + k // 2, n)] - c[np.maximum(idx - k // 2, 0)]) / k
    duck = (1.0 - 0.9 * np.clip(env / (env.max() * 0.03 + 1e-6), 0, 1)) if env.max() > 0 else np.ones(n)
    duck = duck.astype(np.float32)
    for a, b, who, text, fn in LINES:
        if os.path.exists(os.path.join(HERE, "voices", fn + ".mp3")):
            i, j = int(max(0.0, a - 0.1) * SR), int((b + 0.15) * SR)
            duck[i:j] = np.minimum(duck[i:j], 0.12)
    sm = int(0.08 * SR)
    c2 = np.concatenate([[0.0], np.cumsum(duck, dtype=np.float64)])
    lo, hi = np.maximum(idx - sm, 0), np.minimum(idx + sm, n)
    duck = ((c2[hi] - c2[lo]) / (hi - lo)).astype(np.float32)
    return v, fx, fx * duck


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    v, fx_raw, fx = tracks()
    write(os.path.join(HERE, "out", "s3_fx.wav"), fx_raw)
    if np.abs(v).max() > 0:
        write(os.path.join(HERE, "out", "s3_mix.wav"), v + fx)
        write(os.path.join(HERE, "out", "s3_voice.wav"), v)
        for a, b, who, text, fn in LINES:
            i, j = int(a * SR), int(b * SR)
            r = np.sqrt((fx[i:j] ** 2).mean()) + 1e-9
            print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / r + 1e-9), 1))
    print("ok", len(v) / SR)
