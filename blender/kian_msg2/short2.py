"""Short (< 60 s) of «پیامِ کیان ۲», cut from the finished voiced video (no re-render):
4 s hook (already at the head of the full video) + the key beats + the question card."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
HOOK = 4.0                       # the full video = 4 s hook + film
END = 114.5                      # film end; the question card follows (4 s)
SEGS = [(13.0, 18.4),            # shots, he runs into the stall: «هیس...»
        (36.8, 47.4),            # the door is kicked in, the man, «گوشیت کو؟»
        (74.0, 98.2),            # at the class door: banging, «بلندتر!», he types «باز نکن», the door stays shut
        (99.4, 110.6),           # «پس تو با من میای» -> dragged away, the phone lights up, «کیان؟!»
        (END, END + 4.0)]        # question card


def cut(src, dst):
    parts = [(0.0, HOOK)] + [(a + HOOK, b + HOOK) for a, b in SEGS]
    fc, n = [], len(parts)
    for i, (a, b) in enumerate(parts):
        d = b - a
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={d - 0.06:.3f}:d=0.06[a{i}]")
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], check=True)


if __name__ == "__main__":
    for name in ("voice", "sfx"):
        src = os.path.join(OUT, f"kian_msg2_{name}.mp4")
        if os.path.exists(src):
            cut(src, os.path.join(OUT, f"kian_msg2_short_{name}.mp4"))
    print("done")
