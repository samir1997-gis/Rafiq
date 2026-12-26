#!/usr/bin/env python3
"""What film.py needs beyond ../tawakkul/fetch_assets.py, ../walad and ../kahf3d, into the same folder (ASSETS). Needs: pip install objaverse. Licences: CREDITS.md."""
import os, shutil, objaverse
A = os.environ.get("ASSETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tawakkul", "assets")); N = {"5562c2217f8e467785c654f97d232879": "swimmer", "3bddfdfafc6c43758df9b94bc9e0fe9e": "whale"}
for k, v in objaverse.load_objects(list(N)).items(): shutil.copy(v, f"{A}/{N[k]}.glb")
