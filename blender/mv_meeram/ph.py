"""Poly Haven downloader (CC0): skies, textures, models -> assets/ (git-ignored)."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
_op = urllib.request.build_opener(); _op.addheaders = [("User-Agent", "film-tools/1.0")]; urllib.request.install_opener(_op)

def _get(url, dst):
    if not os.path.exists(dst) or os.path.getsize(dst) == 0:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        urllib.request.urlretrieve(url, dst + ".part"); os.replace(dst + ".part", dst)
    return dst

def files(aid):
    p = os.path.join(A, "_meta", aid + ".json")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with urllib.request.urlopen("https://api.polyhaven.com/files/" + aid) as r: open(p, "wb").write(r.read())
    return json.load(open(p))

def hdri(aid, res="4k"):
    u = files(aid)["hdri"][res]["exr"]["url"]
    return _get(u, os.path.join(A, "hdri", f"{aid}_{res}.exr"))

def texture(aid, res="2k"):
    f = files(aid); out = {}
    for key, names in (("diff", ["Diffuse", "diff"]), ("rough", ["Rough", "rough"]), ("nor", ["nor_gl"]),
                       ("disp", ["Displacement", "disp"]), ("arm", ["arm"])):
        for n in names:
            if n in f and res in f[n]:
                e = f[n][res]; fmt = "jpg" if "jpg" in e else list(e)[0]
                out[key] = _get(e[fmt]["url"], os.path.join(A, "tex", aid, f"{key}_{res}.{fmt}")); break
    return out

def model(aid, res="2k"):
    g = files(aid)["gltf"][res]["gltf"]
    d = os.path.join(A, "models", aid)
    main = _get(g["url"], os.path.join(d, os.path.basename(g["url"])))
    for rel, inc in g.get("include", {}).items():
        _get(inc["url"], os.path.join(d, rel))
    return main

if __name__ == "__main__":
    import sys
    for a in sys.argv[1:]:
        print(a, files(a).keys())
