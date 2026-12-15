# «یخ‌زدگی» long film, PART 1 post: the 8 rendered parts -> one branded 16:9 video, ElevenLabs sound mix, 4 s hook.
# usage: python3 post_yakh1.py     (system python3; parts in out/yakh1_part_01..08.mp4)
import os, sys, subprocess, glob
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import brand
TITLE = "یخ‌زدگی"; FPS = 24; END = 240.0; FADE = 238.0
OUT = os.path.join(HERE, "out"); TMP = os.path.join(HERE, "frames", "yakh1_post"); SFX = os.path.join(HERE, "sfx")
RAW = os.path.join(TMP, "raw")
# the timeline (same numbers as yakh1.py)
ALERT, LOOK, F0, FD, WAVE0, J0 = 42.0, 50.0, 63.0, 2.3, 107.0, 117.0
DOOR0 = J0 + 3.0; GLASS0 = DOOR0 + 1.0; KNOCK, DARK, CRAWL, OPEN, HAND = 168.0, 181.0, 198.0, 219.0, 231.0
T_MOHSEN = WAVE0 + (25 - (9.0 - 2.6 * 1.4)) / 2.0 - 0.1


def frame(i):
    dst = os.path.join(TMP, f"c_{i:05d}.jpg")
    if os.path.exists(dst): return
    im = Image.open(os.path.join(RAW, f"r_{i:05d}.png")).convert("RGB")
    t = (i - 1) / FPS
    if t > FADE: im = Image.eval(im, lambda v, k=max(0.0, 1 - (t - FADE) / (END - FADE)): int(v * k))
    brand.overlay(im, TITLE, t); brand.studio_signature(im)
    im.save(dst + ".tmp.jpg", quality=92); os.replace(dst + ".tmp.jpg", dst)


def events():
    # (file, start s, gain dB, length or None)
    ev = [("y_aerial.mp3", 0.0, -12, 18.5), ("y_street.mp3", 17.0, -15, 30.0), ("y_street.mp3", 46.0, -17, 18.0),
          ("y_phones.mp3", ALERT, -5, None), ("phone.mp3", ALERT + 0.1, -9, None), ("y_crowd.mp3", LOOK - 1.0, -13, 14.0),
          ("y_heart.mp3", F0 - 2.0, -14, 12.0), ("wind.mp3", F0 + 10.0, -18, None), ("y_heart.mp3", F0 + 22.0, -16, 12.0),
          ("y_wave.mp3", WAVE0 - 0.5, -5, None), ("gasp.mp3", WAVE0 + 1.0, -8, None), ("y_wave.mp3", 112.0, -9, None),
          ("run.mp3", J0, -5, None), ("land.mp3", J0 + 2.8, -4, None), ("door_slide.mp3", DOOR0 - 0.05, -6, None),
          ("pant_long.mp3", J0 + 3.6, -7, 6.0), ("y_glass.mp3", GLASS0, -5, None), ("wind.mp3", DOOR0 + 0.3, -20, 2.0),
          ("shop_amb.mp3", DOOR0 + 0.5, -20, DARK - DOOR0 - 0.5), ("shiver.mp3", 128.5, -10, None), ("shiver.mp3", 141.0, -14, None),
          ("hum_q.mp3", 147.5, -3, None), ("hum_ash.mp3", 149.5, -3, None), ("hum_no.mp3", 157.0, -3, None),
          ("hum_no.mp3", 160.3, -5, None), ("y_heart.mp3", 162.0, -18, 6.0),
          ("knocks.mp3", KNOCK, -3, None), ("knocks.mp3", KNOCK + 5.5, -6, None), ("knocks.mp3", KNOCK + 10.0, -8, None),
          ("gasp.mp3", KNOCK + 0.5, -10, None), ("y_power.mp3", DARK - 0.2, -4, None),
          ("hum_urgent.mp3", 187.0, -3, None), ("scrape.mp3", CRAWL + 1.0, -8, None), ("scrape.mp3", CRAWL + 8.0, -10, None),
          ("hum_ash.mp3", 200.5, -5, None), ("y_heart.mp3", OPEN - 8.0, -14, 12.0), ("y_hatch.mp3", OPEN - 0.5, -3, None),
          ("hum_urgent.mp3", OPEN - 4.0, -5, None), ("y_base.mp3", OPEN + 0.5, -10, END - OPEN - 0.5),
          ("y_sting.mp3", HAND - 0.1, -2, None), ("groan.mp3", HAND + 1.5, -8, None)]
    order = ["x0", "ali", "x1", "x2", "reza", "x3", "soghra", "x4", "kazem", "x5", "x6", "ghasem", "x7", "sakineh", "x8",
             "x9", "x10", "x11", "x12"]
    for k, n in enumerate(order):                                  # one icy crackle as the frost takes each person
        f = "y_freeze.mp3" if k % 3 == 0 else ("ice1.mp3" if k % 3 == 1 else "ice2.mp3")
        ev.append((f, F0 + k * FD - 0.15, -4 - (k % 4) * 1.5, None))
    ev.append(("y_freeze.mp3", T_MOHSEN - 0.1, -3, None))
    return ev


def mix(path):
    ev = events(); cmd = ["ffmpeg", "-v", "error", "-y"]; fc = []
    for i, (f, t, g, L) in enumerate(ev):
        cmd += ["-i", os.path.join(SFX, f)]
        tr = f"atrim=0:{L},afade=t=out:st={max(0.0, L - 0.8)}:d=0.8," if L else ""
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,{tr}volume={g}dB,"
                  f"adelay={int(t * 1000)}|{int(t * 1000)}[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)}:normalize=0,apad,atrim=0:{END},"
              f"afade=t=out:st={END - 1.5}:d=1.5[out]")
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
    parts = sorted(glob.glob(os.path.join(OUT, "yakh1_part_*.mp4")))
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
    hook = float(os.environ.get("HOOK", "109.0"))                 # the frost racing down the street
    brand.prepend_hook(body, hook, os.path.join(OUT, "yakh1_final.mp4"), TITLE, "قسمت ۱")
    brand.prepend_hook(silent, hook, os.path.join(OUT, "yakh1_silent.mp4"), TITLE, "قسمت ۱")
    print("done")


if __name__ == "__main__":
    main()
