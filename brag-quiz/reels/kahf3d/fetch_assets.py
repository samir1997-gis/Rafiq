#!/usr/bin/env python3
"""What film.py needs beyond ../tawakkul/fetch_assets.py and ../walad/fetch_assets.py, into the same folder (ASSETS). CC0, Poly Haven."""
import json, os, urllib.request as r
A = os.environ.get("ASSETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tawakkul", "assets")); get = lambda u: r.urlopen(r.Request(u, headers={"User-Agent": "curl/8"}), timeout=120).read(); info = lambda n: json.loads(get("https://api.polyhaven.com/files/" + n)); J = []
d = info("mud_cracked_dry_03"); J += [(f"mud_cracked_dry_03_{k}.jpg", d[k]["2k"]["jpg"]["url"]) for k in ("Diffuse", "Rough", "Displacement")]
d = info("wooden_lantern_01")["gltf"]["1k"]["gltf"]; J += [("wooden_lantern_01/wooden_lantern_01.gltf", d["url"]), *((f"wooden_lantern_01/{f}", x["url"]) for f, x in d["include"].items())]
for f, u in J:
    p = os.path.join(A, f)
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(get(u))
