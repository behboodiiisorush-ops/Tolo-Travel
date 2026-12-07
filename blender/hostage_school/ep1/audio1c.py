"""Sound for scene 1 v3 (POV through Arian), 70 s: the v2 effects (audio1b, 0-36 s) + Arian's own breathing close to
the mic + the 36-70 s effects (footsteps in the corridor, the handle, the door kicked in, the kids standing up, the
teacher falling, the radio, the big one's slow steps, heartbeat) — all ElevenLabs effects.
Voices: the user records them (voice_script_s1c.md -> voices/<fn>.mp3); every line whose file exists is placed at its
time, loudness-matched, and the effects duck under it.
    out/s1c_mix.wav (voices + effects)   out/s1c_fx.wav (effects only)   out/s1c_voice.wav"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lines1c import END, BOOM, KICK, LINES  # noqa: E402
from audio1 import decode, add, S, lead, write, SR  # noqa: E402
import audio1b  # noqa: E402


def voices(n):
    """The user's own take (voices/user_take/<fn>.wav, exactly as recorded: one common gain for all lines, no
    per-line loudness change); a line missing there falls back to voices/<fn>.mp3 (loudness-matched)."""
    v = np.zeros(n, np.float32)
    from lines1c import USER_START
    ut = os.path.join(HERE, "voices", "user_take")
    have = [fn for fn in USER_START if os.path.exists(os.path.join(ut, fn + ".wav"))]
    if have:
        xs = {fn: decode(os.path.join(ut, fn + ".wav")) for fn in have}
        g = 1.0 / (8 * np.median([np.sqrt((x ** 2).mean()) for x in xs.values()]))
        for fn, x in xs.items():
            a = USER_START[fn]
            y = x * g
            if fn == "01_daniel_quake":                 # the blast cuts Daniel off
                k = int((BOOM + 0.08 - a) * SR)
                y = y[:k].copy()
                f = int(0.04 * SR)
                y[-f:] *= np.linspace(1, 0, f)
            add(v, y, a)
        print("user take:", len(have), "lines, gain", round(float(g), 2))
    for a, b, who, text, fn in LINES:
        if fn in have:
            continue
        p = os.path.join(HERE, "voices", fn + ".mp3")
        if not os.path.exists(p):
            print("no voice yet:", fn)
            continue
        x = decode(p, ["loudnorm=I=-16:TP=-1.5"])
        x /= max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, max(0.0, a - lead(x)))
    return v


def effects(n):
    _, fx0 = audio1b.tracks()                        # 0-36 s, already ducked under the old lines
    fx = np.zeros(n, np.float32)
    fx[:len(fx0)] += fx0[:n]
    br = np.zeros(n, np.float32)                      # my breathing
    add(br, S("pov_gasp"), BOOM + 0.3, 0.75, max_len=2.6, fade_out=0.8)
    add(br, S("pov_panting"), 4.6, 0.6, fade_in=0.6, max_len=17.4, fade_out=0.8)
    add(br, S("pov_gasp"), 21.4, 0.35, src_from=1.0, max_len=2.2, fade_in=0.2, fade_out=0.6)
    add(br, S("pov_hold_breath"), 23.2, 0.85, fade_in=0.4, max_len=KICK - 23.2, fade_out=0.3)
    add(br, S("pov_gasp"), KICK + 0.1, 0.7, max_len=2.4, fade_out=0.8)
    add(br, S("pov_panting"), 43.0, 0.5, fade_in=0.8, max_len=21.0, fade_out=1.0)
    add(br, S("pov_hold_breath"), 63.8, 0.5, fade_in=0.4, max_len=END - 63.8, fade_out=0.8)
    # 36-70 s
    add(fx, S("hiding_breath"), 35.5, 0.25, src_from=4.0, fade_in=0.5, max_len=KICK - 35.5, fade_out=0.3)
    add(fx, S("corridor_boots"), 35.9, 0.7, fade_in=0.6, max_len=4.0, fade_out=0.3)
    add(fx, S("handle_rattle"), 38.5, 0.9, max_len=1.4, fade_out=0.3)
    add(fx, S("door_kick"), KICK - 0.08, 1.0, max_len=4.0, fade_out=0.8)
    add(fx, S("hook_impact"), KICK - 0.05, 0.4, max_len=2.0, fade_out=1.0)
    add(fx, S("corridor_boots"), KICK + 0.2, 0.55, src_from=2.0, max_len=2.0, fade_out=0.5)
    add(fx, S("kids_stand"), 43.0, 0.7, max_len=5.0, fade_out=1.0)
    add(fx, S("teacher_fall"), 50.0, 0.95, max_len=3.5, fade_out=0.6)
    add(fx, S("screams"), 50.1, 0.2, src_from=1.0, max_len=1.5, fade_out=0.5)
    add(fx, S("radio_squelch"), 58.3, 0.6, max_len=0.6, fade_out=0.1)          # press...
    add(fx, S("radio_squelch"), 62.0, 0.6, src_from=4.0, max_len=1.0, fade_out=0.2)   # ...release
    add(fx, S("a1_steps"), 62.2, 0.85, max_len=3.6, fade_out=0.4)
    add(fx, S("heartbeat"), 61.5, 0.4, fade_in=1.0, max_len=END - 61.5, fade_out=1.0)
    add(fx, S("music_tension"), 36.0, 0.22, src_from=22.0, fade_in=0.5, max_len=8.0, fade_out=1.5)   # (30 s clip)
    add(fx, S("music_tension"), 42.5, 0.22, src_from=2.0, fade_in=1.5, max_len=END - 42.5, fade_out=1.5)
    add(fx, S("whoosh"), END - 2.3, 0.6, max_len=2.0, fade_out=0.8)              # the question card
    return fx + br


def tracks():
    n = int((END + 0.5) * SR)
    v = voices(n)
    fx = effects(n)
    k = int(0.25 * SR)
    c = np.concatenate([[0.0], np.cumsum(np.abs(v), dtype=np.float64)])
    idx = np.arange(n)
    env = (c[np.minimum(idx + k // 2, n)] - c[np.maximum(idx - k // 2, 0)]) / k
    # every line ducks the effects fully, whispers too (scaled to a quiet line, not to the loudest shout)
    duck = 1.0 - 0.9 * np.clip(env / (env.max() * 0.03 + 1e-6), 0, 1) if env.max() > 0 else 1.0
    duck = np.broadcast_to(duck, (n,)).copy()
    for a, b, who, text, fn in LINES:                # and stays down through a line's own pauses
        i, j = int(max(0.0, a - 0.1) * SR), int((b + 0.15) * SR)
        duck[i:j] = np.minimum(duck[i:j], 0.12)
    sm = int(0.08 * SR)                              # smooth the edges
    c2 = np.concatenate([[0.0], np.cumsum(duck, dtype=np.float64)])
    duck = ((c2[np.minimum(idx + sm, n)] - c2[np.maximum(idx - sm, 0)]) / (np.minimum(idx + sm, n) - np.maximum(idx - sm, 0))).astype(np.float32)
    return v, fx, fx * duck


if __name__ == "__main__":
    v, fx_raw, fx = tracks()
    write(os.path.join(HERE, "out", "s1c_fx.wav"), fx_raw)
    write(os.path.join(HERE, "out", "s1c_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "s1c_voice.wav"), v)
    for a, b in ((0, 3), (3, 6), (6, 14), (14, 22), (22, 36), (36, 40.5), (40.5, 52), (52, 62), (62, 70)):
        i, j = int(a * SR), int(b * SR)
        print("fx rms", a, b, round(20 * np.log10(np.sqrt((fx_raw[i:j] ** 2).mean()) + 1e-9), 1))
