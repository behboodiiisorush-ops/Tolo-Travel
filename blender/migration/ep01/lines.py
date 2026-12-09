"""Narration lines of the episode (parsed from script.md) and the shot for each line.
    python3 lines.py   -> lines.json"""
import os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))

# line -> (image, move, focus x, focus y, zoom from, zoom to)   focus in 0..1 of the image
SHOTS = {
    1: ("01", "in", 0.55, 0.35, 1.0, 1.15), 2: ("01", "in", 0.55, 0.25, 1.15, 1.45),
    3: ("02", "in", 0.5, 0.5, 1.0, 1.04),
    4: ("03", "pan", 0.4, 0.45, 1.12, 1.12), 5: ("04", "in", 0.45, 0.45, 1.0, 1.12),
    6: ("04", "in", 0.3, 0.55, 1.3, 1.6), 7: ("05", "out", 0.52, 0.45, 1.25, 1.05),
    8: ("06", "in", 0.5, 0.5, 1.0, 1.12), 9: ("06", "in", 0.75, 0.45, 1.5, 1.75),
    10: ("08", "in", 0.45, 0.4, 1.0, 1.15), 11: ("09", "out", 0.4, 0.5, 1.2, 1.0),
    12: ("09", "in", 0.28, 0.45, 1.6, 2.1), 13: ("10", "in", 0.4, 0.4, 1.0, 1.15),
    14: ("10", "in", 0.35, 0.4, 1.3, 1.6), 15: ("04", "in", 0.92, 0.4, 1.8, 2.2),
    16: ("12", "in", 0.5, 0.45, 1.0, 1.12), 17: ("13", "out", 0.55, 0.45, 1.2, 1.0),
    18: ("13", "in", 0.25, 0.5, 1.6, 2.0), 19: ("14", "in", 0.55, 0.5, 1.0, 1.15),
    20: ("15", "in", 0.5, 0.5, 1.0, 1.12), 21: ("15b", "in", 0.47, 0.4, 1.0, 1.2),
    22: ("16", "pan", 0.55, 0.5, 1.12, 1.12), 23: ("17", "in", 0.5, 0.5, 1.0, 1.12),
    24: ("18", "in", 0.5, 0.6, 1.05, 1.3), 25: ("19", "pan", 0.5, 0.5, 1.15, 1.15),
    26: ("20", "in", 0.5, 0.4, 1.0, 1.15), 27: ("20", "in", 0.2, 0.85, 1.6, 2.0),
    28: ("22", "in", 0.45, 0.45, 1.0, 1.15), 29: ("23", "pan", 0.5, 0.5, 1.12, 1.12),
    30: ("24", "pan", 0.5, 0.5, 1.15, 1.15), 31: ("25", "in", 0.52, 0.35, 1.0, 1.2),
    32: ("26", "out", 0.55, 0.55, 1.2, 1.0), 33: ("26", "in", 0.51, 0.62, 2.0, 2.4),
    34: ("28", "in", 0.5, 0.5, 1.0, 1.15), 35: ("29", "in", 0.5, 0.45, 1.0, 1.12),
    36: ("29", "in", 0.3, 0.42, 1.5, 1.8), 37: ("31", "out", 0.5, 0.5, 1.2, 1.0),
    38: ("32", "in", 0.5, 0.45, 1.0, 1.12), 39: ("33", "in", 0.5, 0.55, 1.0, 1.1),
    40: ("32", "in", 0.36, 0.45, 1.3, 1.55), 41: ("35", "in", 0.5, 0.5, 1.0, 1.05),
}
SILENT = {3: 5.0}          # line -> seconds with no narration (title card)


def parse():
    s = open(os.path.join(HERE, "script.md")).read().split("## بودجه")[0]
    out = []
    for m in re.finditer(r"\*\*(\d+)\*\* \[([^\]]*)\]\n(.+)", s):
        n, text = int(m.group(1)), m.group(3).strip()
        if text.startswith("("):
            text = ""
        img, move, fx, fy, z0, z1 = SHOTS[n]
        out.append(dict(n=n, text=text, img=img, move=move, fx=fx, fy=fy, z0=z0, z1=z1,
                        silent=SILENT.get(n)))
    return out


if __name__ == "__main__":
    L = parse()
    json.dump(L, open(os.path.join(HERE, "lines.json"), "w"), ensure_ascii=False, indent=1)
    print(len(L), "lines;", sum(len(l["text"]) for l in L), "chars")
