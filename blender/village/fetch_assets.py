"""Download the Poly Haven (CC0) models, textures + HDRI used by «روستای مه» into assets/ (git-ignored)."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
MODELS = ["wooden_axe", "hatchet", "tree_stump_01", "wooden_barrels_01", "wine_barrel_01", "wooden_bucket_01",
          "wooden_crate_01", "wooden_crate_02", "rusted_spade_01", "wooden_ladder", "dead_tree_trunk", "dead_tree_trunk_02",
          "shrub_01", "shrub_02", "shrub_04", "grass_medium_01", "grass_medium_02", "boulder_01", "wicker_basket_01",
          "wooden_lantern_01", "rock_moss_set_01", "nettle_plant", "Barrel_02",
          "dry_branches_medium_01", "wooden_stool_01", "old_tyre"]
TEX = ["rustic_stone_wall", "stacked_stone_wall", "old_stone_wall", "roof_slates_02", "weathered_planks", "worn_planks",
       "brown_mud_leaves_01", "muddy_tracks", "old_planks_02", "dirt_floor", "wood_planks_dirt", "worn_mossy_plasterwall"]
HDRIS = ["misty_pines"]
UA = {"User-Agent": "Mozilla/5.0 (blender-film-asset-fetch)"}


def _open(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA))


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with _open(url) as r, open(path + ".part", "wb") as f:
        f.write(r.read())
    os.replace(path + ".part", path)


def files(i):
    with _open(f"https://api.polyhaven.com/files/{i}") as r:
        return json.load(r)


def model(m):
    d = files(m)["gltf"]["1k"]["gltf"]
    root = os.path.join(A, m)
    get(d["url"], os.path.join(root, os.path.basename(d["url"])))
    for rel, inc in d.get("include", {}).items():
        get(inc["url"], os.path.join(root, rel))
    return "model " + m


def tex(t):
    d = files(t)
    for k, kk in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor"), ("Displacement", "disp")):
        if k in d:
            get(d[k]["1k"]["jpg"]["url"] if "jpg" in d[k]["1k"] else d[k]["1k"]["png"]["url"],
                os.path.join(A, "tex", t, kk + ".jpg"))
    return "tex " + t


def hdri(h):
    d = files(h)["hdri"]["2k"]["hdr"]
    get(d["url"], os.path.join(A, h + ".hdr"))
    return "hdri " + h


with ThreadPoolExecutor(8) as ex:
    jobs = [ex.submit(model, m) for m in MODELS] + [ex.submit(tex, t) for t in TEX] + [ex.submit(hdri, h) for h in HDRIS]
    for j in jobs:
        try:
            print(j.result())
        except Exception as e:
            print("FAIL", e, file=sys.stderr)
