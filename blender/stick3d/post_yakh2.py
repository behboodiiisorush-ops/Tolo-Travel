# «یخ‌زدگی» long film, PART 2 post (the basement): 8 rendered parts -> one branded 16:9 video, ElevenLabs sound mix, 4 s hook.
# usage: python3 post_yakh2.py     (system python3; parts in out/yakh2_part_01..08.mp4)
import os, sys, subprocess, glob, re
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand
TITLE = "یخ‌زدگی"; FPS = 24; END = 240.0; FADE = 237.0
OUT = os.path.join(HERE, "out"); TMP = os.path.join(HERE, "frames", "yakh2_post"); SFX = os.path.join(HERE, "sfx")
RAW = os.path.join(TMP, "raw")
# the timeline (same numbers as yakh2.py)
DOWN0, BREAK, GRAB, M_DOWN0, TOUCH0, SEE, RUN0, RUN1, CRACK, A_RUN0 = 8.0, 24.0, 34.0, 30.0, 46.0, 70.0, 75.0, 83.5, 89.6, 91.0
PALM0, LOOKH0, SLAM, POUR0, STUMBLE0, CATCH, VALVE0, BURST, FIRE1, WAKE, TUNNEL = \
    101.0, 126.0, 138.0, 140.0, 150.0, 157.0, 170.0, 184.0, 189.5, 198.0, 214.0


def frame(i):
    dst = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(dst): return
    im = Image.open(os.path.join(RAW, f"r_{i:05d}.png")).convert("RGB")
    t = (i - 1) / FPS
    if t > FADE: im = Image.eval(im, lambda v, k=max(0.0, 1 - (t - FADE) / (END - FADE)): int(v * k))
    brand.overlay(im, TITLE, t); brand.studio_signature(im)
    im.save(dst + ".tmp.jpg", quality=92); os.replace(dst + ".tmp.jpg", dst)


def events():
    # (file, start s, loudness dB (mean volume it is set to), length or None, loop)
    return [("b_amb.mp3", 0.0, -40, END, True),                                 # the cold cellar under everything
            ("b_stairs.mp3", DOWN0, -27, 10.0, False), ("b_stairs.mp3", DOWN0 + 9.5, -28, BREAK - DOWN0 - 9.6, False),
            ("b_break.mp3", BREAK - 0.1, -17, None, False), ("y_heart.mp3", BREAK + 1.0, -30, 9.0, False),
            ("b_torch.mp3", M_DOWN0, -27, None, False), ("b_stairs.mp3", M_DOWN0 + 2.5, -31, 10.0, False),
            ("b_grab.mp3", GRAB - 0.05, -18, None, False), ("gasp.mp3", GRAB + 0.3, -22, None, False),
            ("y_heart.mp3", GRAB + 1.0, -27, 10.0, False),
            ("b_melt.mp3", TOUCH0, -28, None, False),
            ("y_sting.mp3", SEE - 0.1, -20, None, False), ("run.mp3", RUN0, -26, RUN1 - RUN0, False),
            ("b_finger.mp3", CRACK - 0.1, -15, None, False), ("gasp.mp3", CRACK + 0.4, -18, None, False),
            ("run.mp3", A_RUN0, -26, 5.0, False), ("hum_no.mp3", A_RUN0 + 4.0, -20, None, False),
            ("b_retreat.mp3", PALM0, -24, 12.0, False), ("b_retreat.mp3", PALM0 + 11.0, -25, 12.0, False),
            ("hum_q.mp3", LOOKH0 + 2.5, -20, None, False),
            ("b_slam.mp3", SLAM - 0.05, -13, None, False), ("y_heart.mp3", SLAM + 1.0, -26, 12.0, False),
            ("b_frost.mp3", POUR0, -22, 12.0, False), ("b_frost.mp3", POUR0 + 11.0, -23, 12.0, False),
            ("pant.mp3", STUMBLE0, -26, 7.0, False), ("b_stumble.mp3", CATCH - 1.4, -18, None, False),
            ("hum_urgent.mp3", CATCH + 3.0, -20, None, False),
            ("b_valve.mp3", VALVE0, -20, None, False), ("b_valve.mp3", VALVE0 + 5.8, -21, None, False),
            ("b_gas.mp3", BURST - 8.0, -22, 8.0, False),
            ("b_burst.mp3", BURST - 0.05, -11, None, False), ("b_panel.mp3", BURST + 0.35, -15, None, False),
            ("b_sleeve.mp3", BURST + 0.3, -18, FIRE1 - BURST, False),
            ("b_boiler.mp3", BURST + 1.0, -32, END - BURST - 1.0, True),
            ("b_wake.mp3", WAKE, -18, None, False), ("hum_ash.mp3", WAKE + 5.0, -20, None, False),
            ("b_tunnel.mp3", TUNNEL - 1.0, -26, 14.0, False), ("b_tunnel.mp3", TUNNEL + 12.0, -28, END - TUNNEL - 12.0, False),
            ("y_sting.mp3", TUNNEL + 0.5, -22, None, False)]


_MEAN = {}
def mean_db(f):
    if f not in _MEAN:
        r = subprocess.run(["ffmpeg", "-i", os.path.join(SFX, f), "-af", "volumedetect", "-f", "null", "-"],
                           capture_output=True, text=True)
        _MEAN[f] = float(re.search(r"mean_volume: (-?[0-9.]+)", r.stderr).group(1))
    return _MEAN[f]


def mix(path):
    ev = events(); cmd = ["ffmpeg", "-v", "error", "-y"]; fc = []
    for i, (f, t, lv, L, loop) in enumerate(ev):
        cmd += (["-stream_loop", "-1"] if loop else []) + ["-i", os.path.join(SFX, f)]
        tr = f"atrim=0:{L},afade=t=in:d=0.3,afade=t=out:st={max(0.0, L - 0.8)}:d=0.8," if L else ""
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,{tr}volume={lv - mean_db(f):.1f}dB,"
                  f"adelay={int(t * 1000)}|{int(t * 1000)}[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)}:normalize=0,apad,atrim=0:{END},"
              f"afade=t=out:st={END - 2.0}:d=2.0[out]")
    raw = path + ".raw.wav"
    subprocess.run(cmd + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", raw], check=True)
    # two-pass loudness: one even gain for the whole part (one-pass loudnorm lifts the quiet start)
    r = subprocess.run(["ffmpeg", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    import json; m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    f"loudnorm=I=-16:TP=-1.5:LRA=20:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                    f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
                    "-ar", "48000", path], check=True)
    os.remove(raw)


def main():
    os.makedirs(RAW, exist_ok=True)
    parts = sorted(glob.glob(os.path.join(OUT, "yakh2_part_*.mp4")))
    assert len(parts) == 8, parts
    need = int(END * FPS)
    if len(glob.glob(os.path.join(RAW, "r_*.png"))) < need:
        lst = os.path.join(TMP, "parts.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                        os.path.join(RAW, "r_%05d.png")], check=True)
    n = len(glob.glob(os.path.join(RAW, "r_*.png"))); assert n >= need, f"only {n} of {need} frames"
    with Pool(os.cpu_count()) as p: p.map(frame, range(1, need + 1), chunksize=16)
    silent = os.path.join(TMP, "body_silent.mp4"); body = os.path.join(TMP, "body.mp4"); wav = os.path.join(TMP, "mix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(TMP, "c_%05d.jpg"),
                    "-frames:v", str(need), "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                    silent], check=True)
    mix(wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", body], check=True)
    hook = float(os.environ.get("HOOK", "182.5"))                 # the flame burst, the sleeve on fire
    brand.prepend_hook(body, hook, os.path.join(OUT, "yakh2_final.mp4"), TITLE, "قسمت ۲")
    brand.prepend_hook(silent, hook, os.path.join(OUT, "yakh2_silent.mp4"), TITLE, "قسمت ۲")
    print("done")


if __name__ == "__main__":
    main()
