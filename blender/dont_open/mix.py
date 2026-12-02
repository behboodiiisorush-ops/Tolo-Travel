"""Sound of «در رو باز نکن»: the user's own recorded lines + ElevenLabs effects (el/fx_*.mp3).
    python3 mix.py  ->  out/sfx.wav (effects only), out/voice.wav (voices + effects)
Event times come from events.json, written by scene.py."""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from captions import LINES, END, CARD_SECONDS, KEY_OF  # noqa: E402
EL, OUT = os.path.join(HERE, "el"), os.path.join(HERE, "out")
SR = 48000
N = int((END + CARD_SECONDS) * SR)
S = json.load(open(os.path.join(HERE, "events.json")))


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


def effects():
    b = np.zeros((N, 2), np.float32)
    total = END + CARD_SECONDS
    bed(b, fx("room_drips"), 0, total - 0.5, 0.35)
    put(b, fx("match_candle"), S["candle"] - 0.25, 0.7, 0.15)
    dr = fx("drone")
    bed(b, dr, S["candle"] + 1.0, total, 0.22)
    s1 = S["scratch1"]
    put(b, fx("scratch_slow"), s1[0], 0.8, 0.0, length=s1[1] - s1[0] + 0.3, fade=0.4)
    put(b, fx("steps_outside"), S["kid_light"][0] - 0.2, 0.5, 0.1)
    hb = fx("heartbeat")
    bed(b, hb, at("kid1") - 1.0, S["knock"] - 0.2, 0.32)
    s2 = S["scratch2"]
    put(b, fx("scratch_fast"), s2[0], 1.0, 0.0, length=s2[1] - s2[0] + 0.3, fade=0.3)
    put(b, fx("light_buzz", "lowpass=f=2500"), S["kid_light"][0], 0.3, 0.0,
        length=S["kid_light"][1] - S["kid_light"][0] + 0.2, fade=0.3)          # the light flickers under the door
    put(b, fx("grab"), S["grab"] - 0.1, 0.6, 0.2)                               # Daniel grabs my hand
    rt = fx("door_rattle")
    put(b, rt, s2[0] + 3.0, 0.6, 0.0, fade=0.2)                                 # the steel door shakes in its frame
    put(b, rt, s2[0] + 10.0, 0.5, 0.0, fade=0.2)
    put(b, fx("dan_steps"), S["dan_up"], 0.6, 0.2)                              # Daniel gets up and backs off
    put(b, fx("dan_handle"), S["dan_up"] + 1.0, 0.7, -0.1)
    br = fx("breath")
    put(b, br, at("n9", 1) + 0.2, 0.35, -0.05, length=3.0, fade=0.4)            # my breathing in the silences
    put(b, br, at("n12", 1) + 0.3, 0.4, -0.05, length=S["knock"] - at("n12", 1) - 1.4, fade=0.6)
    put(b, fx("sting"), S["new_text"] - 0.1, 0.8)
    put(b, fx("knock"), S["knock"] - 0.03, 1.0, fade=0.01)
    put(b, fx("candle_out"), S["out"] - 0.1, 0.7, 0.15)
    i = int((S["knock"] - 0.05) * SR)                       # dead silence before the knock (only the knock rings)
    j = int(S["knock"] * SR)
    b[max(0, i - int(0.9 * SR)):i] *= np.linspace(1, 0.15, i - max(0, i - int(0.9 * SR)))[:, None]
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
        put(b, x, a, 1.0, {"Daniel": 0.2, "Child": 0.0}.get(who, 0.0),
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
