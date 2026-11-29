"""Sound for scene 1 v2 «حمله»: ElevenLabs voices (exactly as generated, loudness-matched) and ElevenLabs effects;
effects ~13 dB under every line. -> out/s1b_mix.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1b import LINES, END, BOOM  # noqa: E402
from audio1 import decode, add, S, lead, write, SR  # noqa: E402


def tracks():
    n = int((END + 0.5) * SR)
    v = np.zeros(n, np.float32)
    for a, b, who, text, fn in LINES:
        x = decode(os.path.join(HERE, "voices", fn + ".mp3"), ["loudnorm=I=-16:TP=-1.5"])
        x /= max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, max(0.0, a - lead(x)))
    fx = np.zeros_like(v)
    room = S("classroom")
    add(fx, room, 0.0, 0.3, max_len=BOOM, fade_out=0.05)                       # the ordinary class, cut by the blast
    add(fx, S("chalk"), 0.0, 0.35, max_len=BOOM, fade_out=0.05)
    boom = S("explosion_class")
    add(fx, boom, BOOM - 0.02, 1.0, max_len=9.0, fade_out=2.0)
    add(fx, S("hook_impact"), BOOM - 0.02, 0.55, max_len=3.0, fade_out=1.5)
    add(fx, S("tinnitus"), BOOM + 0.4, 0.22, fade_in=0.3, max_len=3.5, fade_out=1.5)
    add(fx, S("screams"), BOOM + 0.35, 0.55, max_len=3.0, fade_out=0.8)         # inside (B)
    add(fx, S("suvs_race"), 6.0, 0.8, fade_in=0.4, max_len=5.2, fade_out=0.6)    # outside (C)
    add(fx, S("screams"), 11.0, 0.18, src_from=3.0, max_len=3.0, fade_in=0.3, fade_out=0.5)
    add(fx, S("car_doors_boots"), 14.0, 0.75, max_len=8.0, fade_out=0.8)          # E, F
    add(fx, S("heartbeat_riser"), 16.0, 0.4, fade_in=1.0, max_len=6.0)
    add(fx, S("screams"), 22.0, 0.3, src_from=5.0, max_len=2.0, fade_out=0.6)
    add(fx, S("hiding_breath"), 25.0, 0.3, fade_in=0.8, max_len=END - 25.0 + 0.5, fade_out=1.0)
    add(fx, S("music_tension"), 14.0, 0.22, fade_in=2.0, max_len=END - 14.0 + 0.5, fade_out=1.0)
    k = int(0.25 * SR)                                                             # moving average (fast)
    c = np.concatenate([[0.0], np.cumsum(np.abs(v), dtype=np.float64)])
    idx = np.arange(len(v))
    env = (c[np.minimum(idx + k // 2, len(v))] - c[np.maximum(idx - k // 2, 0)]) / k
    duck = 1.0 - 0.78 * np.clip(env / (env.max() * 0.15 + 1e-6), 0, 1)
    return v, fx * duck


if __name__ == "__main__":
    v, fx = tracks()
    write(os.path.join(HERE, "out", "s1b_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "s1b_voice.wav"), v)
    print("ok", len(v) / SR)
