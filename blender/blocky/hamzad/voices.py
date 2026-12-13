"""«همزاد» voices (ElevenLabs eleven_v3, 13 Dec 2026): من = Arash (Mn0jJ3FC9Ijz7lQe8ELI),
مامان and the double = Sara (RBEKbcQ62sKk2tsmPsAU; user pick, 13 Dec — the first Hengameh takes are in voices/hengameh/) — the double must sound like Mom; post makes it a little
lower, slower-feeling and echoing. Raw takes: voices/lNN_<who>.mp3 (one per line of lines.LINES).
    python3 voices.py   -> voices/vNN.wav (trimmed, tempo-fitted, processed) + voices/timing.json [[start, end], ...]"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lines as L   # noqa: E402
V = os.path.join(HERE, "voices")

# per line: (start s, latest end s, silence threshold dB) — windows follow the shots; a few lines run on over a cut
PLAN = {
    0: (7.9, 10.5, -45), 1: (10.8, 12.5, -45), 2: (12.8, 16.3, -45), 3: (16.6, 19.1, -45),
    4: (19.5, 26.4, -45),            # Mom's long line carries on from the hall while I sit alone
    5: (29.0, 32.6, -45), 6: (32.7, 35.0, -45), 7: (35.6, 38.9, -45), 8: (39.7, 42.3, -45),
    9: (42.45, 46.4, -34),            # «این... این که شیر نیست. قرمزه!» runs into the double's shot
    10: (46.95, 47.8, -45),           # «بخور!»
    11: (47.9, 51.5, -45), 12: (51.8, 54.5, -45), 13: (55.0, 57.5, -45), 14: (57.7, 60.0, -45),
    15: (60.2, 63.7, -45), 16: (64.0, 66.5, -45), 17: (66.8, 69.1, -45), 18: (71.0, 73.9, -45),
}
HZ = "asetrate=44100*0.93,aresample=44100,atempo=1.075,aecho=0.8:0.6:60|140:0.35|0.2,"   # lower, same speed, echo


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def main():
    timing = []
    for i, (t0, t1, who, txt) in enumerate(L.LINES):
        src = os.path.join(V, "l%02d_%s.mp3" % (i, who))
        st, end, thr = PLAN[i]
        trim = ("silenceremove=start_periods=1:start_threshold={t}dB:stop_periods=-1:stop_duration=0.3:"
                "stop_silence=0.25:stop_threshold={t}dB,areverse,silenceremove=start_periods=1:start_threshold={t}dB,"
                "areverse,").format(t=thr)
        tmp = os.path.join(V, "_t.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", trim + (HZ if who == "hz" else "") + "anull",
                        "-ar", "44100", "-ac", "1", tmp], check=True)
        d = dur(tmp)
        tempo = min(1.22, max(1.0, d / (end - st)))
        out = os.path.join(V, "v%02d.wav" % i)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "atempo=%.4f,afade=t=out:st=%.3f:d=0.05,loudnorm=I=-19:TP=-2:LRA=11"
                        % (tempo, d / tempo - 0.05), "-ar", "44100", "-ac", "1", out], check=True)
        d2 = dur(out)
        timing.append([st, round(st + d2, 3)])
        print("%2d %-3s %.2fs tempo %.2f  %.2f-%.2f%s" % (i, who, d, tempo, st, st + d2, "  OVER" if st + d2 > end + 0.05 else ""))
    os.remove(tmp)
    json.dump(timing, open(os.path.join(V, "timing.json"), "w"))


if __name__ == "__main__":
    main()
