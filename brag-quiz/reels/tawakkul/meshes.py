#!/usr/bin/env python3
"""The sculpted models for h12-tawakkul: rounded limbs blended together (a signed distance field), turned into smooth meshes with
marching cubes, written to out/meshes.json for scene.js. Figures are faceless. Units are metres; the camel faces +x.
  python3 meshes.py      (needs scikit-image)"""
import base64, json, os
import numpy as np
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__))

def cone(P, a, b, ra, rb):                       # a limb: a rounded cone from a (radius ra) to b (radius rb)
    a, b = np.array(a, float), np.array(b, float); d = b - a
    h = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def ell(P, c, r, rot=0.0):                       # an ellipsoid, turned about z
    q = P - np.array(c, float); s, k = np.sin(rot), np.cos(rot)
    q = np.stack([q[..., 0] * k + q[..., 1] * s, -q[..., 0] * s + q[..., 1] * k, q[..., 2]], -1); r = np.array(r, float)
    n = np.linalg.norm(q / r, axis=-1); m = np.linalg.norm(q / r ** 2, axis=-1) + 1e-9
    return n * (n - 1) / m
def blend(ds, k):
    d = ds[0]
    for e in ds[1:]:
        h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1); d = e + (d - e) * h - k * h * (1 - h)
    return d
def mesh(f, lo, hi, step):
    ax = [np.arange(l, h + step, step) for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    v, t, n, _ = marching_cubes(f(P).astype(np.float32), 0.0, spacing=(step,) * 3, gradient_direction="ascent")
    v = v + np.array(lo); b = lambda x, ty: base64.b64encode(x.astype(ty).tobytes()).decode()
    return {"p": b(v, "<f4"), "n": b(n, "<f4"), "i": b(t, "<u4"), "tris": len(t)}

def camel(P):
    A = np.stack([P[..., 0], P[..., 1], np.abs(P[..., 2])], -1)
    leg = lambda x, r: [cone(A, (x, 1.50, 0.15), (x, 0.80, 0.17), r, 0.082), ell(A, (x + 0.01, 0.72, 0.17), (0.092, 0.105, 0.088)), cone(A, (x, 0.70, 0.17), (x, 0.14, 0.17), 0.068, 0.047)]
    foot = lambda x: ell(A, (x + 0.045, 0.062, 0.17), (0.135, 0.066, 0.115))
    trunk = blend([ell(P, (0, 1.52, 0), (0.86, 0.38, 0.33)), ell(P, (0.50, 1.50, 0), (0.42, 0.42, 0.31)), ell(P, (-0.58, 1.54, 0), (0.38, 0.38, 0.31)),
        cone(P, (-0.06, 1.75, 0), (-0.12, 2.16, 0), 0.33, 0.13), *leg(0.55, 0.17), *leg(-0.62, 0.21),
        cone(P, (0.80, 1.52, 0), (1.18, 1.40, 0), 0.23, 0.16), cone(P, (1.18, 1.40, 0), (1.46, 1.72, 0), 0.155, 0.12),
        cone(P, (1.46, 1.72, 0), (1.54, 2.14, 0), 0.12, 0.10)], 0.10)
    head = blend([cone(P, (1.53, 2.17, 0), (1.72, 2.16, 0), 0.135, 0.115), cone(P, (1.72, 2.15, 0), (1.98, 2.06, 0), 0.10, 0.082),
               cone(P, (1.70, 2.07, 0), (1.93, 1.99, 0), 0.07, 0.055), cone(P, (1.54, 2.0, 0), (1.54, 2.15, 0), 0.10, 0.11),
               cone(A, (1.47, 2.25, 0.09), (1.41, 2.36, 0.13), 0.042, 0.018), ell(A, (1.70, 2.235, 0.085), (0.05, 0.035, 0.035))], 0.045)
    return blend([trunk, head, foot(0.55), foot(-0.62)], 0.04)
def tail(P): return blend([cone(P, (-0.90, 1.62, 0), (-1.02, 1.2, 0), 0.045, 0.028), cone(P, (-1.02, 1.2, 0), (-1.04, 1.02, 0), 0.03, 0.055)], 0.05)

def robe(P, h=1.38, w=0.30, folds=0.018):         # a standing robe with soft folds, shoulders and a hooded head
    th = np.arctan2(P[..., 2], P[..., 0]); y = np.clip(P[..., 1] / h, 0, 1)
    r = w * (1 - 0.42 * y ** 0.9) + folds * (1 - y) * np.sin(9 * th + 1.3 * np.sin(3 * th)) 
    q = np.sqrt(P[..., 0] ** 2 * 1.25 + P[..., 2] ** 2)
    body = np.maximum((q - r) * 0.85, np.maximum(-P[..., 1], P[..., 1] - h))
    return blend([body, cone(P, (0, h - 0.07, -0.17), (0, h - 0.07, 0.17), 0.105, 0.105), cone(P, (0, h, 0), (0.01, h + 0.15, 0), 0.085, 0.075),
                  ell(P, (0.0, h + 0.25, 0), (0.112, 0.135, 0.108)), cone(P, (-0.05, h + 0.20, 0), (-0.11, h - 0.16, 0), 0.10, 0.15),
                  cone(P, (-0.02, h + 0.13, 0.085), (0.02, h - 0.06, 0.11), 0.055, 0.05), cone(P, (-0.02, h + 0.13, -0.085), (0.02, h - 0.06, -0.11), 0.055, 0.05),
                  cone(P, (0.03, h + 0.33, -0.05), (0.03, h + 0.33, 0.05), 0.075, 0.075)], 0.045)
def arm(P): return blend([cone(P, (0, 0, 0), (0.0, -0.30, 0), 0.080, 0.070), cone(P, (0, -0.30, 0), (0.24, -0.42, 0), 0.070, 0.088)], 0.05)
def hand(P): return blend([cone(P, (0.24, -0.42, 0), (0.33, -0.46, 0), 0.04, 0.042), cone(P, (0.33, -0.46, 0), (0.42, -0.47, 0), 0.040, 0.022)], 0.03)
def kneel(P):                                     # kneeling, bent over the ground in front
    return blend([ell(P, (-0.08, 0.24, 0), (0.42, 0.25, 0.30)), cone(P, (-0.14, 0.36, 0), (0.22, 0.76, 0), 0.25, 0.18), cone(P, (0.20, 0.72, -0.16), (0.20, 0.72, 0.16), 0.11, 0.11),
                  ell(P, (0.40, 0.92, 0), (0.125, 0.14, 0.11), -0.5), cone(P, (0.33, 0.93, 0), (0.17, 0.80, 0), 0.115, 0.14)], 0.09)
def lying(P):                                     # leaning back on a rock, legs out, one knee up, hands on the belly (feet towards -x)
    return blend([cone(P, (0.02, 0.20, 0), (0.30, 0.66, 0), 0.20, 0.165), cone(P, (0.32, 0.72, -0.15), (0.32, 0.72, 0.15), 0.10, 0.10),
                  cone(P, (0.02, 0.21, 0), (-0.58, 0.15, -0.03), 0.25, 0.17), cone(P, (0.02, 0.26, 0), (-0.38, 0.44, 0.04), 0.24, 0.17), cone(P, (-0.38, 0.44, 0.06), (-0.58, 0.17, 0.05), 0.16, 0.17),
                  cone(P, (0.0, 0.17, -0.10), (-0.82, 0.10, -0.12), 0.15, 0.085), cone(P, (0.0, 0.18, 0.10), (-0.38, 0.52, 0.12), 0.145, 0.105), cone(P, (-0.38, 0.52, 0.12), (-0.60, 0.09, 0.12), 0.10, 0.08),
                  ell(P, (-0.88, 0.13, -0.12), (0.055, 0.10, 0.05)), ell(P, (-0.67, 0.06, 0.12), (0.11, 0.05, 0.05)),
                  cone(P, (0.32, 0.68, 0.19), (0.16, 0.38, 0.30), 0.078, 0.068), cone(P, (0.16, 0.38, 0.30), (-0.06, 0.44, 0.13), 0.068, 0.062),
                  cone(P, (0.32, 0.68, -0.19), (0.16, 0.38, -0.28), 0.078, 0.068), cone(P, (0.16, 0.38, -0.28), (-0.06, 0.46, -0.05), 0.068, 0.062),
                  ell(P, (0.42, 0.99, 0), (0.112, 0.135, 0.108), 0.25), cone(P, (0.40, 0.92, 0), (0.42, 0.74, 0), 0.10, 0.15), cone(P, (0.44, 1.06, -0.05), (0.44, 1.06, 0.05), 0.075, 0.075)], 0.085)
def post(P):
    r = 0.075 + 0.008 * np.sin(5 * np.arctan2(P[..., 2], P[..., 0]) + 4 * P[..., 1])
    return blend([np.maximum(np.hypot(P[..., 0], P[..., 2]) - r, np.maximum(-P[..., 1] - 0.2, P[..., 1] - 1.05)), ell(P, (0, 1.05, 0), (0.078, 0.04, 0.078))], 0.03)
def rock(P): return ell(P, (0, 0, 0), (0.5, 0.33, 0.4)) + 0.05 * np.sin(6 * P[..., 0] + 2) * np.sin(7 * P[..., 2]) * np.cos(5 * P[..., 1])

M = {"camel": (camel, (-1.1, -0.05, -0.5), (2.15, 2.5, 0.5), 0.02), "tail": (tail, (-1.2, 0.9, -0.15), (-0.8, 1.75, 0.15), 0.018),
     "robe": (robe, (-0.5, -0.05, -0.5), (0.5, 1.85, 0.5), 0.017), "arm": (arm, (-0.15, -0.58, -0.15), (0.4, 0.15, 0.15), 0.014), "hand": (hand, (0.15, -0.58, -0.1), (0.5, -0.3, 0.1), 0.008),
     "kneel": (kneel, (-0.7, -0.05, -0.5), (0.7, 1.2, 0.5), 0.017), "lying": (lying, (-1.05, -0.05, -0.5), (0.75, 1.3, 0.5), 0.017),
     "post": (post, (-0.15, -0.25, -0.15), (0.15, 1.15, 0.15), 0.012), "rock": (rock, (-0.7, -0.5, -0.6), (0.7, 0.5, 0.6), 0.035)}
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); out = {k: mesh(*v) for k, v in M.items()}
    json.dump(out, open(os.path.join(HERE, "out", "meshes.json"), "w")); print({k: v["tris"] for k, v in out.items()})
