"""Download the Poly Haven (CC0) models + HDRIs used by «بختک» into assets/ (git-ignored)."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
MODELS = ["GothicBed_01", "ClassicNightstand_01", "painted_wooden_cabinet", "throw_pillows_01",
          "modern_ceiling_lamp_01", "wall_clock", "book_encyclopedia_set_01", "ceramic_vase_01", "Lantern_01",
          "hanging_picture_frame_01", "side_table_01", "dining_chair_02", "vintage_suitcase"]
HDRIS = ["moonless_golf"]
UA = {"User-Agent": "Mozilla/5.0 (blender-film-asset-fetch)"}


def _open(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA))


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with _open(url) as r, open(path, "wb") as f:
        f.write(r.read())


def files(i):
    with _open(f"https://api.polyhaven.com/files/{i}") as r:
        return json.load(r)


for m in MODELS:
    d = files(m)["gltf"]["1k"]["gltf"]
    root = os.path.join(A, m)
    get(d["url"], os.path.join(root, os.path.basename(d["url"])))
    for rel, inc in d.get("include", {}).items():
        get(inc["url"], os.path.join(root, rel))
    print("model", m)
for h in HDRIS:
    d = files(h)["hdri"]["1k"]["hdr"]
    get(d["url"], os.path.join(A, h + ".hdr"))
    print("hdri", h)
