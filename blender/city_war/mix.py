"""Sound of «شهر در آتش»: the user's own voice lines + ElevenLabs effects (el/fx_*.mp3).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects)
Event times come from shots.json, written by scene.py (every muzzle flash + story times)."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD_SECONDS, KEY_OF  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
N = int((END + CARD_SECONDS) * SR)
S = json.load(open(os.path.join(HERE, "shots.json")))


def at(k, i=0):
    return KEY_OF[k][i]


def load(path, af=None, norm=True):
    flt = "aformat=channel_layouts=mono" + ("," + af if af else "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", flt, "-ac", "1", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x / max(1e-6, np.abs(x).max()) if norm else x


def fx(name, af=None):
    return load(os.path.join(EL, f"fx_{name}.mp3"), af)


def put(buf, x, t, gain=1.0, pan=0.0, length=None, fade=0.05):
    if length is not None:
        x = x[:int(length * SR)]
    x = x * gain
    nf = min(len(x) // 2, int(fade * SR))
    if nf:
        x[:nf] *= np.linspace(0, 1, nf)
        x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    j = min(buf.shape[0], i + len(x))
    if j > i:
        buf[i:j, 0] += x[:j - i] * (1 - max(0, pan))
        buf[i:j, 1] += x[:j - i] * (1 + min(0, pan))


def bed(buf, x, t0, t1, gain, pan=0.0):
    n, cf = int((t1 - t0) * SR), int(1.0 * SR)
    if n <= 0:
        return
    out = np.zeros(n + len(x), np.float32)
    i = 0
    while i < n:
        seg = x.copy()
        seg[:cf] *= np.linspace(0, 1, cf)
        seg[-cf:] *= np.linspace(1, 0, cf)
        out[i:i + len(seg)] += seg
        i += len(x) - cf
    put(buf, out[:n], t0, gain, pan, fade=1.5)


def shot_snippets():
    """single shots cut out of the ElevenLabs street-gunfire take (each starts on its own transient)."""
    x = fx("street_fire")
    env = np.convolve(np.abs(x), np.ones(240) / 240, mode="same")
    out, i, hop = [], int(0.05 * SR), int(0.01 * SR)
    while i < len(x) - int(0.5 * SR):
        a, b = env[i - hop:i].mean() + 1e-4, env[i:i + hop].mean()
        if b > 3 * a and b > 0.12:
            out.append(x[max(0, i - 120):i + int(0.45 * SR)].copy())
            i += int(0.25 * SR)
        else:
            i += hop
    return out or [x[:int(0.5 * SR)]]


def effects():
    b = np.zeros((N, 2), np.float32)
    total = END + CARD_SECONDS
    cs, ca, st = S["cut_stairs"], S["cut_alley"], S["street"]
    # ---- the flat
    put(b, fx("alert"), 0.35, 0.75, 0.25, length=S["phone_down"] - 0.35 + 0.15)
    put(b, fx("boom"), S["boom"] - 0.05, 1.0, length=7, fade=0.8)
    bed(b, fx("city_amb"), S["boom"] + 1.0, cs, 0.38)
    put(b, fx("radio_on"), at("news1") - 0.9, 0.45, 0.4)
    put(b, fx("street_fire"), at("me3") - 0.6, 0.55, 0.1, fade=0.4)
    put(b, fx("knock"), S["knock"], 0.85, 0.5)
    put(b, fx("knock"), S["knock"] + 1.4, 0.7, 0.5, length=S["door"] - S["knock"] - 1.4)
    put(b, fx("door_open"), S["door"] - 0.35, 0.8, 0.5)
    # ---- stairs + basement
    put(b, fx("stairs"), cs, 0.6, length=5.0, fade=0.4)
    bed(b, fx("basement_amb"), cs + 3.0, ca, 0.4)
    put(b, fx("cabinet"), at("rez4") - 1.5, 0.6, 0.3)
    put(b, fx("bolt"), S["rifle"] + 0.25, 0.75, 0.15)
    put(b, fx("lobby_smash"), S["armed"] - 1.2, 0.7, -0.2)
    put(b, fx("back_door"), S["back_door"] - 0.12, 0.9, 0.1)
    # ---- alley + street
    bed(b, fx("battle"), ca - 0.3, st - 1.5, 0.16)
    put(b, fx("alley_run"), ca - 0.2, 0.6, length=S["shot"] - ca + 0.4, fade=0.3)
    put(b, fx("alley_shot"), S["shot"] - 0.03, 1.0, -0.15)
    put(b, fx("alley_run"), at("me8") - 1.1, 0.6, length=st - at("me8") + 2.2, fade=0.3)
    bed(b, fx("battle"), st - 1.5, total - 1.0, 0.42)
    put(b, fx("impacts"), S["rez"] + 0.5, 0.7, 0.3)
    put(b, fx("impacts"), at("me9") - 0.5, 0.6, -0.2)
    put(b, fx("fall_slide"), S["f0_down"] + 0.05, 0.8, 0.15)
    put(b, fx("drag"), S["drag"][0], 0.75, -0.3, length=S["drag"][1] - S["drag"][0] + 0.3)
    put(b, fx("pickup"), S["pick"][1] - 1.3, 0.85, 0.35)
    pov = fx("pov_shot")
    for t in S["pov"]:
        put(b, pov, t - 0.01, 1.0, fade=0.01)
    # every enemy muzzle flash gets a real shot, quieter with distance
    snips = shot_snippets()
    cam = {"A": np.array([3.3, 3.8, 8.6]), "B": np.array([310.0, 0.0, 1.0]), "C": np.array([466.0, 1.0, 1.0])}
    for k, (t, who, x, y, z) in enumerate(S["shots"]):
        if who == "POV":
            continue
        p = "A" if t < cs else ("B" if t < ca else "C")
        d = float(np.linalg.norm(np.array([x, y, z]) - cam[p]))
        g = min(0.9, 6.0 / max(d, 4.0)) * (0.6 if p == "A" else 1.0)
        put(b, snips[k % len(snips)], t, g, float(np.clip((x - cam[p][0]) / 30, -0.6, 0.6)), fade=0.01)
    # ---- tension under it all, more at the end
    dr = fx("drone")
    bed(b, dr, S["boom"] + 2, at("n4") - 2, 0.1)
    bed(b, dr, at("n4") - 2, total, 0.24)
    fade = np.ones(N, np.float32)
    nf = int(1.0 * SR)
    fade[-nf:] = np.linspace(1, 0, nf)
    return b * fade[:, None]


def voices():
    b = np.zeros((N, 2), np.float32)
    duck = np.ones(N, np.float32)
    for key, who, _ in LINES:
        a = at(key)
        x = load(os.path.join(HERE, "voices", "clips", key + ".wav"), norm=False)
        put(b, x, a, 1.0, {"Arian": 0.12, "Rezaei": -0.12, "Stranger": -0.2, "Armed man": -0.15}.get(who, 0.0),
            fade=0.02)
        i, j = int((a - 0.15) * SR), int((a + len(x) / SR + 0.15) * SR)
        duck[max(0, i):j] = 10 ** (-13 / 20)                 # effects -13 dB under every line
    duck = np.convolve(duck, np.ones(4800) / 4800, mode="same").astype(np.float32)
    return b, duck


def write(path, data):
    data = data / max(1e-6, np.abs(data).max()) * 0.89
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), path], input=pcm.tobytes(), check=True)
    print(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fxb = effects()
    write(os.path.join(OUT, "sfx.wav"), fxb)
    vo, duck = voices()
    fxd = fxb * duck[:, None]

    def db(x):
        return 20 * np.log10(max(1e-9, float(np.sqrt(np.mean(x ** 2)))))
    g, worst = 0.6, 99.0
    for key, _, _ in LINES:
        i, j = int(at(key) * SR), int(at(key, 1) * SR)
        worst = min(worst, db(vo[i:j]) - db(fxd[i:j] * g))
    if worst < 12.0:
        g *= 10 ** ((worst - 12.0) / 20)
    print(f"effects gain {g:.3f}; worst speech-over-effects {worst:.1f} dB -> {worst - 20 * np.log10(g / 0.6):.1f} dB")
    write(os.path.join(OUT, "voice.wav"), vo + fxd * g)
