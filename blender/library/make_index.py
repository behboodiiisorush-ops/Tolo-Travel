"""Write INDEX.md + one contact sheet per system (characters/<system>/_sheet.jpg) from what is in characters/.
    python3 blender/library/make_index.py
"""
import ast, glob, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
LIB = os.path.join(HERE, "characters")

ABOUT = {
    "realistic": ("Realistic permanent cast + film extras", "blender/cast/cast.py  (`cast.spawn(key)`)"),
    "cartoon": ("Same cast, cartoon faces (the «دیوار» comic style)", "cast.py with `cast.STYLE = cast.CARTOON`"),
    "studio": ("Studio cartoon heads with a face rig", "blender/studio/characters.py"),
    "sheet": ("The user's design sheet + the «اتوبوس شب» cast (Mahsa, driver, officer)", "blender/night_bus/people.py"),
    "toon": ("Toon puppets of the first cartoon films", "blender/cast/toon_people.py"),
    "charsys": ("New stylized character system (quality test: the blue-sweater boy)", "blender/charsys/character.py"),
    "blocky": ("Blocky toy style (block body, rounded cube head; R15-style bone names, FBX in blender/blocky/out/)", "blender/blocky/blocky.py"),
    "soroush": ("The user himself (سروش)", "blender/capture/me3d.py"),
    "zombie_center": ("THE ZOMBIE CENTER series cast", "branch claude/great-newton-w2xf6z, blender/zombie_center/zc_cast.py"),
    "puppets": ("Puppet cast", "branch claude/great-newton-w2xf6z, blender/puppets/puppets.py"),
    "nila": ("«نیلا» stylized character study (with its studio scene and motion)", "branch claude/nila-stylized-character, blender/nila/scene.py"),
}
SOURCES = {"realistic": "cast/cast.py", "cartoon": "cast/cast.py", "studio": "studio/characters.py",
           "sheet": "night_bus/people.py", "toon": "cast/toon_people.py", "charsys": "charsys/character.py"}
FA_EXTRA = {"soroush": "سروش", "zc_arin": "آرین", "zc_nika": "نیکا", "zc_elena": "دکتر النا", "zc_sara": "سارا",
            "zc_mark": "مارک", "zc_sam": "سام", "nila": "نیلا"}


def fa_names(path):
    """key -> fa from every dict literal in a source file that has a 'fa' entry."""
    out = {}
    try:
        tree = ast.parse(open(os.path.join(B, path)).read())
    except Exception:
        return out
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and isinstance(v, ast.Call):
                    for kw in v.keywords:
                        if kw.arg == "fa" and isinstance(kw.value, ast.Constant):
                            out[k.value] = kw.value.value
    return out


rows = []
for sysdir in sorted(glob.glob(os.path.join(LIB, "*"))):
    s = os.path.basename(sysdir)
    names = fa_names(SOURCES[s]) if s in SOURCES else {}
    if s == "sheet":
        names.update({"hero": "من (پسر پلیور آبی)", "glasses": "آرین (پسر عینکی)", "red": "کیان (پسر پلیور قرمز)",
                      "teacher": "آقای کاظمی (معلم)", "mahsa": "مهسا («اتوبوس شب»)", "driver": "راننده اتوبوس",
                      "officer": "مأمور قلابی (کلاه‌دار)"})
    if s == "blocky":
        names.update({"hero": "من (پسر پلیور آبی) — بلوکی"})
    if s == "charsys":
        names["hero"] = "من (پسر پلیور آبی)"
    blends = sorted(glob.glob(os.path.join(sysdir, "*.blend")))
    pics = []
    for b in blends:
        key = os.path.basename(b)[:-6]
        base = key.replace("_zombie", "")
        fa = names.get(base) or FA_EXTRA.get(base, "")
        if key.endswith("_zombie"):
            fa += " — زامبی"
        rows.append((s, key, fa, os.path.getsize(b)))
        png = b[:-6] + ".png"
        if os.path.exists(png):
            pics.append((key, png))
    if pics:
        w, h = 240, 427
        sheet = Image.new("RGB", (w * len(pics), h + 28), (20, 20, 24))
        d = ImageDraw.Draw(sheet)
        for i, (k, p) in enumerate(pics):
            im = Image.open(p).convert("RGB").resize((w, h))
            sheet.paste(im, (i * w, 0))
            d.text((i * w + 8, h + 8), k, fill=(230, 230, 230))
        sheet.save(os.path.join(sysdir, "_sheet.jpg"), quality=85)

L = ["# Character library — every character we have made",
     "",
     "Standing order from the user (2026-12-04): all characters are saved here so every film can reuse them.",
     "One self-contained `.blend` per character (one collection `CHAR_<key>`: rig + body + clothes + hair + eyes),",
     "rest pose, a preview `.png` next to it, and `_sheet.jpg` per group. Textures are linked from",
     "`blender/cast/vendor` (recreated by `blender/cast/setup.sh` in every session).",
     "",
     "```python",
     "import sys; sys.path.insert(0, 'blender/library')",
     "import load",
     "objs = load.load('sheet/hero')          # appends collection CHAR_hero",
     "```",
     "Open by hand: `blender blender/library/characters/sheet/hero.blend`.",
     "Rebuild one: `blender/cast/bpy.sh blender/library/build_one.py <system> <key> [zombie]`; all: `build_all.sh`;",
     "then `python3 blender/library/make_index.py`.",
     "",
     "Also part of the library (ready-made rigged files, not rebuilt here):",
     "- `blender/ANIMATION_STUDIO/01_CHARACTER_LIBRARY/CHAR_001_ARIAN … CHAR_006_SHADOW/` — Model / Rig (Rigify) / Face /",
     "  Materials / Animation_Library .blend per character (ARIAN, DANIEL, LINA, FATHER, MOTHER, SHADOW)",
     "- `blender/BLENDER_ANIMATION/CHARACTERS/Main_Character.blend`, `Secondary_Character.blend`",
     ""]
cur = None
for s, key, fa, size in rows:
    if s != cur:
        cur = s
        about, src = ABOUT.get(s, (s, ""))
        L += ["", f"## {s} — {about}", f"Built by: {src}", "", f"![{s}](characters/{s}/_sheet.jpg)", "",
              "| file | name | size |", "|---|---|---|"]
    L.append(f"| `characters/{s}/{key}.blend` | {fa} | {size / 1e6:.1f} MB |")
L.append("")
open(os.path.join(HERE, "INDEX.md"), "w").write("\n".join(L))
print(len(rows), "characters")
