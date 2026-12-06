"""Sound for «پرواز بی‌بازگشت»: ElevenLabs voices exactly as generated (loudness-matched only) + ElevenLabs effects,
each placed on the frame its action happens (beats.py), effects ducked under every line.
    python3 audio_f.py -> out/f_mix.wav (voices + effects), out/f_fx.wav (effects only), out/f_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, "ep1"))
from lines_f import END, LINES, T, E  # noqa: E402
import beats as B  # noqa: E402
from audio1 import decode, add, write, SR  # noqa: E402


def S(n):
    for d in (os.path.join(HERE, "sfx"), os.path.join(ROOT, "ep3", "sfx"), os.path.join(ROOT, "ep2", "sfx"),
              os.path.join(ROOT, "ep1", "sfx")):
        p = os.path.join(d, n + ".mp3")
        if os.path.exists(p):
            x = decode(p)
            return x / max(1e-4, np.abs(x).max())
    raise FileNotFoundError(n)


def bed(tr, x, t0, t1, g, xf=2.0, src_from=0.0, fade_in=1.0, fade_out=1.0):
    """Loop a clip from t0 to t1 with crossfades."""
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
        # the user (2026-12-06): the captain must really come out of the cabin speaker -> a light PA colour
        # (band-limited, a short metal/cabin echo), kept clear; everyone else exactly as ElevenLabs made them
        pa = ["highpass=f=280", "lowpass=f=4200", "equalizer=f=1800:t=q:w=1.2:g=4",
              "aecho=0.85:0.5:28|61:0.22|0.12"] if who == "captain" else []
        x = decode(os.path.join(HERE, "voices", fn + ".mp3"), pa + ["loudnorm=I=-16:TP=-1.5"])
        x = x / max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, a)
    return v


def effects(n):
    fx = np.zeros(n, np.float32)
    # the plane: take-off roll, gear, cruise drone, the turn, the flame-out, the dive, the impact
    add(fx, S("takeoff_roll"), 0.0, 0.95, fade_in=0.3, max_len=15.0, fade_out=4.0)
    add(fx, S("gear_up"), 9.4, 0.7, max_len=8.0, fade_out=1.5)
    bed(fx, S("cabin_drone"), 11.0, T("29_captain_empty") + 2.0, 0.42, fade_in=3.0)
    add(fx, S("bank_turn"), B.T_TURN - 0.5, 0.75, fade_in=0.5, max_len=12.0, fade_out=2.0)
    bed(fx, S("fuel_alarm"), B.T_ALARM, B.T_IMPACT, 0.32, xf=0.5, fade_in=0.05, fade_out=0.1)
    add(fx, S("engine_flameout"), T("29_captain_empty") + 1.0, 0.9, max_len=14.0, fade_out=2.0)
    bed(fx, S("descent"), T("29_captain_empty") + 5.0, B.T_IMPACT, 0.75, fade_in=3.0, fade_out=0.1)
    bed(fx, S("crash_screams"), B.T_BRACE + 1.2, B.T_IMPACT, 0.6, fade_in=1.5, fade_out=0.1)
    add(fx, S("impact"), B.T_IMPACT - 0.05, 1.0, max_len=3.2, fade_out=1.6)
    add(fx, S("crash_water"), B.T_IMPACT, 0.9, max_len=3.4, fade_out=1.2)
    # the dive (the user: plane, crash, women and children screaming, oxygen masks, breathing in the mask)
    T_DROP = E("29_captain_empty") + 0.9
    bed(fx, S("dive_rattle"), B.T_DESCENT + 2.0, B.T_IMPACT, 0.5, fade_in=2.5, fade_out=0.1)
    add(fx, S("oxygen_masks"), T_DROP - 0.1, 0.85, max_len=5.0, fade_out=1.0)
    add(fx, S("women_scream"), T_DROP + 0.3, 0.42, max_len=6.0, fade_out=1.5)
    add(fx, S("kids_scream"), T_DROP + 1.2, 0.36, max_len=7.0, fade_out=2.0)
    bed(fx, S("women_scream"), E("33_captain_brace") - 0.4, B.T_IMPACT, 0.55, fade_in=1.0, fade_out=0.1, src_from=2.0)
    bed(fx, S("kids_scream"), E("33_captain_brace") - 0.2, B.T_IMPACT, 0.5, fade_in=1.0, fade_out=0.1)
    add(fx, S("mask_breath"), B.T_BRACE - 1.2, 0.7, max_len=B.T_IMPACT - B.T_BRACE + 1.2, fade_in=0.2, fade_out=0.1)
    # the cabin: PA chimes before the captain speaks, the cart, the seatbelt sign
    for fn in ("01_captain_welcome", "15_captain_ny", "29_captain_empty", "33_captain_brace"):
        add(fx, S("pa_chime"), T(fn) - 1.7, 0.55, max_len=2.0, fade_out=0.4)
    add(fx, S("cart_roll"), B.T_CART0 + 0.3, 0.55, max_len=4.4, fade_out=0.6)
    add(fx, S("cart_roll"), B.T_BACK0 + 0.2, 0.45, src_from=1.0, max_len=3.8, fade_out=0.8)
    add(fx, S("seatbelt_ding"), B.T_DING, 0.75, max_len=2.5, fade_out=0.5)
    # the knife, the grab, the door
    add(fx, S("knife_open"), B.T_BUP + 1.0, 0.9, max_len=1.5)
    add(fx, S("aisle_boots"), B.T_BUP + 1.4, 0.55, max_len=2.4, fade_out=0.4)
    add(fx, S("woman_scream"), B.T_GRAB - 0.1, 0.9, max_len=2.6, fade_out=0.6)
    add(fx, S("screams"), B.T_GRAB + 0.2, 0.55, max_len=6.0, fade_out=2.0)
    add(fx, S("aisle_boots"), B.T_KUP + 1.6, 0.45, src_from=3.0, max_len=2.0, fade_out=0.4)
    add(fx, S("door_knock_unlock"), B.T_DOOR - 1.6, 0.85, max_len=3.2, fade_out=0.4)
    add(fx, S("aisle_boots"), T("19_bardia_sit") - 0.3, 0.5, src_from=6.0, max_len=1.6, fade_out=0.3)
    add(fx, S("seat_shove"), E("19_bardia_sit") + 0.6, 0.65, max_len=2.5, fade_out=0.4)
    # the fight
    add(fx, S("punch_fall"), B.T_PUNCH - 0.25, 1.0, max_len=4.5, fade_out=0.8)
    add(fx, S("screams"), B.T_PUNCH, 0.5, src_from=0.5, max_len=4.0, fade_out=1.5)
    add(fx, S("knife_clatter"), B.T_KNIFE_LAND - 0.9, 0.95, max_len=3.0, fade_out=0.5)
    add(fx, S("aisle_boots"), B.T_KNIFE_LAND + 1.5, 0.55, src_from=8.0, max_len=4.5, fade_out=0.5)
    add(fx, S("tackle"), B.T_TACKLE - 0.1, 1.0, max_len=5.0, fade_out=1.0)
    # my body: breath and heartbeat when it gets close
    for t0, g, ln in ((B.T_GRAB + 0.5, 0.35, 8.0), (B.T_KNIFE_LAND, 0.45, 12.0), (B.T_DESCENT + 2.0, 0.4, 22.0)):
        add(fx, S("pov_panting"), t0, g, src_from=1.0, fade_in=0.6, max_len=ln, fade_out=1.0)
    add(fx, S("heartbeat"), B.T_KNIFE_LAND + 0.5, 0.4, fade_in=1.0, max_len=13.0, fade_out=1.5)
    add(fx, S("heartbeat"), B.T_BRACE - 4.0, 0.45, fade_in=1.0, max_len=B.T_IMPACT - B.T_BRACE + 4.0, fade_out=0.1)
    # under it all: a low tension bed from the moment he stands up
    # the score (the user: «با هیجان باشه»): its climax (50 s in) lands on the dive, cut hard on the impact
    t_score = B.T_DESCENT - 50.0
    bed(fx, S("music_tension"), B.T_BUP - 0.5, t_score + 3.0, 0.16, fade_in=3.0, fade_out=3.0)
    add(fx, S("score_hijack"), t_score, 0.34, fade_in=2.5, max_len=B.T_IMPACT - t_score, fade_out=0.05)
    # silence after the impact (only the question card)
    fx[int((B.T_IMPACT + 3.2) * SR):] = 0.0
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
    write(os.path.join(HERE, "out", "f_fx.wav"), fx_raw)
    write(os.path.join(HERE, "out", "f_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "f_voice.wav"), v)
    for a, b, who, text, fn in LINES:
        i, j = int(a * SR), int(b * SR)
        r = np.sqrt((fx[i:j] ** 2).mean()) + 1e-9
        print(fn, round(20 * np.log10(np.sqrt((v[i:j] ** 2).mean()) / r + 1e-9), 1))
    print("ok", len(v) / SR)
