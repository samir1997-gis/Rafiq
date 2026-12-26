#!/usr/bin/env python3
"""What film.py needs beyond ../tawakkul/fetch_assets.py, put in the same ../tawakkul/assets (git-ignored), or ASSETS=folder. All CC0, Poly Haven."""
import json, os, urllib.request as r
from concurrent.futures import ThreadPoolExecutor
A = os.environ.get("ASSETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tawakkul", "assets")); get = lambda u: r.urlopen(r.Request(u, headers={"User-Agent": "curl/8"}), timeout=120).read(); info = lambda n: json.loads(get("https://api.polyhaven.com/files/" + n)); J = []
for m, q in (("street_lamp_01", "1k"), ("large_castle_door", "1k"), ("fir_tree_01", "1k"), ("grass_medium_02", "1k"), ("fern_02", "1k"), ("namaqualand_boulder_03", "1k"), ("tree_small_02", "1k"), ("shrub_01", "1k")):
    d = info(m)["gltf"][q]["gltf"]; J += [(f"{m}/{m}.gltf", d["url"]), *((f"{m}/{f}", x["url"]) for f, x in d["include"].items())]
for t in ("snow_02", "cliff_side", "grass_path_2", "leafy_grass", "medieval_blocks_02", "cobblestone_floor_04", "red_brick_plaster_patch_02", "castle_brick_02_red", "palm_tree_bark", "plastered_stone_wall", "white_plaster_02", "rock_face_03"):
    d = info(t)
    for k, n in (("Diffuse", "Diffuse"), ("Rough", "Rough"), ("nor_gl", "nor_gl"), ("Displacement", "Displacement")):
        if k in d: J.append((f"{t}_{n}.jpg", d[k]["2k"]["jpg"]["url"]))
for h in ("belfast_sunset_puresky", "evening_road_01_puresky"): J.append((f"{h}.exr", info(h)["hdri"]["2k"]["exr"]["url"]))
def one(j):
    p = os.path.join(A, j[0])
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(get(j[1]))
with ThreadPoolExecutor(12) as ex: list(ex.map(one, J))
print(len(J), "files")
