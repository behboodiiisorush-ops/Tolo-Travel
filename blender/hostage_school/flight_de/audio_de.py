"""German sound for «Flug ohne Wiederkehr»: the Persian film's effects and score (flight/audio_f.py, unchanged) with the
German voices (voices/<fn>.mp3) placed in the slots of the Persian lines (flight/timing.json).
A German line that is longer than its slot may start up to 0.3 s earlier (never over the line before) and is sped up
(atempo, at most 1.3) only as much as it needs to end 0.12 s before the next line starts.
    FLIGHT=<path to blender/hostage_school/flight> python3 audio_de.py
    -> out/de_mix.wav (voices + effects), out/de_voice.wav, timing_de.json (the German slots, read by the post)"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FLIGHT = os.environ.get("FLIGHT", os.path.join(HERE, "..", "flight"))
sys.path.insert(0, FLIGHT)
sys.path.insert(1, os.path.join(FLIGHT, "..", "ep1"))
import audio_f as A  # noqa: E402
from lines_f import LINES, END  # noqa: E402
from audio1 import decode, add, write, SR  # noqa: E402
from lines_de import DE  # noqa: E402
TRIM = ["silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04", "areverse",
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08", "areverse"]
PA = ["highpass=f=280", "lowpass=f=4200", "equalizer=f=1800:t=q:w=1.2:g=4", "aecho=0.85:0.5:28|61:0.22|0.12"]


def schedule():
    out, prev_end = [], 0.0
    for k, (a, b, who, text, fn) in enumerate(LINES):
        d = len(decode(os.path.join(HERE, "voices", fn + ".mp3"), TRIM)) / SR
        nxt = LINES[k + 1][0] if k + 1 < len(LINES) else END
        start, tempo = a, 1.0
        if a + d > nxt - 0.12:
            start = max(a - 0.3, prev_end + 0.1)
            tempo = min(1.3, max(1.0, d / (nxt - 0.12 - start)))
        end = start + d / tempo
        if end > nxt - 0.05:
            print("WARNING overlap", fn, round(end - nxt, 2))
        out.append((round(start, 3), round(end, 3), who, DE[fn][0], fn, round(tempo, 3)))
        prev_end = end
    return out


def voices(n, sched):
    v = np.zeros(n, np.float32)
    for a, b, who, text, fn, tempo in sched:
        af = TRIM + ([f"atempo={tempo}"] if tempo > 1.001 else []) + (PA if who == "captain" else [])
        x = decode(os.path.join(HERE, "voices", fn + ".mp3"), af + ["loudnorm=I=-16:TP=-1.5"])
        x = x / max(1e-4, np.sqrt((x ** 2).mean()) * 8)
        add(v, x, a)
    return v


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    sched = schedule()
    json.dump({fn: [a, b, tempo] for a, b, who, text, fn, tempo in sched}, open(os.path.join(HERE, "timing_de.json"), "w"),
              indent=1)
    for s in sched:
        print(s[4], s[0], s[1], "x%.2f" % s[5] if s[5] > 1.001 else "")
    A.voices = lambda n: voices(n, sched)                    # the effects and the ducking stay the Persian film's
    A.LINES = [(a, b, who, text, fn) for a, b, who, text, fn, _ in sched]
    v, fx_raw, fx = A.tracks()
    write(os.path.join(HERE, "out", "de_mix.wav"), v + fx)
    write(os.path.join(HERE, "out", "de_voice.wav"), v)
    print("ok", len(v) / SR)
