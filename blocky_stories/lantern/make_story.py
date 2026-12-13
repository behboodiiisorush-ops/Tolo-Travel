"""Writes story.json for «هیچ‌وقت آخرین فانوس رو خاموش نکن 🏮». One line per shot, with the word index it starts on.
usage: python projects/lantern/make_story.py   (run from the studio folder)
Helpers (cam, med, close, wide, track, A, S ...) are adapted from the skill's long-story example."""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.42, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.97, 0.9], "gamma": 1, "vignette": 0}}
DARK_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 0.9, "contrast": 1.05, "lift": [0, 0.005, 0.02], "gain": [0.92, 0.98, 1.08], "gamma": 1, "vignette": 0}}
DUSK_SKY = {"top": "#5a4a86", "horizon": "#f0a088", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#6f5478", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 4}
NIGHT_SKY = {"top": "#141a3a", "horizon": "#3a3060", "gradientHeight": 0.5, "haze": "#3a3458", "hazeHeight": 0.05, "cloudLight": "#5a5480", "cloudDark": "#1a1a34", "cloudCover": 0.3, "cloudScale": 1.3, "cloudSeed": 7}
STORM_SKY = {"top": "#0c0f1e", "horizon": "#262c44", "gradientHeight": 0.5, "haze": "#22283c", "hazeHeight": 0.06, "cloudLight": "#3a4058", "cloudDark": "#0e1020", "cloudCover": 0.85, "cloudScale": 1.0, "cloudSeed": 3}
DUSK = {"sky": DUSK_SKY, "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.05}, "key": {"color": "#ffc89a", "intensity": 2.3, "from": [0.4, 0.5, 0.8], "shadow": True}}, "post": NIGHT_POST}
NIGHT = {"sky": NIGHT_SKY, "fog": {"color": "#2a2846", "density": 0.006}, "post": NIGHT_POST,
         "lights": {"hemi": {"sky": "#8a6a78", "ground": "#2a1a20", "intensity": 1.35}, "key": {"color": "#ffd8a8", "intensity": 2.6, "from": [0.35, 0.6, 0.8], "shadow": True}}}
DARK = {"sky": STORM_SKY, "fog": {"color": "#121626", "density": 0.005}, "post": DARK_POST,       # every lantern out: cold moonless dark, faces still readable
        "lights": {"hemi": {"sky": "#4a5a8a", "ground": "#141824", "intensity": 1.05}, "key": {"color": "#9ab0e8", "intensity": 1.5, "from": [0.35, 0.6, 0.8], "shadow": True}}}
SEE = {"sky": STORM_SKY, "fog": {"color": "#1a2236", "density": 0.004}, "post": DARK_POST,        # the narrator's eyes: the same dark, but he sees it clearly
       "lights": {"hemi": {"sky": "#7a8cc0", "ground": "#1c2232", "intensity": 1.5}, "key": {"color": "#c8d8ff", "intensity": 2.2, "from": [0.35, 0.6, 0.8], "shadow": True}}}
ROOM = {"sky": NIGHT_SKY, "post": NIGHT_POST, "lights": {"hemi": {"sky": "#d8b898", "ground": "#5a4234", "intensity": 1.35}, "key": {"color": "#ffcf98", "intensity": 2.0, "from": [0.5, 0.6, 0.7], "shadow": True}}}
ROOMDARK = {"sky": STORM_SKY, "post": DARK_POST, "lights": {"hemi": {"sky": "#5a6a98", "ground": "#181c28", "intensity": 1.2}, "key": {"color": "#a8bce8", "intensity": 1.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
STR = {"bowls": None, "flames": False}
SCENES = {
    "dusk":   dict(set="fireStreet", setParams={**STR, "houses": {"lit": 0.6}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "night":  dict(set="fireStreet", setParams={**STR, "houses": {"lit": 0.8}}, look="NIGHT_EMBER", lookOverrides=NIGHT, shadow={"focus": [0, 0, -8], "extent": 44}),
    "dark":   dict(set="fireStreet", setParams={**STR, "houses": {"lit": 0}}, look="NIGHT_EMBER", lookOverrides=DARK, shadow={"focus": [0, 0, -8], "extent": 44}),
    "see":    dict(set="fireStreet", setParams={**STR, "houses": {"lit": 0}}, look="NIGHT_EMBER", lookOverrides=SEE, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plazaN": dict(set="tabletPlaza", setParams={"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}, look="NIGHT_EMBER", lookOverrides=NIGHT, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaD": dict(set="tabletPlaza", setParams={"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}, look="NIGHT_EMBER", lookOverrides=DARK, shadow={"focus": [0, 0, -4], "extent": 30}),
    "room":   dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=ROOM, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "roomD":  dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=ROOMDARK, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "field":  dict(set="nightField", setParams={"houses": {"lit": 0}}, look="NIGHT_EMBER", lookOverrides=SEE, shadow={"focus": [0, 0, -6], "extent": 40}),
    "fieldD": dict(set="nightField", setParams={"houses": {"lit": 0}}, look="NIGHT_EMBER", lookOverrides=DARK, shadow={"focus": [0, 0, -6], "extent": 40}),
    "mount":  dict(set="volcano", setParams={"lavaGlow": 0.0, "houses": {"lit": 0.6}}, look="NIGHT_EMBER", lookOverrides=NIGHT, shadow={"focus": [0, 0, -200], "extent": 260}),
}
# ---------------------------------------------------------------- helpers
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)          # pose already held when the shot starts (at = -10)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5                      # a close-up: barely push, or the head leaves the frame
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)   # drift sideways, alternating
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out:
        keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.0, shake=None):
    """the camera travels with a walker: position and target both move by delta (x, y, z)"""
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "linear"}]}
    if shake: c["shake"] = shake
    return c
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]

CUE = [0]; NIGHT = [False]
def cloud(x, z, kind="pillow", cue=None, appear=None, pour=None, vanish=None, **kw):
    base = {"pillow": dict(pos=[x, 7.3, z], size=3.0, dark=0.3), "barn": dict(pos=[x, 11.5, z - 1], size=15, dark=0.5, rain=0.6), "mid": dict(pos=[x, 9.5, z], size=7, dark=0.45)}[kind]
    v = {"type": "cloud", **base, **kw}
    if NIGHT[0]: v.setdefault("glow", 0.22)
    for k, w in (("appear", appear), ("pour", pour), ("vanish", vanish)):
        if w is not None: v[k] = fr(w) - fr(CUE[0])
    return v
SMOKE = "#2e2624"
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, cheer=0.0, z0=-70, z1=-14, mood="calm", walk=0.4, run=False):
    """the town behind the subject: a busy band where people walk both ways, a far band, a few bystanders at the side"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, 12, z1], 34, "water", 0, cheer, seed, **w), crowd([-8, z0, 12, z1], 26, "fire", 0, cheer, seed + 7, **w),
            crowd([-8, z0 - 70, 14, z0 - 4], 26, "water", 0, cheer, seed + 3, **w), crowd([7, z1 + 1, 13, z1 + 9], 5, "fire", -40, cheer, seed + 5, mood=mood)]
def SIDES(seed=1, mood="calm", walk=0.5, run=False, z0=-80, z1=-4):
    """people on both sides of a clear lane down the middle (x 0 to 4), for shots where someone travels along the street"""
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True, run=run)
    return [crowd([-8, z0, -2.5, z1], 22, "water", 60, 0, seed, **w), crowd([6.5, z0, 13, z1], 22, "fire", -60, 0, seed + 4, **w)]
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    dress = over.pop('dress', True)
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS and dress else [])
    for i, a in enumerate(actors):
        if a.get('talk') is False: del a['talk']
        elif 'talk' not in a and i == 0 and a['faces'][0]['v'] in TALKERS: a['talk'] = True   # the first actor mouths the narrator's words
    NIGHT[0] = False
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    # ---- sounds that follow from what is on screen (recordings in sfx/, see scripts/sfx_fetch.py)
    sfx, layers = list(MANUAL_SFX.get(cue, [])), {}
    def layer(kind, gain, at_=0): layers[kind] = max(layers.get(kind, (-99, 0))[0], gain), min(layers.get(kind, (0, at_))[1], at_)
    for v in vfx:
        if v["type"] == "cloud":
            big = v.get("size", 3) >= 10
            if "appear" in v: sfx.append({"type": "pop", "at": max(0, v["appear"])})
            if "pour" in v:
                if big: layer("rain_heavy", 4, max(0, v["pour"]))
                else: sfx.append({"type": "splash", "at": max(0, v["pour"])})
            elif v.get("rain", 0.5) > 0 and "vanish" not in v:
                layer("rain_light", (0 if big else -9) + (4 if v.get("rain", 0.5) > 0.9 else 0))
        elif v["type"] == "rain": layer("rain_heavy" if v.get("count", 3000) >= 1000 else "rain_light", 0)
        elif v["type"] == "flame": layer("fire", 0 if sum(1 for q in vfx if q["type"] == "flame") >= 3 else -5)
        elif v["type"] == "steam" and v.get("color", "#e6e2de") in ("#e6e2de", "#f2efe9") and not any(x["type"] == "hiss" for x in sfx): sfx.append({"type": "hiss", "at": 0, "gain": -4})
    sfx += [{"type": k, "at": at_, "dur": "shot", "gain": g} for k, (g, at_) in layers.items()]
    sfx = [x for x in sfx if os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if sfx: s["sfx"] = sfx
    shots.append(s)

# ---------------------------------------------------------------- lanterns, cat, dressing
GOLD = "#ffd27a"
def LANT(x, y, z, lit=True, s=1.0, frame="#2a2626", nowick=False):
    """a lantern standing with its base at height y: base, glass, cap, ring. lit = glowing glass"""
    g = dict(shape="cyl", pos=[x, y + 0.75 * s, z], size=[0.36 * s, 1.0 * s], color=GOLD if lit else "#3c4250")
    if lit: g["glow"] = 2.2
    it = [dict(shape="box", pos=[x, y + 0.12 * s, z], size=[0.95 * s, 0.24 * s, 0.95 * s], color=frame), g,
          dict(shape="box", pos=[x, y + 1.35 * s, z], size=[0.95 * s, 0.22 * s, 0.95 * s], color=frame),
          dict(shape="cyl", pos=[x, y + 1.62 * s, z], size=[0.16 * s, 0.32 * s], color=frame)]
    for dx, dz in ((-0.4, -0.4), (0.4, -0.4), (-0.4, 0.4), (0.4, 0.4)):
        it.append(dict(shape="box", pos=[x + dx * s, y + 0.75 * s, z + dz * s], size=[0.08 * s, 1.1 * s, 0.08 * s], color=frame))
    if not lit and not nowick: it.append(dict(shape="cyl", pos=[x, y + 0.45 * s, z], size=[0.05 * s, 0.25 * s], color="#1a1612"))
    return it
def GLOW(x, y, z, s=1.0): return {"type": "flame", "pos": [x, y + 0.7 * s, z], "size": 0.22 * min(s, 1.4), "light": 4 * min(s, 1.6)}
def side(x, z, yaw, d=1.55, fwd=0.0):
    r = math.radians(yaw); return x - math.cos(r) * d + math.sin(r) * fwd, z + math.sin(r) * d + math.cos(r) * fwd
def HELD_LANT(x, z, yaw, lit=True, s=0.8, **kw):
    hx, hz = side(x, z, yaw); return LANT(hx, 0.55, hz, lit, s, **kw)
def HANG(x, z, lit=True, s=1.0, y=4.6):
    """a lantern on a bracket by a door (left houses face +X)"""
    return LANT(x, y, z, lit, s) + [dict(shape="box", pos=[x - 0.6, y + 1.9 * s, z], size=[1.4, 0.14, 0.14], color="#2a2626")]
DOORS = [-4, -20, -36, -52, -68]
def STREET_LANTERNS(lit=True, s=1.0):
    it = []
    for z in DOORS: it += HANG(-10.2, z, lit, s)
    return props(*it)
def STREET_GLOWS(): return [GLOW(-10.2, 4.6, z) for z in DOORS[:3]]
CAT_C = "#d8862e"
def CAT(x, y, z, yaw=0, s=1.0):
    r = math.radians(yaw); f = lambda d: (x + math.sin(r) * d * s, z + math.cos(r) * d * s)
    hx, hz = f(0.55); tx, tz = f(-0.6)
    return [dict(shape="box", pos=[x, y + 0.3 * s, z], size=[0.55 * s, 0.5 * s, 1.0 * s], color=CAT_C, rotY=yaw),
            dict(shape="box", pos=[hx, y + 0.7 * s, hz], size=[0.55 * s, 0.5 * s, 0.45 * s], color=CAT_C, rotY=yaw),
            dict(shape="box", pos=[hx - 0.17 * s, y + 1.02 * s, hz], size=[0.14 * s, 0.2 * s, 0.1 * s], color="#b86a1e", rotY=yaw),
            dict(shape="box", pos=[hx + 0.17 * s, y + 1.02 * s, hz], size=[0.14 * s, 0.2 * s, 0.1 * s], color="#b86a1e", rotY=yaw),
            dict(shape="box", pos=[hx - 0.12 * s + math.sin(r) * 0.23 * s, y + 0.76 * s, hz + math.cos(r) * 0.23 * s], size=[0.07 * s, 0.09 * s, 0.03 * s], color="#141414", rotY=yaw),
            dict(shape="box", pos=[hx + 0.12 * s + math.sin(r) * 0.23 * s, y + 0.76 * s, hz + math.cos(r) * 0.23 * s], size=[0.07 * s, 0.09 * s, 0.03 * s], color="#141414", rotY=yaw),
            dict(shape="cyl", pos=[tx, y + 0.6 * s, tz], size=[0.07 * s, 0.8 * s], color=CAT_C, rotX=-35)]
def ARMS_CAT(x, z, yaw=0): fx, fz = side(x, z, yaw, d=0, fwd=0.75); return CAT(fx, 2.55, fz, yaw + 90, 1.0)
BAKERY = [dict(shape="box", pos=[-9.9, 3.4, -4], size=[0.3, 1.2, 5.6], color="#c8382c"), dict(shape="box", pos=[-9.3, 1.3, -4], size=[1.4, 2.6, 4.4], color="#7a5a3c"),
          dict(shape="box", pos=[-9.3, 2.7, -4], size=[1.6, 0.3, 4.6], color="#c9a878"), dict(shape="cyl", pos=[-9.2, 3.05, -5.2], size=[0.5, 0.35], color="#d89a48"),
          dict(shape="cyl", pos=[-9.2, 3.05, -4.0], size=[0.5, 0.35], color="#c88a3c"), dict(shape="cyl", pos=[-9.2, 3.05, -2.8], size=[0.5, 0.35], color="#d89a48")]
KITCH = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"),
         dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"), dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a"),
         dict(shape="box", pos=[6.5, 0.9, -5], size=[4.4, 1.8, 6.5], color="#6a4a5a"), dict(shape="box", pos=[6.5, 1.85, -7.6], size=[3.6, 0.5, 1.2], color="#e8e0d0")]   # bed with pillow
BED_LANT = (5.2, 1.8, -2.4)       # the narrator's lantern on the bedside crate
KITCH += [dict(shape="box", pos=[5.2, 0.9, -2.4], size=[1.6, 1.8, 1.6], color="#9a7a54")]
FENCE = lambda x, z: [dict(shape="box", pos=[x + i * 2.2, 1.1, z], size=[0.25, 2.2, 0.25], color="#6a5040") for i in range(5)] + \
                     [dict(shape="box", pos=[x + 4.4, 1.6, z], size=[9.4, 0.25, 0.2], color="#6a5040"), dict(shape="box", pos=[x + 4.4, 0.8, z], size=[9.4, 0.25, 0.2], color="#6a5040")]
ROCK = lambda x, z, s=1: [dict(shape="box", pos=[x, 0.5 * s, z], size=[1.6 * s, 1.0 * s, 1.3 * s], color="#5a5a64", rotY=25), dict(shape="box", pos=[x + 0.3, 1.1 * s, z], size=[0.9 * s, 0.6 * s, 0.8 * s], color="#6a6a74", rotY=-10)]
HOLE = lambda x, z: [dict(shape="cyl", pos=[x, 0.02, z], size=[1.6, 0.05], color="#05060a"), dict(shape="cyl", pos=[x, 0.01, z], size=[1.9, 0.03], color="#3a3020")]
FIELD_STUFF = ROCK(-5, -14) + ROCK(6, -30, 1.4) + HOLE(2, -20) + FENCE(-9, -40) + ROCK(-2, -46, 0.8)
DRESS = {"room": KITCH, "roomD": KITCH, "field": FIELD_STUFF, "fieldD": FIELD_STUFF}
MANUAL_SFX = {}
def at(cue, night=False): CUE[0] = cue; NIGHT[0] = night; return cue
def RAIN(c=(0, 13, -4), n=2600):
    """rain kept behind the subject: a shallow box from the actor back, never around the lens"""
    return {"type": "rain", "count": int(n * 0.35), "box": [40, 30, 16], "centre": [c[0], c[1], c[2] - 8], "opacity": 0.5}
WIND = lambda pos=(0, 3, -10), n=12, op=0.22, _k=0.3: {"type": "steam", "pos": list(pos), "count": n, "spread": 14, "rise": 2, "size": 7, "color": "#8a90a8", "opacity": op * _k}
STEAM = lambda pos, n=8, size=1.2, color="#ffffff", op=0.3: {"type": "steam", "pos": list(pos), "count": n, "spread": 1.5, "rise": 6, "size": size, "color": color, "opacity": op}
def lant_props(*groups): return props(*[i for g in groups for i in g])
L = lambda *g: lant_props(*g)
LOCAL = lambda w, cue: fr(w) - fr(cue)

# ================================================================ A. the world (0-49)
S("world", at(0), "dusk", [A("kid", -3, -12, 20, "happyArcs", talk=False), A("baker", 4, -16, -20, "dotSmile", talk=False)],
  wide(0, -14, side=9, dist=34, h=11, whip=-9, push=0.25), vfx=[STREET_LANTERNS(), *STREET_GLOWS()], crowds=TOWN(1), sound="whoosh")
S("hang", at(3), "dusk", [A("kid", -7.4, -20, 70, "bigHappy", clips=[("handUpQuick", 5)], look=[0, -0.05])],
  cam([-8.6, 4.4, -20], [1.5, 4.6, -8], push=0.15), vfx=[props(*HANG(-10.2, -20)), GLOW(-10.2, 4.6, -20)])
S("tillmorning", at(8), "night", [A("guard", -6.4, -4, 60, "neutralTalk", look=[-0.05, -0.04])],
  cam([-7.8, 4.6, -4], [-1.5, 4.4, 4.5], push=0.2), vfx=[STREET_LANTERNS(), *STREET_GLOWS()], crowds=TOWN(2, walk=0.2))
S("bakery", at(14), "night", [A("baker", -6.5, -4, 70, "bigHappy", clips=[("presentPlate", 16)])],
  med(-6.5, -4, side=4, push=0.2, whip=8), vfx=[props(*BAKERY), STREET_LANTERNS(), GLOW(-10.2, 4.6, -4), STEAM((-9.2, 3.5, -4), 10, 1.5)], sound="whoosh")
S("bread", at(17), "night", [A("baker", -6.5, -4, 60, "laugh", faces=[(19, "bigHappy")])],
  close(-6.5, -4, side=2.2), vfx=[props(*BAKERY), STREET_LANTERNS(), GLOW(-10.2, 4.6, -4), STEAM((-9.2, 3.5, -4), 10, 1.5)])
BIG = (-4.5, 0, -10)
S("bardia", at(21), "night", [A("bardia", 0, -8, -10, "smug", clips=[("shrugOut", 23)])],
  med(0, -8, side=-3, push=0.2), vfx=[props(*LANT(-4.5, 0, -10, True, 3.2)), GLOW(-4.5, 0.8, -10, 3)])
S("wholestreet", at(24), "night", [A("bardia", 0, -8, -10, "bigHappy", talk=False)],
  cam([-2, 4.5, -9], [1.5, 4.4, 1], to=[6, 14, 26]), vfx=[props(*LANT(-4.5, 0, -10, True, 3.2)), GLOW(-4.5, 0.8, -10, 3), STREET_LANTERNS(), *STREET_GLOWS()], crowds=TOWN(3, walk=0.3))
S("hug", at(32), "room", [A("kid", -3, -4, 20, "happyArcs", clips=[("reachForward", -990)])],
  cam([-3, 4.0, -4], [3.2, 4.6, 5.2], push=0.18), vfx=[props(*LANT(-3.3, 2.0, -3.1, True, 0.7)), GLOW(-3.3, 2.0, -3.1, 0.7)])
S("sleep", at(36), "room", [A("kid", -3, -4, 20, "eyesClosedTalk", talk=False, blink=False)],
  close(-3, -4, side=1.4, dist=7.6), vfx=[props(*LANT(-3.3, 2.0, -3.1, True, 0.7)), GLOW(-3.3, 2.0, -3.1, 0.7)])
S("rule", at(39), "plazaN", [A("guard", 0, 0, 0, "angryTalk", clips=[("handUpQuick", 42)])],
  med(0, 0, whip=9, push=0.22), vfx=[props(*LANT(2.6, 0, 1.2, True, 1.4)), GLOW(2.6, 0, 1.2, 1.4)], sound="hit")
S("never", at(44), "plazaN", [A("guard", 0, 0, 0, "angryTalk", faces=[(48, "angryFrown")], clips=[("pointUp", 45)])],
  close(0, 0, side=-1.6), vfx=[props(*LANT(2.6, 0, 1.2, True, 1.4)), GLOW(2.6, 0, 1.2, 1.4)])

# ================================================================ B. grandma (50-68)
S("weird", at(50), "night", [A("me", 0, -6, 10, "smug", clips=[("shrugOut", 51)])], med(0, -6, whip=-9, push=0.22),
  vfx=[STREET_LANTERNS(), *STREET_GLOWS(), props(*HELD_LANT(0, -6, 10, True))], crowds=TOWN(4, walk=0.2), sound="whoosh")
S("grandma", at(54), "room", [A("grandma", -4, -5, 25, "dotSmile", faces=[(57, "happyArcs")])],
  cam([-3.4, 3.8, -5], [3.4, 4.6, 4.0], push=0.15), vfx=[props(*LANT(-2.0, 0, -3.6, False, 1.1, nowick=True))])
S("nowick", at(59), "room", [A("grandma", -4, -5, 25, "dotSmile", talk=False)],
  cam([-2.0, 1.0, -3.6], [-0.6, 2.3, -0.4], push=0.12), vfx=[props(*LANT(-2.0, 0, -3.6, False, 1.1, nowick=True))], sound="hit")
S("mine", at(62), "room", [A("grandma", -4, -5, 25, "happyArcs", faces=[(66, "dotSmile")], clips=[("presentPlate", 65)])],
  close(-4, -5, side=1.8), vfx=[props(*LANT(-2.0, 0, -3.6, False, 1.1, nowick=True))])

# ================================================================ C. the narrator (69-135)
S("me", at(69), "room", [A("me", 3, -2, -20, "deadpan")], close(3, -2, side=-1.4), vfx=[props(*LANT(*BED_LANT, True, 0.8)), GLOW(*BED_LANT, 0.8)], sound="hit")
S("first", at(70), "room", [A("me", 3, -2, -20, "neutralTalk", faces=[(73, "eyesClosedTalk"), (75, "deadpan")])],
  med(3, -2, side=-3.5, push=0.2), vfx=[props(*LANT(*BED_LANT, True, 0.8)), GLOW(*BED_LANT, 0.8)])
S("before", at(77), "room", [A("me", 3, -2, -20, "eyesClosedTalk", talk=False, blink=False)],
  cam([4.2, 3.0, -2.3], [9.5, 3.8, 3.5], push=0.18), vfx=[props(*LANT(*BED_LANT, True, 0.8)), GLOW(*BED_LANT, 0.8)])
S("out", at(83), "roomD", [A("me", 3, -2, -20, "eyesClosedTalk", talk=False, blink=False)],
  cam([4.2, 3.0, -2.3], [9.0, 3.8, 3.2], push=0.05), vfx=[props(*LANT(*BED_LANT, False, 0.8)), STEAM((5.2, 2.9, -2.4), 4, 0.5, "#9aa0b0", 0.4)], sound="hit")
S("awake", at(85), "roomD", [A("me", 3, -2, -20, "blank", faces=[(89, "hollowShock"), (90, "blank")])],
  close(3, -2, side=-1.4), vfx=[props(*LANT(*BED_LANT, False, 0.8))], lookOverrides=SEE)
S("look", at(91), "roomD", [A("me", 3, -2, -20, "neutralTalk", look=[-0.05, 0], faces=[(93, "deadpan")])],
  med(3, -2, side=3.5, push=0.2), vfx=[props(*LANT(*BED_LANT, False, 0.8))], lookOverrides=SEE)
S("ceiling", at(95), "roomD", [A("me", 3, -2, -20, "blank", look=[0, -0.05], talk=False)],
  cam([3, 5.5, -2], [4.2, 2.2, 4.5], push=0.15), vfx=[props(*LANT(*BED_LANT, False, 0.8))], lookOverrides=SEE)
S("cat", at(96), "see", [], cam([-8.2, 2.4, -10], [-3, 3.6, -3], push=0.25),
  vfx=[props(*CAT(-8.2, 1.25, -10, 60, 1.3), dict(shape="box", pos=[-8.4, 0.62, -10], size=[2.6, 1.25, 2.0], color="#6a4a30"))], sound="whoosh")
S("ants", at(98), "roomD", [], cam([5.0, 1.9, -2.6], [6.6, 3.1, 0.6], push=0.15),
  vfx=[props(*LANT(*BED_LANT, False, 0.8)), props(*[dict(shape="box", pos=[4.55 + i * 0.16, 1.84, -1.75 - 0.05 * math.sin(i)], size=[0.1, 0.06, 0.05], color="#141210") for i in range(9)])], lookOverrides=SEE)
S("seeall", at(102), "roomD", [A("me", 3, -2, -20, "smug", faces=[(104, "happyArcs")])], close(3, -2, side=1.4), vfx=[props(*LANT(*BED_LANT, False, 0.8))], lookOverrides=SEE)
S("neighbours", at(105), "night", [A("dad", -3, -2, 30, "worried", faces=[(110, "neutralTalk")], clips=[("reachForward", 110)], talk=False), A("baker", 2.5, -4, -20, "worried", talk=False)],
  cam([-0.5, 3.6, -3], [3.5, 4.4, 8], push=0.2), vfx=[STREET_LANTERNS(), *STREET_GLOWS(), props(*LANT(-0.8, 2.0, -0.6, True, 0.8)), GLOW(-0.8, 2.0, -0.6, 0.8)])
S("bardiaName", at(114), "night", [A("bardia", 0, -6, -15, "laugh", clips=[("handUpQuick", 115)], faces=[(117, "bigHappy")])],
  med(0, -6, side=-3, whip=9, push=0.22), vfx=[STREET_LANTERNS(), *STREET_GLOWS()], crowds=TOWN(5, walk=0.2), sound="whoosh")
S("everyone", at(118), "night", [A("me", 0, -6, 0, "deadpan", talk=False), A("bardia", -4.5, -5, 40, "laugh", talk=False), A("kid", 4.5, -5, -40, "laugh", talk=False), A("baker", 3, -10, -20, "happyArcs", talk=False)],
  cam([0, 4.2, -6], [1.2, 5.0, 9], push=0.18), vfx=[STREET_LANTERNS(), *STREET_GLOWS()], crowds=TOWN(6, walk=0.1, cheer=0.2))
S("grandmaSays", at(123), "room", [A("grandma", -4, -5, 40, "dotSmile"), A("me", 0.5, -3.5, -60, "blank", talk=False)],
  cam([-1.8, 4.0, -4.3], [4.2, 4.6, 4.0], push=0.15), vfx=[props(*LANT(-2.0, 0, -6.6, False, 1.1, nowick=True))])
S("saying", at(128), "room", [A("grandma", -4, -5, 40, "happyArcs", faces=[(130, "dotSmile")])], close(-4, -5, side=2.0, dist=7.8), vfx=[props(*LANT(-2.0, 0, -6.6, False, 1.1, nowick=True))])
S("darkToo", at(132), "room", [A("me", 0.5, -3.5, -60, "blank", faces=[(134, "worried")], talk=False)], close(0.5, -3.5, side=-1.8), vfx=[props(*LANT(-2.0, 0, -6.6, False, 1.1, nowick=True))])

# ================================================================ D. the wind (136-221)
S("thatNight", at(136), "night", [], wide(0, -20, side=6, dist=36, h=13, push=0.3), vfx=[STREET_LANTERNS(), *STREET_GLOWS(), WIND((0, 3, -16), 16, 0.18)], crowds=TOWN(7, walk=0.2), sound="whoosh")
S("mountain", at(142), "mount", [A("dad", 0, 0, 180, "worried", talk=False)], {"fov": 47, "keys": [{"u": 0, "pos": [2.5, 4.6, 9], "target": [0, 50, -240]}, {"u": 1, "pos": [2, 4.6, 7.5], "target": [0, 56, -240], "ease": "linear"}],
  "shake": RUMBLE(10, 40)}, vfx=[WIND((0, 20, -60), 20, 0.25)], sound="hit")
S("smallOut", at(146), "roomD", [A("kid", -3, -4, 20, "worried", faces=[(149, "hollowShock")], talk=False)],
  cam([-3, 3.4, -4], [2.8, 4.2, 4.8], push=0.2), vfx=[props(*LANT(-3.3, 2.0, -3.1, False, 0.7)), STEAM((-3.3, 2.8, -3.1), 4, 0.5, "#9aa0b0", 0.4)])
S("bakeryOut", at(151), "dark", [A("baker", -6.5, -4, 70, "hollowShock")], close(-6.5, -4, side=2.2, shake=IMPACT(4)),
  vfx=[props(*BAKERY), STREET_LANTERNS(False), WIND((-4, 3, -4), 10, 0.2)], sound="hit")
S("bigOut", at(154), "dark", [A("bardia", 0, -8, -10, "scream", clips=[("armsUp", 155)])],
  med(0, -8, side=-3, push=0.2, shake=IMPACT(LOCAL(156, 154))), vfx=[props(*LANT(-4.5, 0, -10, False, 3.2)), WIND((-2, 4, -9), 12, 0.22)], sound="hit")
S("black", at(158), "dark", [], cam([0, 5, -24], [4, 9, 2], to=[10, 22, 40]), vfx=[STREET_LANTERNS(False), WIND((0, 4, -20), 18, 0.15)], crowds=TOWN(8, walk=0, mood="worried"), sound="hit")
S("voice", at(163), "dark", [A("dad", -2.5, -4, 180, "worried", look=[0, -0.03], talk=False), A("baker", 2.5, -4, 180, "worried", talk=False), A("kid", 0, -1.5, 180, "worried", talk=False)],
  cam([0, 4.4, -8], [1.5, 5.2, 6], push=0.2), crowds=[crowd([-9, -2, 9, 6], 18, "water", 180, 0, 9, mood="worried")])
S("bardiaVoice", at(170), "fieldD", [A("bardia", 0, -44, 0, "scream", clips=[("armsUp", -990)], talk=False)],
  cam([0, 3, -40], [2, 4.5, 4], push=0.5), vfx=[RAIN((0, 13, -30), 2600)], sound="whoosh")
S("chasing", at(172), "fieldD", [A("bardia", 0, -10, None, "worried", clips=[("runLeaning", -1000)], to=[0, -22], talk=False)],
  track([0, 3, -10], [4, 4.6, 2], [0, 0, -12]), vfx=[props(*CAT(0, 0, -16, 180, 1.0)), RAIN((0, 13, -14), 2600)], dress=False)
FLAME_HAND = lambda x, z, yaw: {"type": "flame", "pos": [side(x, z, yaw, d=1.3, fwd=0.9)[0], 3.2, side(x, z, yaw, d=1.3, fwd=0.9)[1]], "size": 0.4, "light": 5}
S("match", at(178), "dark", [A("dad", 0, -6, 10, "worried", clips=[("reachForward", -990)])], close(0, -6, side=-1.6),
  vfx=[FLAME_HAND(0, -6, 10), RAIN((0, 13, 0), 2200)])
S("rainOut", at(181), "dark", [A("dad", 0, -6, 10, "hollowShock", clips=[HELD("reachForward")])], close(0, -6, side=-1.6, shake=IMPACT(3)),
  vfx=[STEAM((-1.0, 3.4, -5.0), 5, 0.6, "#9aa0b0", 0.45), RAIN((0, 13, 0), 3000)], sound="hit")
TORCH = lambda x, z, yaw, lit=True: [props(dict(shape="cyl", pos=[side(x, z, yaw, d=1.55, fwd=0.6)[0], 3.0, side(x, z, yaw, d=1.55, fwd=0.6)[1]], size=[0.16, 2.6], color="#5a3a26", rotX=-20))] + \
    ([{"type": "flame", "pos": [side(x, z, yaw, d=1.55, fwd=1.0)[0], 4.6, side(x, z, yaw, d=1.55, fwd=1.0)[1]], "size": 1.2, "light": 8}] if lit else [])
S("torch", at(184), "dark", [A("baker", 0, -6, -10, "angryTalk", clips=[("reachForward", -990)])], med(0, -6, side=3, push=0.2), vfx=[*TORCH(0, -6, -10), RAIN((0, 13, 0), 2400)])
S("windTook", at(187), "dark", [A("baker", 0, -6, -10, "scream", clips=[HELD("reachForward")])], med(0, -6, side=3, push=0.1, shake=IMPACT(2)),
  vfx=[*TORCH(0, -6, -10, False), WIND((0, 4, -6), 14, 0.3), RAIN((0, 13, 0), 3000)], sound="whoosh")
GUARDS = [(-5, -4, 15), (0, -5, 0), (5, -4, -15)]
S("guards", at(189), "plazaN", [A("guard", x, z, y, "angryTalk", talk=(i == 1)) for i, (x, z, y) in enumerate(GUARDS)],
  cam([0, 3.8, -4.5], [1.5, 4.8, 9], push=0.2), vfx=[props(*[i for x, z, y in GUARDS for i in HELD_LANT(x, z, y, True, 1.3)]), *[GLOW(*(lambda p: (p[0], 0.55, p[1]))(side(x, z, y)), 1.3) for x, z, y in GUARDS], RAIN((0, 13, 2), 2400)])
S("oneByOne", at(195), "plazaD", [A("guard", x, z, y, "hollowShock", talk=False) for x, z, y in GUARDS],
  cam([0, 3.8, -4.5], [-1.5, 4.8, 9], push=0.2, shake=IMPACT(LOCAL(196, 195))), vfx=[props(*[i for x, z, y in GUARDS for i in HELD_LANT(x, z, y, False, 1.3)]), RAIN((0, 13, 2), 3000), WIND((0, 4, -4), 12, 0.2)], sound="hit")
S("nothing", at(198), "dark", [A("dad", -3, -6, 0, "worried", look=[-0.05, 0], talk=False), A("baker", 3, -7, 0, "worried", look=[0.05, 0], talk=False)],
  cam([0, 4.2, -6.5], [1, 5, 8], push=0.22), vfx=[RAIN((0, 13, 0), 2600)], crowds=TOWN(9, walk=0, mood="worried", z1=-12))
S("nothing2", at(204), "dark", [A("dad", 0, -6, 0, "hollowShock", talk=False)], close(0, -6, side=1.5), vfx=[RAIN((0, 13, 0), 2600)])
S("butI", at(205), "see", [A("me", 0, -6, 0, "angryTalk", faces=[(207, "smug")])], close(0, -6, side=-1.5, whip=8), vfx=[RAIN((0, 13, 0), 2200)], sound="hit")
S("everyNight", at(208), "roomD", [A("me", 3, -2, -20, "neutralTalk", look=[0.05, -0.03])], med(3, -2, side=-3.5, push=0.2), vfx=[props(*LANT(*BED_LANT, False, 0.8))], lookOverrides=SEE)
S("realise", at(212), "see", [A("me", 0, -6, 0, "blank", faces=[(213, "bigHappy")])], close(0, -6, side=1.5, push=0.3), vfx=[RAIN((0, 13, 0), 2200)])
S("grandmaDark", at(214), "roomD", [A("grandma", -4, -5, 25, "dotSmile", faces=[(217, "happyArcs")])], close(-4, -5, side=1.8),
  vfx=[props(*LANT(-2.0, 0, -3.6, False, 1.1, nowick=True))], lookOverrides=SEE)
S("inDark", at(218), "see", [A("me", 0, -6, 0, "angryTalk", faces=[(220, "smug")])], close(0, -6, side=-1.5, push=0.25), vfx=[RAIN((0, 13, 0), 2200)])

# ================================================================ E. the rescue (222-262)
S("ran", at(222), "see", [A("me", 1.5, -4, None, "angryTalk", clips=[("runLeaning", -1000)], to=[1.5, -20])],
  track([1.5, 4, -4], [4.5, 4.4, 8], [0, 0, -16]), vfx=[RAIN((1.5, 13, -10), 2400)], crowds=SIDES(10, mood="worried", walk=0), sound="whoosh")
S("noLantern", at(224), "dark", [A("dad", -2.5, -5, 20, "hollowShock", look=[0.05, 0], talk=False), A("bardia_", 0, 0, 0)] if False else
  [A("dad", -2.5, -5, 20, "hollowShock", look=[0.05, 0], talk=False), A("baker", 2.5, -6, -20, "hollowShock", look=[-0.05, 0], talk=False)],
  cam([0, 4.2, -5.5], [0.8, 4.8, 7], push=0.2), vfx=[RAIN((0, 13, 0), 2400)])
S("rock", at(226), "field", [A("me", -2.5, -8, None, "angryTalk", clips=[("runLeaning", -1000)], to=[-2.5, -19], talk=False)],
  track([-3.5, 1.5, -13], [1.5, 2.2, -3], [0, 0, -9]), vfx=[RAIN((0, 13, -10), 2400)], sound="whoosh")
S("hole", at(227), "field", [A("me", 3.5, -12, None, "smug", clips=[("runLeaning", -1000)], to=[3.5, -26], talk=False)],
  track([2.5, 1.0, -18], [6.5, 3.2, -7], [0, 0, -9]), vfx=[RAIN((0, 13, -14), 2400)])
S("fence", at(228), "field", [A("me", -6, -32, None, "smug", clips=[("runLeaning", -1000)], to=[-6, -44], talk=False)],
  track([-4, 2.0, -38], [1, 3.4, -26], [0, 0, -7]), vfx=[RAIN((0, 13, -34), 2400)])
S("sawAll", at(229), "field", [A("me", 0, -48, None, "smug", clips=[("runLeaning", -1000)], to=[0, -60])],
  track([0, 4.2, -48], [-2.5, 4.6, -38], [0, 0, -12]), vfx=[RAIN((0, 13, -50), 2400)], dress=False)
S("shout", at(232), "field", [A("me", 0, -60, 0, "scream", clips=[("handUpQuick", 233)], talk=False)], close(0, -60, side=1.2, shake=IMPACT(LOCAL(234, 232))),
  vfx=[RAIN((0, 13, -54), 2400)], dress=False, sound="hit")
S("silence", at(235), "fieldD", [A("me", 0, -60, 180, "worried", talk=False)], wide(0, -62, side=3, dist=26, h=9, push=0.15), vfx=[RAIN((0, 13, -50), 2600)], dress=False)
S("louder", at(236), "field", [A("me", 0, -60, 0, "scream", clips=[("armsUp", 237)], talk=False)], close(0, -60, side=-1.2, shake=RUMBLE(LOCAL(237, 236), 20)),
  vfx=[RAIN((0, 13, -54), 2800)], dress=False, sound="hit")
S("coldHand", at(238), "field", [A("me", 0, -60, 90, "hollowShock", talk=False), A("bardia", 2.8, -60, -90, "nervous", clips=[("reachForward", 239)], talk=False)],
  cam([1.4, 3.6, -60], [1.4, 4.4, -52], push=0.15), vfx=[RAIN((1, 13, -54), 2600)], dress=False, sound="hit")
S("itWasHim", at(243), "field", [A("bardia", 0, -60, 0, "worried", faces=[(244, "nervous")], talk=False)], med(0, -60, side=2.5, push=0.2),
  vfx=[props(*ARMS_CAT(0, -60, 0)), RAIN((0, 13, -54), 2600)], dress=False)
S("shaking", at(245), "field", [A("bardia", 0, -60, 0, "nervous", talk=False)], close(0, -60, side=-1.4, shake=[{"f0": 0, "f1": 60, "ampDeg": [0.25, 0.3], "mode": "random"}]),
  vfx=[props(*ARMS_CAT(0, -60, 0)), RAIN((0, 13, -54), 2600)], dress=False)
S("holdHand", at(252), "field", [A("me", -1.4, -40, None, "angryTalk", clips=[("walk", -1000)], to=[-1.4, -30]), A("bardia", 1.4, -40, None, "worried", clips=[("walk", -1000)], to=[1.4, -30], talk=False)],
  track([0, 4, -40], [1.2, 4.6, -28], [0, 0, 10]), vfx=[props(*ARMS_CAT(1.4, -36, 0)) if False else RAIN((0, 13, -30), 2400)], dress=False)
S("left", at(260), "field", [A("me", -1.4, -24, None, "neutralTalk", clips=[("walk", -1000)], to=[-5, -20]), A("bardia", 1.4, -24, None, "worried", clips=[("walk", -1000)], to=[-2.2, -20], talk=False)],
  cam([-2, 4, -22], [-9, 4.6, -12], push=0.1), vfx=[RAIN((-2, 13, -16), 2400)], sound="whoosh")
S("right", at(261), "field", [A("me", -5, -20, None, "neutralTalk", clips=[("walk", -1000)], to=[-1.5, -14]), A("bardia", -2.2, -20, None, "worried", clips=[("walk", -1000)], to=[1.3, -14], talk=False)],
  cam([-1.5, 4, -17], [5.5, 4.6, -8], push=0.1), vfx=[RAIN((0, 13, -12), 2400)], sound="whoosh")
S("straight", at(262), "field", [A("me", -1.4, -16, None, "smug", clips=[("walk", -1000)], to=[-1.4, -6]), A("bardia", 1.4, -16, None, "worried", clips=[("walk", -1000)], to=[1.4, -6], talk=False)],
  track([0, 4, -16], [0.8, 4.6, -4], [0, 0, 10]), vfx=[RAIN((0, 13, -8), 2000)], dress=False)

# ================================================================ F. home (263-310)
S("arrive", at(263), "dark", [A("me", -1.4, -8, 0, "neutralTalk"), A("bardia", 1.4, -8, 0, "blank", talk=False)],
  cam([0, 4.4, -9], [0.8, 5.6, 9], push=0.2), crowds=[crowd([-12, -2, -4, 8], 12, "water", 60, 0, 11, mood="stunned"), crowd([4, -2, 12, 8], 12, "fire", -60, 0, 12, mood="stunned")])
S("silent", at(269), "dark", [A("bardia", 1.4, -8, -20, "blank", faces=[(271, "worried")], talk=False)], close(1.4, -8, side=1.5), vfx=[props(*ARMS_CAT(1.4, -8, -20))])
S("giveCat", at(272), "see", [A("me", -1.4, -8, 20, "happyArcs", faces=[(276, "bigHappy")])], close(-1.4, -8, side=-1.5, dist=8.4), vfx=[props(*ARMS_CAT(-1.4, -8, 20))], sfx=[{"type": "pop_soft", "word": 275}])
S("stillOut", at(278), "roomD", [A("me", 3, -2, -20, "dotSmile", faces=[(282, "happyArcs")])], med(3, -2, side=-3.5, push=0.2),
  vfx=[props(*LANT(*BED_LANT, False, 0.8)), props(*CAT(6.0, 2.2, -4.5, -60, 1.0))], lookOverrides=SEE)
S("nobody", at(285), "see", [A("dad", 2, -6, 15, "dotSmile", clips=[("wave", 286)], talk=False)], med(0, -5, side=3, push=0.18), vfx=[props(*HANG(-10.2, -4, False)), props(*HANG(-10.2, -20, False))])
S("knock", at(290), "see", [A("bardia", -6.8, -4, -90, "happyArcs", clips=[("handUpQuick", 293)], talk=False)], cam([-8, 4.2, -4], [-1, 4.6, 3], push=0.2),
  vfx=[props(*HANG(-10.2, -4, False))], sfx=[{"type": "click", "word": 293}, {"type": "click", "word": 294}])
S("walk", at(296), "see", [A("bardia", -6.8, -4, -60, "bigHappy", faces=[(298, "laugh")], clips=[("wave", 298)])], close(-6.8, -4, side=2.4, dist=8.2), vfx=[props(*HANG(-10.2, -4, False))])
S("grandmaStill", at(301), "roomD", [A("grandma", -4, -5, 25, "happyArcs", faces=[(305, "dotSmile")])], close(-4, -5, side=1.8),
  vfx=[props(*LANT(-2.0, 0, -3.6, False, 1.1, nowick=True))], lookOverrides=SEE)
S("believe", at(307), "see", [A("me", -1.4, -8, None, "dotSmile", clips=[("walk", -1000)], to=[-1.4, -20]), A("bardia", 1.4, -8, None, "happyArcs", clips=[("walk", -1000)], to=[1.4, -20], talk=False)],
  {"fov": 47, "keys": [{"u": 0, "pos": [1.5, 4.6, 2], "target": [0, 4, -10]}, {"u": 1, "pos": [3, 12, 10], "target": [0, 3, -20], "ease": "easeOutQuad"}]},
  vfx=[props(*ARMS_CAT(1.4, -14, 180)) if False else STEAM((0, 0.5, -30), 2, 0.1, "#ffffff", 0.0)], sound="whoosh")

# every face must stay alive: an actor left on one expression gets a second one half-way through the shot
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

# ---- every sound from ElevenLabs (sfx/el_*.wav): map the automatic layers, replace the synthesised hit/whoosh, add story sounds
MAP = {"rain_heavy": "el_rain", "rain_light": "el_rain", "fire": None, "hiss": None, "pop": "el_blowout", "splash": "el_blowout", "pop_soft": "el_meow", "click": None}
STORY_SFX = {83: [("el_blowout", 0, 0)], 146: [("el_blowout", 12, 0)], 151: [("el_blowout", 0, 0)], 154: [("el_blowout", 6, 2)], 195: [("el_blowout", 4, 0)],
             136: [("el_thunder", 10, -2)], 158: [("el_thunder", 0, 0)], 181: [("el_thunder", 20, -4)], 178: [("el_match", 2, 2)], 290: [("el_knock", 30, 2)],
             245: [("el_meow", 10, -2)], 272: [("el_meow", 30, -3)], 170: [("el_thunder", 0, -6)]}
WINDY = {"dark", "plazaD", "fieldD", "field", "see", "mount"}
for s in shots:
    out = []
    for x in s.get("sfx", []):
        t = MAP.get(x["type"], x["type"])
        if t: out.append({**x, "type": t})
    snd = s.pop("sound", None)
    if snd: out.append({"type": "el_hit" if snd == "hit" else "el_whoosh", "at": 0, "gain": 0 if snd == "hit" else -3})
    for t, f, g in STORY_SFX.get(s["cue"], []): out.append({"type": t, "at": f, "gain": g})
    scene = next(k for k, v in SCENES.items() if v["set"] == s["set"] and v["lookOverrides"] == s.get("lookOverrides", v["lookOverrides"])) if False else None
    rainy = any(v["type"] == "rain" for v in s.get("vfx", []))
    windy = any(v["type"] == "steam" and v.get("color") == "#8a90a8" for v in s.get("vfx", [])) or (s["cue"] >= 136 and s["cue"] < 263)
    if windy: out.append({"type": "el_wind", "at": 0, "dur": "shot", "gain": -2 if rainy else 0})
    elif not rainy: out.append({"type": "el_night", "at": 0, "dur": "shot", "gain": -4})
    seen = set(); out = [x for x in out if not (x.get("dur") == "shot" and (x["type"] in seen or seen.add(x["type"])))]
    if out: s["sfx"] = out
    else: s.pop("sfx", None)

story = {"audio": "audio/lantern.wav", "names": [], "sfx": [], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
