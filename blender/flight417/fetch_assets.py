"""Download the Poly Haven (CC0) models + HDRIs used by «پرواز ۴۱۷» into assets/ (git-ignored)."""
import json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
MODELS = ["island_tree_01", "island_tree_02", "island_tree_03", "pachira_aquatica_01", "fern_02", "calathea_orbifolia_01",
          "anthurium_botany_01", "shrub_02", "shrub_04", "coast_rocks_01", "coast_rocks_02", "coastal_cliff_01",
          "root_cluster_01", "tree_stump_01", "dead_tree_trunk_02", "life_jacket", "sand_rocks_small_01", "rock_moss_set_01"]
HDRIS = ["fish_hoek_beach", "forest_grove", "cloud_layers"]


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
    d = files(h)["hdri"]["2k"]["hdr"]
    get(d["url"], os.path.join(A, h + ".hdr"))
    print("hdri", h)
