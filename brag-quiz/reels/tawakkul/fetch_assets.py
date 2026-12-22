#!/usr/bin/env python3
"""Downloads what film.py needs into assets/ (git-ignored). Needs: pip install bpy objaverse. Licences: CREDITS.md."""
import json, os, shutil, subprocess, objaverse
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets"); os.makedirs(A, exist_ok=True)
def get(u, o=None): return subprocess.run(["curl", "-sf", "-m", "200", u] + (["-o", o] if o else []), capture_output=True, check=True).stdout
NAMES = {"44ef2ea4b50a49e395e5e3ebbdc99f98": "camel", "aa2bbe88363c49778328068960d65c6f": "robe", "9364cb08cc764dc8af30ee365787d082": "cloth"}
for k, v in objaverse.load_objects(list(NAMES)).items(): shutil.copy(v, f"{A}/{NAMES[k]}.glb")
for h in ("qwantani_moonrise_puresky", "klippad_sunrise_2"): get(json.loads(get("https://api.polyhaven.com/files/" + h))["hdri"]["4k"]["exr"]["url"], f"{A}/{h}.exr")
for m in ("wooden_lantern_01", "grass_medium_01"):
    d = json.loads(get("https://api.polyhaven.com/files/" + m))["gltf"]["1k"]["gltf"]; os.makedirs(f"{A}/{m}", exist_ok=True); get(d["url"], f"{A}/{m}/{m}.gltf")
    for f, x in d["include"].items(): os.makedirs(os.path.dirname(f"{A}/{m}/{f}"), exist_ok=True); get(x["url"], f"{A}/{m}/{f}")
