#!/usr/bin/env python3
"""The two models film.py needs beyond ../tawakkul/fetch_assets.py, put in the same ../tawakkul/assets (git-ignored). Licences: CREDITS.md."""
import json, os, shutil, urllib.request as r, objaverse
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tawakkul", "assets"); get = lambda u: r.urlopen(r.Request(u, headers={"User-Agent": "curl/8"}), timeout=60).read(); os.makedirs(A + "/treasure_chest", exist_ok=True)
for k, v in objaverse.load_objects(["d51fcd44b74f4daf8012c41e0400c041", "2835f3bdc79a4e46aaf309cde977861c"]).items(): shutil.copy(v, f"{A}/{'car' if k[0] == 'd' else 'dumbbell'}.glb")
d = json.loads(get("https://api.polyhaven.com/files/treasure_chest"))["gltf"]["1k"]["gltf"]
for f, u in [("treasure_chest.gltf", d["url"]), *((f, x["url"]) for f, x in d["include"].items())]: p = f"{A}/treasure_chest/{f}"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(get(u))
