"""Sound for «پرواز بی‌بازگشت ۲»: the ElevenLabs voices exactly as generated (loudness-matched only) + ElevenLabs
effects placed on their beats, effects ducked under every line.
    python3 audio_f2.py -> out/f2_mix.wav, out/f2_fx.wav, out/f2_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, "ep1"))
from lines_f2 import END, LINES, T, E  # noqa: E402
import beats2 as B  # noqa: E402
from audio1 import decode, add, write, SR  # noqa: E402


def S(n):
    p = os.path.join(HERE, "sfx", n + ".mp3")
    x = decode(p)
    return x / max(1e-4, np.abs(x).max())


def bed(tr, x, t0, t1, g, xf=2.0, src_from=0.0, fade_in=1.0, fade_out=1.0):
    x = x[int(src_from * SR):]
    L, F = len(x), int(xf * SR)
    seg_ = np.zeros(int((t1 - t0) * SR) + 1, np.float32)
    pos = 0
    ramp_in, ramp_out = np.linspace(0, 1, F), np.linspace(1, 0, F)
    while pos < len(seg_):
        c = x.copy()
        if pos > 0:
            c[:F] *= ramp_in
        c[-F:] *= ramp_out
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
    # 1 the flooded cabin: ringing ears, the water, the hull groaning
    add(fx, S("ear_ringing"), 0.0, 0.8, max_len=8.0, fade_out=2.0)
    bed(fx, S("cabin_water"), 1.5, B.CUT1, 0.55, fade_in=3.0, fade_out=0.3)
    add(fx, S("hull_creak"), 2.0, 0.6, max_len=15.0, fade_out=3.0)
    add(fx, S("hull_creak"), B.S_SLIDE + 3.0, 0.45, src_from=4.0, max_len=10.0, fade_out=2.0)
    # 2 up the aisle: the slide inflates, people get out
    add(fx, S("slide_inflate"), B.T_INFL - 0.2, 0.85, max_len=6.0, fade_out=1.0)
    bed(fx, S("evac_crowd"), B.T_INFL + 0.5, B.CUT1, 0.45, fade_in=1.5, fade_out=0.3)
    add(fx, S("slide_down"), B.T_INFL + 3.0, 0.5, max_len=5.0, fade_out=0.5)
    add(fx, S("slide_down"), E("06_kaveh_ok") - 1.0, 0.4, max_len=5.0, fade_out=0.5)
    add(fx, S("breeze_palms"), B.T_DOOR_OUT - 0.5, 0.5, fade_in=1.0, max_len=B.CUT1 - B.T_DOOR_OUT + 0.5, fade_out=0.2)
    # 3-5 the beach by day: waves, wind, the survivors murmuring, the smoking engine
    bed(fx, S("waves"), B.CUT1, B.CUT2, 0.45, fade_in=0.3, fade_out=0.3)
    bed(fx, S("breeze_palms"), B.CUT1, B.CUT2, 0.3, fade_in=0.3, fade_out=0.3, src_from=3.0)
    bed(fx, S("beach_crowd"), B.CUT1, T("15_arian_notny") - 4.0, 0.3, fade_in=0.3, fade_out=3.0)
    bed(fx, S("engine_burn"), B.CUT1, T("11_sara_asphalt") - 4.0, 0.22, fade_in=0.3, fade_out=3.0)
    add(fx, S("footsteps_sand"), T("11_sara_asphalt") - 4.5, 0.55, max_len=4.0, fade_out=0.4)
    add(fx, S("sand_brush"), B.T_REVEAL, 0.8, max_len=3.0, fade_out=0.3)
    add(fx, S("sand_brush"), B.T_REVEAL + 1.0, 0.6, max_len=2.0, fade_out=0.3)
    add(fx, S("footsteps_sand"), T("15_arian_notny") - 5.0, 0.55, src_from=2.0, max_len=3.0, fade_out=0.4)
    add(fx, S("kneel_sand"), T("15_arian_notny") - 2.0, 0.7, max_len=3.0, fade_out=0.3)
    # 6 night: the fire, the jungle, the light on the hill, the generator, the radio
    bed(fx, S("campfire"), B.CUT2, B.T_BLACK, 0.5, fade_in=0.3, fade_out=0.5)
    bed(fx, S("night_jungle"), B.CUT2, B.T_BLACK, 0.4, fade_in=0.3, fade_out=0.5)
    bed(fx, S("waves"), B.CUT2, B.T_BLACK, 0.2, fade_in=0.3, fade_out=0.5, src_from=5.0)
    add(fx, S("floodlight_on"), B.T_LAMP - 0.1, 0.8, max_len=4.0, fade_out=0.8)
    add(fx, S("generator"), B.T_LAMP + 0.8, 0.5, max_len=12.0, fade_out=0.5)
    bed(fx, S("generator"), B.T_LAMP + 11.0, B.T_BLACK, 0.4, src_from=6.0, fade_in=1.0, fade_out=0.5)
    add(fx, S("radio_static"), B.T_RADIO, 0.75, max_len=4.0, fade_out=0.5)
    add(fx, S("radio_static"), T("22_radio_welcome") + 0.2, 0.18, src_from=1.0, max_len=E("22_radio_welcome") - T("22_radio_welcome"), fade_out=0.2)
    add(fx, S("radio_squelch"), E("22_radio_welcome") + 0.1, 0.7, max_len=2.0, fade_out=0.3)
    # 7 Bardia: the stinger when he turns to me, then silence on black
    add(fx, S("stinger"), B.T_BTURN + 1.0, 0.9, max_len=B.T_BLACK - B.T_BTURN - 0.6, fade_out=1.5)
    # the score: from the beach on (low), up at night, cut on black
    add(fx, S("score_island"), B.CUT1 + 3.0, 0.14, fade_in=4.0, max_len=B.CUT2 - B.CUT1 - 3.0, fade_out=3.0)
    add(fx, S("score_island"), B.CUT2, 0.3, src_from=40.0, fade_in=3.0, max_len=B.T_BLACK - B.CUT2, fade_out=0.3)
    fx[int((B.T_BLACK + 0.4) * SR):] = 0.0
    return fx


def tracks():
    n = int((END + 0.5) * SR)
    v = voices(n)
    fx = effects(n)
    k = int(0.25 * SR)
    idx = np.arange(n)
    c = np.concatenate([[0.0], np.cumsum(np.abs(v), dtype=np.float64)])
    env = (c[np.minimum(idx + k // 2, n)] - c[np.maximum(idx - k // 2, 0)]) / k
    duck = (1.0 - 0.8 * np.clip(env / (env.max() * 0.03 + 1e-6), 0, 1)).astype(np.float32)
    for a, b, who, text, fn in LINES:
        i, j = int(max(0.0, a - 0.1) * SR), int((b + 0.15) * SR)
        duck[i:j] = np.minimum(duck[i:j], 0.16)
    sm = int(0.08 * SR)
    c2 = np.concatenate([[0.0], np.cumsum(duck, dtype=np.float64)])
    lo, hi = np.maximum(idx - sm, 0), np.minimum(idx + sm, n)
    duck = ((c2[hi] - c2[lo]) / (hi - lo)).astype(np.float32)
    return v, fx, fx * duck


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    v, fx_raw, fx = tracks()
    write(os.path.join(HERE, "out", "f2_fx.wav"), fx_raw)
    write(os.path.join(HERE, "out", "f2_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "f2_voice.wav"), v)
    for a, b, who, text, fn in LINES:
        i, j = int(a * SR), int(b * SR)
        r = np.sqrt((fx[i:j] ** 2).mean()) + 1e-9
        print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / r + 1e-9), 1))
    print("ok", len(v) / SR)
