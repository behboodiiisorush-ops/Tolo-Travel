"""Sound for scene 1 v3 (POV through Arian): the v2 mix (audio1b) + Arian's own breathing, close to the mic
(ElevenLabs effects: the gasp at the blast, panting at the window, held breath under the desk), ducked under the
lines like every effect. -> out/s1c_mix.wav, out/s1c_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1b import END, BOOM  # noqa: E402
from audio1 import add, S, write, SR  # noqa: E402
import audio1b  # noqa: E402


def tracks():
    v, fx = audio1b.tracks()
    br = np.zeros_like(v)
    add(br, S("pov_gasp"), BOOM + 0.3, 0.75, max_len=2.6, fade_out=0.8)                 # the gasp after the blast
    add(br, S("pov_panting"), 4.6, 0.6, fade_in=0.6, max_len=17.4, fade_out=0.8)        # panting at the window
    add(br, S("pov_gasp"), 21.4, 0.35, src_from=1.0, max_len=2.2, fade_in=0.2, fade_out=0.6)
    add(br, S("pov_hold_breath"), 23.2, 0.85, fade_in=0.4, max_len=END - 23.2 + 0.5, fade_out=1.0)
    k = int(0.25 * SR)
    c = np.concatenate([[0.0], np.cumsum(np.abs(v), dtype=np.float64)])
    idx = np.arange(len(v))
    env = (c[np.minimum(idx + k // 2, len(v))] - c[np.maximum(idx - k // 2, 0)]) / k
    duck = 1.0 - 0.7 * np.clip(env / (env.max() * 0.15 + 1e-6), 0, 1)
    return v, fx + br * duck


if __name__ == "__main__":
    v, fx = tracks()
    write(os.path.join(HERE, "out", "s1c_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "s1c_voice.wav"), v)
    from lines1b import LINES
    for a, b, who, text, fn in LINES:
        i, j = int(a * SR), int(b * SR)
        print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / np.sqrt((fx[i:j] ** 2).mean())), 1))
    for a, b in ((3, 6), (6, 14), (14, 22), (22, 27), (27, 36)):
        i, j = int(a * SR), int(b * SR)
        print("fx rms", a, b, round(20 * np.log10(np.sqrt((fx[i:j] ** 2).mean())), 1))
