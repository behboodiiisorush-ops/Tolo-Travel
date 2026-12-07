"""Sound for ep2 «تماس» (70 s POV): the user's own voices (voices/<fn>.wav, cut from the user's take, used exactly as
recorded: one common gain, no per-line change, no filters — also not on the phone voice) + ElevenLabs effects (ep2/sfx
and the ep1 library) + Arian's breathing; effects fully ducked under every line.
    out/s2_mix.wav (voices + effects)   out/s2_fx.wav (effects only)   out/s2_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(os.path.dirname(HERE), "ep1")
sys.path.insert(0, HERE)
sys.path.insert(1, EP1)
from lines2 import END, LINES, SHOT_DOWN, RING  # noqa: E402
from audio1 import decode, add, write, SR, S as S1  # noqa: E402


def S(n):
    p = os.path.join(HERE, "sfx", n + ".mp3")
    if not os.path.exists(p):
        return S1(n)
    x = decode(p)
    return x / max(1e-4, np.abs(x).max())


def voices(n):
    v = np.zeros(n, np.float32)
    xs = {}
    for a, b, who, text, fn in LINES:
        p = os.path.join(HERE, "voices", fn + ".wav")
        if os.path.exists(p):
            xs[fn] = (a, decode(p))
        else:
            print("no voice yet:", fn)
    if xs:
        g = 1.0 / (8 * np.median([np.sqrt((x ** 2).mean()) for _, x in xs.values()]))
        for fn, (a, x) in xs.items():
            add(v, x * g, a)
    return v


def effects(n):
    fx = np.zeros(n, np.float32)
    br = np.zeros(n, np.float32)                       # my breathing, close
    add(br, S("pov_hold_breath"), 0.0, 0.6, max_len=3.4, fade_out=0.3)
    add(br, S("pov_gasp"), 3.3, 0.6, max_len=2.0, fade_out=0.6)
    add(br, S("pov_panting"), 5.0, 0.45, fade_in=0.8, max_len=20.0, fade_out=1.0)
    add(br, S("pov_hold_breath"), 24.5, 0.55, fade_in=0.5, max_len=16.0, fade_out=1.0)
    add(br, S("pov_panting"), 41.0, 0.4, src_from=4.0, fade_in=1.0, max_len=21.0, fade_out=0.6)
    add(br, S("pov_gasp"), SHOT_DOWN + 0.15, 0.6, max_len=2.2, fade_out=0.6)
    add(br, S("pov_panting"), SHOT_DOWN + 2.0, 0.45, fade_in=0.5, max_len=END - SHOT_DOWN - 2.0, fade_out=1.0)
    add(fx, S("classroom"), 0.0, 0.0)                  # (no class chatter in a hostage room)
    add(fx, S("daniel_desk_fall"), 3.25, 0.95, max_len=4.0, fade_out=0.8)
    add(fx, S("screams"), 3.4, 0.22, src_from=1.0, max_len=1.6, fade_out=0.5)
    add(fx, S("leader_steps"), 4.6, 0.7, max_len=4.6, fade_out=0.6)
    add(fx, S("phone_ring"), RING[0], 0.75, max_len=RING[1] - RING[0], fade_out=0.2)
    add(fx, S("call_end"), 39.0, 0.6, max_len=2.5, fade_out=0.3)
    add(fx, S("teacher_up"), 50.0, 0.8, max_len=4.5, fade_out=0.8)
    add(fx, S("gunshot_below"), SHOT_DOWN, 1.0, max_len=4.0, fade_out=1.0)
    add(fx, S("power_cut"), SHOT_DOWN + 0.25, 0.7, max_len=3.5, fade_out=1.0)
    add(fx, S("screams"), SHOT_DOWN + 0.15, 0.25, src_from=0.5, max_len=1.5, fade_out=0.6)
    add(fx, S("men_run_out"), 65.0, 0.75, max_len=4.5, fade_out=1.0)
    add(fx, S("heartbeat"), 25.5, 0.3, fade_in=1.5, max_len=14.0, fade_out=1.5)
    add(fx, S("music_tension"), 0.0, 0.2, src_from=10.0, fade_in=0.5, max_len=19.5, fade_out=2.0)
    add(fx, S("music_tension"), 40.0, 0.2, src_from=0.0, fade_in=2.0, max_len=22.0, fade_out=0.3)
    add(fx, S("music_tension"), SHOT_DOWN + 1.0, 0.24, src_from=18.0, fade_in=0.5, max_len=END - SHOT_DOWN - 1.0, fade_out=1.5)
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
        if os.path.exists(os.path.join(HERE, "voices", fn + ".wav")):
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
    write(os.path.join(HERE, "out", "s2_fx.wav"), fx_raw)
    if np.abs(v).max() > 0:
        write(os.path.join(HERE, "out", "s2_mix.wav"), v + fx)
        write(os.path.join(HERE, "out", "s2_voice.wav"), v)
        for a, b, who, text, fn in LINES:
            i, j = int(a * SR), int(b * SR)
            r = np.sqrt((fx[i:j] ** 2).mean()) + 1e-9
            print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / r + 1e-9), 1))
    print("ok", len(v) / SR)
