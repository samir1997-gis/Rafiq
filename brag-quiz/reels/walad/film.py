#!/usr/bin/env python3
"""h14-walad (#406): why we don't celebrate Christmas, told as a story: a snowy street, the palm of Maryam 19:23-26, her people at a door (19:27-30), the
mountains of 19:90 and a prayer room. Man, sky and camera come from ../tawakkul/film.py. Nobody from the story is shown: only backs of the crowd, and light.
  python film.py --stills hook:.5 fall:1 …        python film.py --part 0/4      frames → out/f00000.png, finished ones are skipped. DRAFT=1: small, every 2nd frame
Times come from out/times.json (film_text.py). Assets: ../tawakkul/fetch_assets.py and fetch_assets.py here; ASSETS=folder."""
import json, os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "tawakkul")); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
import importlib.util; sp = importlib.util.spec_from_file_location("desert", os.path.join(HERE, "..", "tawakkul", "film.py")); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
import bpy, bmesh
from mathutils import Matrix, Vector
D, N, sm, mix, eo, io, link, look, sc, cy, AS = B.D, B.N, B.sm, B.mix, B.eo, B.io, B.link, B.look, B.sc, B.cy, B.AS
cy.transparent_max_bounces = 64; cy.use_light_tree = True
MAN = [B.manO, *B.manO.children_recursive]; KEEP = {*MAN, B.cam, B.sunO, B.fillO}
for o in list(D.objects):
    if o not in KEEP: D.objects.remove(o)
B.H = lambda x, y: np.float64(-99.0)                                                  # look() keeps the camera above the dunes; there are none here
B.HAZE["nodes"] = []
rng = np.random.default_rng(14)
# ---- helpers
B.cam.data.clip_end = 6000                                                            # the sky's tear is 1.5 km off
def show(o, on):
    for x in [o, *o.children_recursive]: x.hide_render = not on
G = {}                                                                                # the things of each place, shown together
def put(g, o): G.setdefault(g, []).append(o); return o
PERM = np.random.default_rng(5).permutation(512); ANG = np.random.default_rng(6).uniform(0, 2 * np.pi, 512)
def perlin(x, y, s=0):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    def g(i, j): a = ANG[PERM[(PERM[(xi + i + s * 37) & 511] + yi + j) & 511]]; return np.cos(a) * (u - i) + np.sin(a) * (v - j)
    a, b = f(u), f(v); return 1.5 * ((g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b)
def fbm(x, y, o=5, s=0): return sum(perlin(x * 2.03 ** k, y * 2.03 ** k, s + k) * .5 ** k for k in range(o))
def ridged(x, y, o=8, s=0):
    h, w, a = 0, 1, 1
    for k in range(o): r = np.clip(1 - np.abs(perlin(x, y, s + k)) * 1.35, 0, 1) ** 2; h = h + r * a * w; w = np.clip(r * 1.7, 0, 1); a *= .5; x, y = x * 2.07 + 3.1, y * 2.07 + 1.7
    return h
def mesh(name, V, F, mat=None, smooth=True):
    m = D.meshes.new(name); F = np.asarray(F); m.vertices.add(len(V)); m.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1])); m.update(calc_edges=True); m.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    if mat: m.materials.append(mat)
    return link(D.objects.new(name, m))
def gridq(nx, ny): i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); a = (i * ny + j).ravel(); return np.stack([a, a + ny, a + ny + 1, a + 1], 1)
def attr(o, name, v, kind="FLOAT"): a = o.data.attributes.new(name, kind, "POINT"); a.data.foreach_set("vector" if kind == "FLOAT_VECTOR" else "value", np.asarray(v, np.float32).ravel())
def bm_obj(name, bm, *mats, smooth=False):
    m = D.meshes.new(name); [setattr(f, "smooth", smooth) for f in bm.faces]; bm.to_mesh(m); bm.free(); [m.materials.append(x) for x in mats]; return link(D.objects.new(name, m))
def box(bm, x, y, z, w, d, h, mi=0):
    n0 = len(bm.faces); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x, y, z + h / 2)) @ Matrix.Diagonal((w, d, h, 1))); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index = mi
def poly(bm, P, mi=0): f = bm.faces.new([bm.verts.new(p) for p in P]); f.material_index = mi; return f
def rod(bm, a, b, r, seg=6, mi=0):
    a, b = Vector(a), Vector(b); n0 = len(bm.faces); bmesh.ops.create_cone(bm, matrix=Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), cap_ends=True, segments=seg, radius1=r, radius2=r, depth=(b - a).length); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index = mi
def out(n, s): n.t.links.new(s, n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
def pbr(name, t, scale, rough=None, bump=1.0, tint=None, vec=None, haze=None, wrap=None, spec=.3):
    """A Poly Haven texture, box-projected; `wrap(n, colour, normal)` may add to it."""
    m = D.materials.new(name); n = N(m); v = vec(n) if callable(vec) else vec; c = B.tex(n, f"{t}_Diffuse.jpg", (scale,) * 3, vec=v)
    if tint: c = n("MixRGB", blend_type="MULTIPLY", i={"Fac": 1.0, 1: c, 2: (*tint, 1)})
    r = B.tex(n, f"{t}_Rough.jpg", (scale,) * 3, True, v) if rough is None else rough; h = B.tex(n, f"{t}_Displacement.jpg", (scale,) * 3, True, v); nm = n("Bump", i={"Height": h, "Strength": min(1, bump), "Distance": .06 * bump / scale})
    if wrap: c, r, nm = wrap(n, c, r, nm)
    b = n("BsdfPrincipled", i={"Base Color": c, "Roughness": r, "Normal": nm, "Specular IOR Level": spec}); out(n, B.haze(n, b, *haze) if haze else b); return m
def flat(name, c, rough=.8, metal=0.0, e=0.0, ec=None):
    m = D.materials.new(name); n = N(m); b = n("BsdfPrincipled", i={"Base Color": (*c, 1), "Roughness": rough, "Metallic": metal, "Emission Color": (*(ec or c), 1), "Emission Strength": e}); out(n, b); return m
def lamp(name, kind, **k): l = D.lights.new(name, kind); [setattr(l, a, v) for a, v in k.items()]; return link(D.objects.new(name, l))
def model(name, keep=None):
    """The meshes of a downloaded model, each standing at its own origin; the scene keeps only what is linked again."""
    r = []
    for o in B.gltf(f"{name}/{name}.gltf"):
        if o.type == "MESH" and (keep is None or keep in o.name): m = o.data; M = o.matrix_world.copy(); m.transform(M); V = np.array([v.co for v in m.vertices]); m.transform(Matrix.Translation((-V[:, 0].mean(), -V[:, 1].mean(), -V[:, 2].min()))); r.append((m, float(np.ptp(V[:, 2]))))
    for o in [o for o in D.objects if o.type in ("MESH", "EMPTY") and o.users_scene and o not in KEEP and o.name.split(".")[0].startswith(name)]: D.objects.remove(o)
    return r
def inst(g, me, x, y, z, s, yaw=0, tilt=0, name="i"): o = put(g, link(D.objects.new(name, me))); o.location = (x, y, z); o.scale = (s,) * 3; o.rotation_euler = (tilt, 0, yaw); return o
def src(f):                                                                           # where the sun or moon stands in a sky picture
    im = D.images.load(os.path.join(AS, f), check_existing=True); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)[h // 2:, :, :3].sum(2); return 360 * (1 - (np.argmax(p.max(0)) + .5) / w)
B.SKY.update({k: (f, src(f)) for k, f in (("storm", "belfast_sunset_puresky.exr"), ("rise", "evening_road_01_puresky.exr"))}); n = N.__new__(N); n.t = B.W.node_tree; GAM = n("Gamma", i={0: B.hs.outputs[0], 1: 1.0}).node; SKYT = n("MixRGB", blend_type="MULTIPLY", i={"Fac": 1.0, 1: GAM.outputs[0], 2: (1, 1, 1, 1)}).node; n.t.links.new(SKYT.outputs[0], B.bg.inputs[0])
def light(kind, az, el, power, sky, haze_, tint=(1, 1, 1), sat=1.0, st=(1, 1, 1), gam=1.0): B.light(kind, az, el, power, sky, haze_, tint, sat); SKYT.inputs[2].default_value = (*st, 1); GAM.inputs[1].default_value = gam
def pbrsnow(n, c, r, nm, lo=.60, hi=.78, bias=0.0, z0=60.0, z1=190.0):                 # grey rock; snow lies high up and where it is flat enough
    c = n("HueSaturation", i={"Saturation": .22, "Value": .95, "Color": c}); zz = n("MapRange", i={"Value": n("SeparateXYZ", 2, i={0: n("NewGeometry")}), "From Min": z0, "From Max": z1, "To Min": -.42, "To Max": .30}); ge = n("NewGeometry", 1); z = n("SeparateXYZ", 2, i={0: ge}); q = n("TexNoise", i={"Vector": n("NewGeometry"), "Scale": .035, "Detail": 7.0}); s = n("Math", operation="ADD", i={0: z, 1: n("Math", operation="MULTIPLY", i={0: n("Math", operation="SUBTRACT", i={0: q, 1: .5 - bias}), 1: .9})}); s = n("Math", operation="ADD", i={0: s, 1: zz}); f = n("MapRange", i={"Value": s, "From Min": lo, "From Max": hi})
    return n("MixRGB", i={"Fac": f, 1: c, 2: (.80, .84, .90, 1)}), n("MapRange", i={"Value": f, "To Min": .85, "To Max": .55}), nm
# ---- 1. the mountains: one height field, cut into blocks that can break away
CAMZ = 3.0
def MT(x, y):
    e = lambda cx, cy, r, h: h * np.clip(1 - np.hypot(x - cx + 26 * fbm(x / 90, y / 90, 3, 13), y - cy) / r, 0, 1) ** 1.25; big = np.maximum.reduce([e(35, 560, 330, 205), e(-215, 640, 330, 215), e(270, 660, 330, 195), e(-90, 760, 360, 235), e(-420, 600, 300, 190), e(470, 620, 300, 200), e(150, 800, 320, 225)])
    return big * (.60 + .62 * ridged(x / 150 + 7.3, y / 150 + 2.2, 8, 3)) - 6 + 5 * fbm(x / 45, y / 45, 4, 20)
class Mountains:
    def __init__(s, step=2.6):
        X, Y = np.arange(-560, 560, step), np.arange(200, 980, step); nx, ny = len(X), len(Y); x, y = np.meshgrid(X, Y, indexing="ij"); P = np.stack([x, y, MT(x, y)], -1).reshape(-1, 3); F = gridq(nx, ny); c = P[F].mean(1); r = np.random.default_rng(3)
        S = 46.0; gx, gy = np.meshgrid(np.arange(-14, 15), np.arange(3, 23), indexing="ij"); C = np.stack([gx, gy], -1).reshape(-1, 2) * S + r.uniform(-.42, .42, (gx.size, 2)) * S; w = c[:, :2] + 9 * np.stack([fbm(c[:, 0] / 22, c[:, 1] / 22, 4, 40), fbm(c[:, 0] / 22, c[:, 1] / 22, 4, 50)], 1)
        from scipy.spatial import cKDTree
        cell = cKDTree(C).query(w)[1]; key, inv = np.unique(np.stack([np.repeat(cell, 4), F.ravel()], 1), axis=0, return_inverse=True); inv = inv.reshape(-1, 4); V = P[key[:, 1]]; vc = key[:, 0]
        q = cell.reshape(nx - 1, ny - 1); E = []                                       # walls down the sides of every block
        fi = np.arange(len(F)).reshape(nx - 1, ny - 1)
        d = q[:-1] != q[1:]; a, b = fi[:-1][d], fi[1:][d]; E += [inv[a][:, [1, 2]], inv[b][:, [3, 0]]]; d = q[:, :-1] != q[:, 1:]; a, b = fi[:, :-1][d], fi[:, 1:][d]; E += [inv[a][:, [2, 3]], inv[b][:, [0, 1]]]
        E = np.concatenate(E); u, ei = np.unique(E.ravel(), return_inverse=True); ei = ei.reshape(-1, 2); nv = len(V); rows = [V]; vcs = [vc]; dep = [np.zeros(nv)]; W = []; K = 7
        for k in range(1, K + 1): z = V[u].copy(); z[:, 2] -= 70 * (k / K) ** 1.3; z[:, :2] += r.normal(0, 1.2, (len(u), 2)); rows.append(z); vcs.append(vc[u]); dep.append(np.full(len(u), k / K))
        idx = [u] + [nv + k * len(u) + np.arange(len(u)) for k in range(K)]
        for k in range(K): W.append(np.stack([idx[k][ei[:, 0]], idx[k][ei[:, 1]], idx[k + 1][ei[:, 1]], idx[k + 1][ei[:, 0]]], 1))
        s.V = np.concatenate(rows); s.c = np.concatenate(vcs); s.n = len(C); s.C = np.zeros((s.n, 3)); cnt = np.maximum(1, np.bincount(vc, minlength=s.n)); s.C = np.stack([np.bincount(vc, V[:, i], s.n) / cnt for i in range(3)], 1); s.r = r.uniform(-1, 1, (s.n, 6))
        s.hot = D.materials.new("rock"); rest = lambda n: n("Attribute", 1, attribute_name="rest")
        def wrap(n, c, r, nm):
            c, r, nm = pbrsnow(n, c, r, nm, .62, .74); dd = n("Attribute", 2, attribute_name="dep"); s.k = n("Value"); s.k.default_value = 0; s.glow = n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: dd, 1: 1.6}), 1: s.k}); return c, r, nm
        m = pbr("mountain", "rock_face_03", 1 / 46, bump=2.4, vec=rest, wrap=wrap, haze=(260, 1900)); n = N.__new__(N); n.t = m.node_tree; b = [x for x in n.t.nodes if x.type == "BSDF_PRINCIPLED"][0]; b.inputs["Emission Color"].default_value = (1, .24, .04, 1); n.t.links.new(s.glow, b.inputs["Emission Strength"])
        s.o = mesh("mountains", s.V, np.concatenate([inv, *W]), m); attr(s.o, "rest", s.V, "FLOAT_VECTOR"); attr(s.o, "dep", np.concatenate(dep)); s.last = 0
        s.p = np.hypot(s.C[:, 0] / 260, (s.C[:, 1] - 470) / 330)                        # the middle goes first
    def set(s, crack, fall, glow):
        """crack 0-1: the blocks move apart and shiver; fall: seconds of falling (may stand still)."""
        s.k.node.outputs[0].default_value = 3.2 * glow; q = (round(crack, 4), round(fall, 4))
        if q == s.last: return
        s.last = q; a = np.clip(crack * 1.9 - s.p * .8, 0, 1); t = np.clip(fall - .55 * s.p - .25 * np.abs(s.r[:, 5]), 0, None); hi = np.clip(s.C[:, 2] / 80, .15, 1)
        off = np.stack([s.r[:, 0] * 8 * a + s.r[:, 0] * 11 * t, s.r[:, 1] * 9 * a - 9 * t, (s.r[:, 2] - .6) * 11 * a - (3 + 21 * t) * t * hi], 1); an = s.r[:, 3:5] * (.035 * a + .16 * t * hi)[:, None]
        d = s.V - s.C[s.c]; ax, ay = an[s.c, 0], an[s.c, 1]; x, y, z = d.T; y, z = y - ax * z, z + ax * y; x, z = x + ay * z, z - ay * x
        s.o.data.vertices.foreach_set("co", (np.stack([x, y, z], 1) + s.C[s.c] + off[s.c]).astype(np.float32).ravel()); s.o.data.update()
class Ground:                                                                         # the plain before them, in two halves that part along a jagged line
    def __init__(s):
        y = 1.2 + 330 * np.linspace(0, 1, 420) ** 1.9; jag = lambda y: 1.1 * fbm(y / 9, y * 0 + .3, 4, 60) * np.minimum(1, y / 5) + y * .018 * np.sin(y / 38); s.h = []
        m = pbr("plain", "leafy_grass", 1 / 2.4, bump=1.3, tint=(1.25, 1.35, 1.05), haze=(200, 1500)); e = pbr("earth", "rock_face_03", 1 / 3, bump=1.6, tint=(.5, .40, .32)); s.x = []
        for side in (-1, 1):
            u = 230 * np.linspace(0, 1, 330) ** 2.1; U, Y = np.meshgrid(u, y, indexing="ij"); X = side * U * (.15 + .85 * np.minimum(1, Y / 40 + U / 30)) + jag(Y); Z = 1.6 * fbm(X / 30, Y / 30, 4, 70) * sm(4, 60, Y) + .16 * fbm(X / 2.2, Y / 2.2, 4, 71) - .0 ; F = gridq(len(u), len(y)); F = F if side > 0 else F[:, ::-1]
            o = put("mount", mesh("half", np.stack([X, Y, Z], -1).reshape(-1, 3), F, m)); z = np.linspace(0, 1, 14); W = np.stack([np.stack([X[0] + side * (.5 * q * (1 + fbm(y / 2, y * 0 + q * 6, 3, 80))), y, Z[0] - 9 * q ** 1.2], -1) for q in z]); w = put("mount", mesh("wall", W.reshape(-1, 3), gridq(14, len(y)), e)); w.parent = o; s.h.append((o, side))
        g = D.materials.new("deep"); n = N(g); s.k = n("Value"); out(n, n("Emission", i={"Color": (1, .26, .04, 1), "Strength": s.k})); s.fire = put("mount", mesh("fire", [(-9, 0, -7.5), (9, 0, -7.5), (9, 340, -7.5), (-9, 340, -7.5)], [[0, 1, 2, 3]], g))
    def set(s, k):
        for o, side in s.h: o.location = (side * 1.05 * k, 0, 0); o.rotation_euler = (0, side * .010 * k, 0)
        s.k.node.outputs[0].default_value = 2.6 * k
class Rift:                                                                           # the sky: a tear of light, high and far
    def __init__(s):
        r = np.random.default_rng(12); s.S = []; m = D.materials.new("rift"); n = N(m); s.k = n("Value"); out(n, n("Emission", i={"Color": (1, .66, .28, 1), "Strength": s.k}))
        def line(p, a, L, w, t0, gen):
            P = [np.array(p, float)]; n_ = int(L / 14); q = a
            for i in range(n_):
                q = a + r.normal(0, .55); P.append(P[-1] + 14 * np.array([np.cos(q), np.sin(q)]))
                if gen < 2 and r.random() < .16: line(P[-1], a + r.choice([-1, 1]) * r.uniform(.5, 1.0), L * r.uniform(.22, .45), w * .5, t0 + (i / n_) * .5, gen + 1)
            s.S.append((np.array(P), w, t0, gen))
        line((-520, 930), -.20, 1080, 46, 0, 0); h = D.materials.new("riftglow"); n = N(h); a = n("Attribute", 2, attribute_name="ac"); s.k2 = n("Value"); out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (1, .45, .12, 1), "Strength": n("Math", operation="MULTIPLY", i={0: s.k2, 1: n("Math", operation="POWER", i={0: n("Math", operation="SUBTRACT", use_clamp=True, i={0: 1.0, 1: n("Math", operation="ABSOLUTE", i={0: a})}), 1: 2.2})})})})); s.H = []; s.o = []
        for P, w, t0, g in s.S: k = len(P); s.o.append(put("mount", mesh("rift", np.zeros((2 * k, 3)), gridq(k, 2), m, False))); o = put("mount", mesh("riftg", np.zeros((2 * k, 3)), gridq(k, 2), h, False)); attr(o, "ac", np.tile([-1.0, 1.0], k)); s.H.append(o)
    def set(s, k):
        s.k.node.outputs[0].default_value = 3.6 * min(1, k * 3)
        s.k2.node.outputs[0].default_value = .9 * min(1, k * 3)
        for o, hh, (P, w, t0, g) in zip(s.o, s.H, s.S):
            show(o, k > t0); show(hh, k > t0 and g < 2); n = len(P); u = np.linspace(0, 1, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = np.clip((k - t0) * 2.2 - u, 0, 1) * (np.sin(np.pi * (u * .96 + .02)) ** .6) * w * (.8 + .25 * np.sin(np.arange(n) * 1.1)); M = np.stack([-T[:, 1], T[:, 0]], 1); a, b = P + M * f[:, None], P - M * f[:, None] * .6
            V = np.stack([np.stack([a[:, 0], np.full(n, 1500.0), a[:, 1]], 1), np.stack([b[:, 0], np.full(n, 1500.0), b[:, 1]], 1)], 1).reshape(-1, 3); o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update(); ww = f[:, None] * 2 + 55 * np.clip(f[:, None] / 6, 0, 1); a, b = P + M * ww, P - M * ww; V = np.stack([np.stack([a[:, 0], np.full(n, 1501.0 + g), a[:, 1]], 1), np.stack([b[:, 0], np.full(n, 1501.0 + g), b[:, 1]], 1)], 1).reshape(-1, 3); hh.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); hh.data.update()
class Dust:                                                                           # soft banks of dust at the feet of the mountains
    def __init__(s):
        s.o = []; r = np.random.default_rng(4)
        for i in range(16):
            m = D.materials.new("dust"); n = N(m); tc = n("TexCoord", 3); a = n("Value"); q = n("TexNoise", i={"Vector": n("Mapping", i={"Vector": tc, "Location": (i * 3.7, 0, 0), "Scale": (1.6, 1, 1.6)}), "Scale": 1.5, "Detail": 7.0, "Roughness": .62}); d = n("VectorMath", 1, operation="LENGTH", i={0: tc}); e = n("MapRange", i={"Value": d, "From Min": .15, "From Max": 1.0, "To Min": 1.0, "To Max": 0.0}); f = n("Math", operation="MULTIPLY", use_clamp=True, i={0: n("Math", operation="MULTIPLY", i={0: e, 1: n("MapRange", i={"Value": q, "From Min": .38, "From Max": .72})}), 1: a})
            out(n, n("MixShader", i={0: f, 1: n("BsdfTransparent"), 2: n("AddShader", i={0: n("BsdfDiffuse", i={"Color": (.52, .43, .36, 1)}), 1: n("Emission", i={"Color": (.30, .17, .10, 1), "Strength": .16})})})); o = put("mount", mesh("dust", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [[0, 1, 2, 3]], m)); o.visible_shadow = False; s.o.append((o, a, r.uniform(-300, 300), r.uniform(290, 560), r.uniform(60, 120), r.uniform(0, .6)))
    def set(s, t):
        for o, a, x, y, z, t0 in s.o: k = max(0, t - t0); show(o, k > 0); g = z * (.35 + 1.0 * (1 - np.exp(-1.1 * k))); o.location = (x, y, g * .35); o.scale = (g * 1.5, 1, g); a.node.outputs[0].default_value = .8 * min(1, k * 1.4)
class Rocks:                                                                          # boulders thrown down
    def __init__(s, me):
        r = np.random.default_rng(8); s.o = [(inst("mount", me, 0, 0, 0, r.uniform(1.2, 5)), r.uniform(-170, 170), r.uniform(250, 420), r.uniform(70, 190), r.uniform(-14, 14), r.uniform(-34, -8), r.uniform(0, .9), r.uniform(-4, 4, 3)) for _ in range(70)]
    def set(s, t):
        for o, x, y, z, vx, vy, t0, w in s.o: k = t - t0; show(o, k > 0); o.location = (x + vx * k, y + vy * k, max(.4, z - 9 * k - 16 * k * k)) if k > 0 else (0, 0, -500); o.rotation_euler = tuple(w * k)
BUILT = {}
def mount():
    M = Mountains(); put("mount", M.o); g = Ground(); rf, du, rk = Rift(), Dust(), Rocks(model("namaqualand_boulder_03")[0][0]); r = np.random.default_rng(21); T = FIRS()
    for _ in range(230):
        x, y = r.uniform(-150, 150), 26 + 230 * r.random() ** .9
        if abs(x) < 5 + y * .10: continue
        me, h = T[r.integers(len(T))]; o = inst("mount", me, x, y, float(1.6 * fbm(np.array(x / 30), np.array(y / 30), 4, 70)) - .3, r.uniform(9, 15) / h, r.uniform(0, 6.28)); o.parent = g.h[0 if x < 0 else 1][0]
    G1 = model("grass_medium_02"); st = model("namaqualand_boulder_03")[0]
    for _ in range(1100):
        x, y = r.uniform(-9, 9), 1.5 + 24 * r.random() ** 1.4
        if abs(x) > .9 + 1.0 * abs(np.sin(y)): me, h = G1[r.integers(len(G1))]; o = inst("mount", me, x, y, -.02, r.uniform(.6, 1.3) * (.34 / max(h, .1)), r.uniform(0, 6.28)); o.parent = g.h[0 if x < 0 else 1][0]
    for x, y, q in ((-3.4, 7, .5), (4.2, 9, .9), (-6.5, 13, 1.3), (7.5, 18, 1.6), (2.6, 5, .28), (-11, 26, 2.4), (12, 33, 3)): o = inst("mount", st[0], x, y, -.15 * q, q / st[1], x); o.parent = g.h[0 if x < 0 else 1][0]
    return dict(M=M, g=g, rf=rf, du=du, rk=rk)
def FIRS():
    if "firs" not in BUILT: BUILT["firs"] = [q for q in model("fir_tree_01") if q[1] > 3]
    return BUILT["firs"]
def far(g, z=0.0, s=1.0, snow=False):                                                  # the same mountains, whole, behind the other places
    X, Y = np.arange(-560, 560, 5.0), np.arange(200, 900, 5.0); x, y = np.meshgrid(X, Y, indexing="ij"); m = pbr("farrock" + g, "rock_face_03", 1 / 46, bump=2.2, wrap=lambda n, c, r, nm: pbrsnow(n, c, r, nm, *((.25, .45) if snow else (.62, .74))), haze=(120, 1500)); o = put(g, mesh("far", np.stack([x, y, MT(x, y)], -1).reshape(-1, 3), gridq(len(X), len(Y)), m)); o.location.z = z; o.scale = (s, s, s); return o
# ---- 2. the street in the snow
class Snow:
    def __init__(s, g, n=3200): r = np.random.default_rng(2); s.P = np.stack([r.uniform(-7, 7, n), r.uniform(-6, 26, n), r.uniform(0, 9, n)], 1); s.v = r.uniform(.8, 1.5, n); s.ph = r.uniform(0, 6.28, (n, 2)); s.z = r.uniform(.006, .014, n); s.o = put(g, mesh("snow", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), flat("flakes", (.95, .97, 1), .6, e=.35), False))
    def set(s, t): p = s.P.copy(); p[:, 2] = (p[:, 2] - s.v * t) % 9; p[:, 0] += .25 * np.sin(t * .9 + s.ph[:, 0]) + .25 * t % .5; c = np.array(B.cam.location); s_z = s.z * (np.linalg.norm(p - c, axis=1) > 1.6); q = np.array([(-1, 0, 0), (0, .3, -1), (1, 0, 0), (0, -.3, 1)]); s.o.data.vertices.foreach_set("co", (p[:, None] + q[None] * s_z[:, None, None]).astype(np.float32).ravel()); s.o.data.update()
def street():
    r = np.random.default_rng(31); snow = pbr("snow", "snow_02", 1 / 2.2, bump=1.2, tint=(1.0, 1.12, 1.30)); walls = [pbr("w0", "red_brick_plaster_patch_02", 1 / 2.6, bump=.7), pbr("w1", "white_plaster_02", 1 / 2.5, bump=.6, tint=(.80, .70, .55)), pbr("w2", "castle_brick_02_red", 1 / 2.4, bump=.8, tint=(.75, .68, .62)), pbr("w3", "plastered_stone_wall", 1 / 3, bump=.8)]
    fr = flat("frame", (.06, .045, .035), .55); lit = D.materials.new("lit"); n = N(lit); oi = n("TexNoise", i={"Vector": n("TexCoord", 3), "Scale": .9}); out(n, n("Emission", i={"Color": (1, .60, .24, 1), "Strength": n("MapRange", i={"Value": oi, "From Min": .3, "From Max": .7, "To Min": .8, "To Max": 3.6})})); dark = flat("dark", (.02, .025, .035), .12); wood = flat("doorp", (.10, .035, .025), .5)
    x = np.linspace(-9, 9, 220); y = np.linspace(-8, 70, 700); X, Y = np.meshgrid(x, y, indexing="ij"); Z = .05 * fbm(X / 1.4, Y / 1.4, 4, 90) + .16 * np.exp(-((np.abs(X) - 3.1) / .5) ** 2) - .07 * (np.exp(-((X + .55 - .15 * np.sin(Y / 7)) / .22) ** 2) + np.exp(-((X - .75 - .15 * np.sin(Y / 7)) / .22) ** 2)); put("street", mesh("road", np.stack([X, Y, Z], -1).reshape(-1, 3), gridq(220, 700), snow))
    for side in (-1, 1):
        yy = -6.0; k = 0
        while yy < 62:
            w, d, h = r.uniform(4.6, 6.4), 6.0, r.uniform(4.8, 6.6); fx = side * (4.6 + r.uniform(-.15, .25)); bm = bmesh.new(); gable = r.random() < .6; ph = r.uniform(2.2, 3.2); s_ = side
            box(bm, fx + s_ * d / 2, yy + w / 2, -.2, d, w, h + .2, 0)
            if gable: P = [(yy, h), (yy + w / 2, h + ph), (yy + w, h)]; poly(bm, [(fx, a, b) for a, b in P]); e = [(yy - .25, h - .18), (yy + w / 2, h + ph + .12), (yy + w + .25, h - .18)]; lift = .24
            if gable:
                for (a, b), (c, d2) in zip(e[:-1], e[1:]):
                    x0, x1 = fx - s_ * .35, fx + s_ * d; poly(bm, [(x0, a, b), (x1, a, b), (x1, c, d2), (x0, c, d2)], 2); poly(bm, [(x0, a, b + lift), (x1, a, b + lift), (x1, c, d2 + lift), (x0, c, d2 + lift)], 1); poly(bm, [(x0, a, b), (x0, c, d2), (x0, c, d2 + lift), (x0, a, b + lift)], 1); poly(bm, [(x0, a, b), (x1, a, b), (x1, a, b + lift), (x0, a, b + lift)], 1)
            else:
                x0, xr, x1 = fx - s_ * .4, fx + s_ * d / 2, fx + s_ * d; a, b = yy, yy + w; poly(bm, [(x0, a, h - .1), (x0, b, h - .1), (xr, b, h + ph), (xr, a, h + ph)], 1); poly(bm, [(x1, a, h), (x1, b, h), (xr, b, h + ph), (xr, a, h + ph)], 1); box(bm, x0 + s_ * .05, (a + b) / 2, h - .28, .16, w, .24, 1); poly(bm, [(fx, a, h), (x1, a, h), (xr, a, h + ph)]); poly(bm, [(fx, b, h), (x1, b, h), (xr, b, h + ph)])
            nw = 2 if w < 5.4 else 3; door = r.integers(nw)
            for fl in range(2 + (h > 6)):
                for j in range(nw):
                    cyw = yy + (j + .5) * w / nw; z0 = .95 + fl * 2.25
                    if z0 + 1.4 > h: continue
                    if fl == 0 and j == door:
                        box(bm, fx - s_ * .05, cyw, 0, .14, 1.12, 2.25, 2); box(bm, fx - s_ * .10, cyw, .05, .08, .92, 2.02, 5); box(bm, fx - s_ * .35, cyw, 2.35, .8, 1.5, .10, 2); box(bm, fx - s_ * .35, cyw, 2.45, .84, 1.56, .13, 1); continue
                    ww, wh = .98, 1.36; on = r.random() < .72; box(bm, fx - s_ * .03, cyw, z0, .12, ww + .16, wh + .16, 2); gx = fx - s_ * .095; poly(bm, [(gx, cyw - ww / 2, z0 + .08), (gx, cyw + ww / 2, z0 + .08), (gx, cyw + ww / 2, z0 + wh + .08), (gx, cyw - ww / 2, z0 + wh + .08)], 3 if on else 4)
                    for q in (-.0,): box(bm, fx - s_ * .11, cyw, z0 + .08, .03, .05, wh, 2)
                    for q in (.36, .70): box(bm, fx - s_ * .11, cyw, z0 + .06 + q * wh, .03, ww, .04, 2)
                    box(bm, fx - s_ * .14, cyw, z0 - .06, .30, ww + .3, .07, 2); box(bm, fx - s_ * .15, cyw, z0 + .01, .30, ww + .3, .09, 1)
            if r.random() < .8: box(bm, fx + s_ * 2.2, yy + w * .3, h, .7, .7, ph + .7, 0); box(bm, fx + s_ * 2.2, yy + w * .3, h + ph + .7, .78, .78, .16, 1)
            put("street", bm_obj("house", bm, walls[k % 4 if side > 0 else (k + 2) % 4], snow, fr, lit, dark, wood)); yy += w + .02; k += 1
    ls = B.gltf("street_lamp_01/street_lamp_01.gltf"); me = [o.data for o in ls if o.type == "MESH"]; Mx = [o.matrix_world.copy() for o in ls if o.type == "MESH"]; [q.transform(M) for q, M in zip(me, Mx)]; [D.objects.remove(o) for o in ls]; zt = max(v.co.z for q in me for v in q.vertices); bulb = flat("bulb", (1, .6, .25), e=70)
    for i, y in enumerate((3.5, 12, 21, 31, 43)):
        for sd in ((-1, 1)):
            if (i + (sd > 0)) % 2: continue
            for q in me: inst("street", q, sd * 2.75, y, .05, 3.6 / zt, sd * .5)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=(sd * 2.75, y, .05 + 3.6 * .885)); b = bpy.context.object; b.data.materials.append(bulb); b.visible_shadow = False; put("street", b); l = put("street", lamp("sl", "POINT", energy=330, color=(1, .60, .27), shadow_soft_size=.09)); l.location = (sd * 2.75 - sd * .0, y, .05 + 3.6 * .885)
    bm = bmesh.new(); bm2 = bmesh.new()
    for i, y in enumerate(np.arange(1.5, 60, 3.4)):                                    # strings of small lights across the street
        a, b = np.array([-4.5, y + r.uniform(-.8, .8), 4.6 + r.uniform(-.2, .4)]), np.array([4.5, y + 1.2 + r.uniform(-.8, .8), 4.6 + r.uniform(-.2, .4)]); P = [a + (b - a) * u - np.array([0, 0, 3.4 * u * (1 - u)]) for u in np.linspace(0, 1, 23)]
        for p, q in zip(P[:-1], P[1:]): rod(bm, p, q, .008, 4)
        for p in P[1:-1]: bmesh.ops.create_icosphere(bm2, subdivisions=1, radius=.038, matrix=Matrix.Translation(p - np.array([0, 0, .05])))
    put("street", bm_obj("wire", bm, fr)); o = put("street", bm_obj("fairy", bm2, flat("fairym", (1, .62, .26), e=26))); T = FIRS()
    for x, y, h in ((-3.4, 64, 9), (0, 72, 12), (3.6, 66, 8), (-7, 74, 11), (7.5, 75, 12)): me_, hh = T[r.integers(len(T))]; inst("street", me_, x, y, 0, h / hh, r.uniform(0, 6))
    far("street", -14, .62, True); return dict(sn=Snow("street"))
# ---- 3. the palm by the stream (19:23-26)
def valley():
    r = np.random.default_rng(41); sx = lambda y: 1.0 + 1.5 * np.sin(y / 6.5 + .4) + .05 * y; hz = lambda x, y: .9 * fbm(x / 14, y / 14, 4, 100) * sm(1, 9, np.abs(x - sx(y))) + .10 * fbm(x / 1.6, y / 1.6, 4, 101) + .018 * np.maximum(0, y - 20) - .62 * np.exp(-((x - sx(y)) / 1.05) ** 2) + .22 * sm(8, 40, np.abs(x))
    x = np.concatenate([-90 * np.linspace(1, 0, 160)[:-1] ** 1.7 - 9, np.linspace(-9, 9, 260), 9 + 90 * np.linspace(0, 1, 160)[1:] ** 1.7]); y = -8 + 240 * np.linspace(0, 1, 620) ** 1.8; X, Y = np.meshgrid(x, y, indexing="ij"); gr = pbr("meadow", "leafy_grass", 1 / 1.7, bump=1.2, tint=(1.35, 1.55, 1.05), haze=(90, 900)); put("valley", mesh("meadow", np.stack([X, Y, hz(X, Y)], -1).reshape(-1, 3), gridq(len(x), len(y)), gr))
    w = D.materials.new("water"); n = N(w); pos = n("NewGeometry"); wv = n("TexNoise", i={"Vector": n("Mapping", i={"Vector": pos, "Scale": (2.2, 1.1, 1)}), "Scale": 2.4, "Detail": 4.0}); flow = wv.node.inputs["Vector"].links[0].from_node; out(n, n("BsdfPrincipled", i={"Base Color": (.018, .045, .045, 1), "Roughness": .045, "Specular IOR Level": .8, "Normal": n("Bump", i={"Height": wv, "Strength": .35, "Distance": .05})})); yy = np.linspace(-8, 60, 200); put("valley", mesh("stream", np.stack([np.stack([sx(yy) + q * 1.7, yy, .018 * np.maximum(0, yy - 20) - .27 + 0 * yy], -1) for q in (-1, 1)]).reshape(-1, 3), gridq(2, 200), w))
    # the palm: a leaning trunk of old frond bases, a crown of arching fronds, bunches of dates
    px, py = -.95, 5.2; pz = float(hz(np.array(px), np.array(py))); bark = pbr("palmbark", "palm_tree_bark", 1.1, bump=1.6); H_ = 4.9; tx = lambda u: (px + .55 * u ** 2, py + .1 * u, pz - .2 + H_ * u); K, R = 260, 28; V = []
    for k in range(K): u = k / (K - 1); c = tx(u); ring = (k % 9) / 9; a = np.arange(R) / R * 2 * np.pi; rr = (.215 - .055 * u + .10 * np.exp(-u * 16)) * (1 + .16 * (1 - ring) * (.6 + .4 * np.sin(a * 5 + (k // 9) * 2.4))); V.append(np.stack([c[0] + rr * np.cos(a), c[1] + rr * np.sin(a), np.full(R, c[2])], 1))
    a, j = np.meshgrid(np.arange(K - 1) * R, np.arange(R), indexing="ij"); F = np.stack([a + j, a + (j + 1) % R, a + R + (j + 1) % R, a + R + j], -1).reshape(-1, 4); put("valley", mesh("trunk", np.concatenate(V), F, bark))
    leaf = D.materials.new("frond"); n = N(leaf); rv = n("Attribute", 2, attribute_name="v"); rp = n("ValToRGB", i={0: rv}); e = rp.node.color_ramp.elements; e[0].color, e[1].color = (.055, .115, .022, 1), (.20, .27, .055, 1); out(n, n("MixShader", i={0: .32, 1: n("BsdfPrincipled", i={"Base Color": rp, "Roughness": .42}), 2: n("BsdfTranslucent", i={"Color": (.33, .45, .07, 1)})})); LV, LF, LC, rach = [], [], [], bmesh.new(); top = np.array(tx(1.0)); cnt = 0
    for i in range(58):
        az = i * 2.39996; el = mix(1.35, -.55, (i / 57) ** .85) + r.normal(0, .06); L = r.uniform(2.1, 2.75) * (.8 + .2 * min(1, i / 12)); p = top.copy(); d = el; pts = [p.copy()]
        for q in range(26): d -= (.045 + .055 * (q / 25)) * (1.0 if el > -.2 else .5); p = p + L / 26 * np.array([np.cos(az) * np.cos(d), np.sin(az) * np.cos(d), np.sin(d)]); pts.append(p.copy())
        pts = np.array(pts); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S_ = np.array([-np.sin(az), np.cos(az), 0]); col_ = r.uniform(0, .75) + (.25 if i > 45 else 0)
        for a_, b_ in zip(pts[:-1:2], pts[2::2]): rod(rach, a_, b_, .013, 5)
        for q in np.linspace(3, 25.6, 62):
            k = int(q); f = q - k; c = pts[k] * (1 - f) + pts[min(26, k + 1)] * f; t_ = T[k]; up = np.cross(S_, t_); ll = .50 * np.sin(np.pi * min(1, (q / 26) ** .7 * .93 + .06)) ** .7 + .05
            for sg in (-1, 1): dr = sg * S_ * .80 + t_ * .62 + up * (.26 + r.normal(0, .09)); dr /= np.linalg.norm(dr); wd = np.cross(dr, up); wd = wd / np.linalg.norm(wd) * .013; m_ = c + dr * ll * .55 - np.array([0, 0, .015]); e_ = c + dr * ll - np.array([0, 0, .07 * ll / .5]); LV += [c - wd * .5, c + wd * .5, m_ + wd, m_ - wd, e_ + wd * .1, e_ - wd * .1]; LF += [[cnt, cnt + 1, cnt + 2, cnt + 3], [cnt + 3, cnt + 2, cnt + 4, cnt + 5]]; cnt += 6; LC += [np.clip(col_ + r.normal(0, .08), 0, 1)] * 6
    o = put("valley", mesh("fronds", np.array(LV), LF, leaf)); attr(o, "v", LC); put("valley", bm_obj("rachis", rach, flat("rach", (.30, .30, .08), .5)))
    date = flat("date", (.30, .085, .018), .28); bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=.022); dm = bpy.context.object; dme = dm.data; dme.transform(Matrix.Diagonal((1, 1, 1.55, 1))); dme.materials.append(date); dme.polygons.foreach_set("use_smooth", np.ones(len(dme.polygons), bool)); D.objects.remove(dm); st = bmesh.new(); fall = []
    for i in range(7):
        az = i * 2 * np.pi / 7 + .5; base = top + np.array([np.cos(az) * .16, np.sin(az) * .16, -.02]); c = top + np.array([np.cos(az) * .46, np.sin(az) * .46, -.62 - .1 * (i % 2)]); kn = base + np.array([np.cos(az) * .28, np.sin(az) * .28, .02]); rod(st, base, kn, .018); rod(st, kn, c + np.array([0, 0, .25]), .016)
        for _ in range(95): q = r.normal(0, 1, 3) * np.array([.085, .085, .17]); o = inst("valley", dme, *(c + q), r.uniform(.9, 1.2), r.uniform(0, 6), r.normal(0, .4)); (fall.append((o, np.array(o.location), r.uniform(0, 1.3), r.uniform(-.12, .12, 2))) if r.random() < .16 else None)
        for _ in range(16): q = r.normal(0, 1, 3) * np.array([.07, .07, .14]); rod(st, c + np.array([0, 0, .26]), c + q, .004, 4)
    put("valley", bm_obj("stalks", st, flat("stalk", (.55, .30, .05), .5)))
    G1 = [q for q in model("grass_medium_02")]; F1 = model("fern_02"); S1 = model("shrub_01")
    for _ in range(1500):
        x_, y_ = r.uniform(-7, 7), -1.5 + 17 * r.random() ** 1.3; dd = abs(x_ - float(sx(y_)))
        if dd < 1.12 or np.hypot(x_ - .1, y_ + 1.2) < 1.0: continue
        me, h = G1[r.integers(len(G1))]; inst("valley", me, x_, y_, float(hz(np.array(x_), np.array(y_))) - .03, r.uniform(.5, 1.15) * (.32 / max(h, .1)), r.uniform(0, 6.28))
    for _ in range(46):
        x_, y_ = r.uniform(-6, 7), r.uniform(1.5, 16); 
        if 1.0 < abs(x_ - float(sx(y_))) < 2.6: me, h = (F1 + S1)[r.integers(len(F1 + S1))]; inst("valley", me, x_, y_, float(hz(np.array(x_), np.array(y_))) - .02, r.uniform(.35, .7) / max(h, .2), r.uniform(0, 6.28))
    TR = [q for q in model("tree_small_02") if q[1] > 1.5]
    for _ in range(60):
        x_, y_ = r.uniform(-75, 75), r.uniform(26, 130)
        if abs(x_ - float(sx(y_))) > 4 + y_ * .09: me, h = TR[r.integers(len(TR))]; inst("valley", me, x_, y_, float(hz(np.array(x_), np.array(y_))) - .1, r.uniform(4, 7.5) / h, r.uniform(0, 6.28))
    far("valley", -8, .8); return dict(flow=flow, fall=fall, hz=hz, sx=sx)
# ---- 4. her people at the door (19:27-30)
def village():
    r = np.random.default_rng(51); st = pbr("vstone", "medieval_blocks_02", 1 / 2.6, bump=1.0, tint=(1.25, 1.18, 1.05)); st2 = pbr("vplast", "plastered_stone_wall", 1 / 2.8, bump=1.2, tint=(.95, .80, .62)); fl = pbr("vfloor", "cobblestone_floor_04", 1 / 2.6, bump=1.5, tint=(.80, .68, .55)); wd = pbr("vwood", "wood", 1.0, .8, tint=(.6, .5, .4)) if os.path.exists(os.path.join(AS, "wood_Displacement.jpg")) else flat("vwood", (.09, .05, .028), .75); lit = flat("vlit", (1, .5, .18), e=5)
    x = np.linspace(-6, 6, 120); y = np.linspace(-9, 12, 200); X, Y = np.meshgrid(x, y, indexing="ij"); put("village", mesh("vfl", np.stack([X, Y, .05 * fbm(X / 2, Y / 2, 3, 120)], -1).reshape(-1, 3), gridq(120, 200), fl))
    def wall(name, W, H_, holes, mat, M, t=.55):                                       # a wall with round-topped openings, as a filled curve
        c = D.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = t / 2; q = [(-W / 2, 0), (W / 2, 0), (W / 2, H_), (-W / 2, H_)]; L = [q]
        for hx, hz_, w, h in holes: a = np.linspace(0, np.pi, 18); L.append([(hx - w / 2, hz_), *[(hx - w / 2 * np.cos(k), hz_ + h - w / 2 + w / 2 * np.sin(k)) for k in a], (hx + w / 2, hz_)])
        for P in L: s = c.splines.new("POLY"); s.points.add(len(P) - 1); [setattr(p, "co", (*v, 0, 1)) for p, v in zip(s.points, P)]; s.use_cyclic_u = True
        c.materials.append(mat); o = link(D.objects.new(name, c)); o.matrix_world = M @ Matrix.Rotation(np.pi / 2, 4, "X"); return put("village", o)
    T = Matrix.Translation; wall("front", 7.6, 4.6, [(0, .06, 1.5, 2.65), (-2.35, 1.7, .62, 1.05), (2.35, 1.7, .62, 1.05)], st, T((0, 6, 0)))
    wall("left", 14, 5.6, [(-2.2, .05, 1.1, 2.2), (1.6, 2.5, .6, 1.0), (4.6, 2.5, .6, 1.0)], st2, T((-3.75, -1, 0)) @ Matrix.Rotation(np.pi / 2, 4, "Z")); wall("right", 14, 5.0, [(-3.0, 2.4, .6, 1.0), (1.0, 2.4, .6, 1.0)], st2, T((3.75, -1, 0)) @ Matrix.Rotation(np.pi / 2, 4, "Z"))
    bm = bmesh.new(); box(bm, 0, 9.6, -.1, 7.6, .2, 4.6); box(bm, -3.7, 7.8, 0, .2, 3.6, 4.6); box(bm, 3.7, 7.8, 0, .2, 3.6, 4.6); box(bm, 0, 7.8, 3.3, 7.6, 3.6, .15); box(bm, 0, 6, 4.6, 8.0, .9, .22); box(bm, 0, 5.55, -.02, 2.1, .5, .16); put("village", bm_obj("room", bm, st2)); bm = bmesh.new()
    for i in range(9): rod(bm, (-3.4 + i * .85, 5.2, 4.25), (-3.4 + i * .85, 6.2, 4.25), .06, 8)
    put("village", bm_obj("beams", bm, wd)); bm = bmesh.new()                          # a door standing open on each side
    for s_ in (-1, 1):
        for k in range(5): box(bm, s_ * .86 + s_ * .02, 5.68 - .145 * k, .08, .055, .14, 2.05)
        for z in (.45, 1.65): box(bm, s_ * .90, 5.40, z, .05, .72, .10)
    put("village", bm_obj("doors", bm, wd))
    L = {"door": put("village", lamp("door", "AREA", shape="RECTANGLE", size=1.4, size_y=2.2, energy=0, color=(1, .66, .32))), "in": put("village", lamp("in", "POINT", energy=0, color=(1, .62, .28), shadow_soft_size=.25))}; L["door"].location = (0, 7.3, 1.35); L["door"].rotation_euler = (np.pi / 2, 0, np.pi); L["in"].location = (0, 8.0, 1.2); L["door"].visible_camera = False
    g = D.materials.new("gl"); n = N(g); tc = n("TexCoord", 3); k = n("Value"); e = n("MapRange", interpolation_type="SMOOTHERSTEP", i={"Value": n("VectorMath", 1, operation="LENGTH", i={0: tc}), "From Max": 1.0, "To Min": 1.0, "To Max": 0.0}); out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (1, .62, .25, 1), "Strength": n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: e, 1: 2.0}), 1: k})})})); L["glow"] = k; o = put("village", mesh("halo", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [[0, 1, 2, 3]], g)); o.location = (0, 7.6, 1.3); o.location = (0, 8.6, 1.4); o.scale = (1.9, 1, 2.2); o.visible_shadow = False
    for x_, y_, z_ in ((-3.35, 1.0, 2.6), (3.35, -1.5, 2.5)): l = put("village", lamp("torch", "POINT", energy=42, color=(1, .52, .2), shadow_soft_size=.05)); l.location = (x_, y_, z_); bpy.ops.mesh.primitive_uv_sphere_add(radius=.035, location=(x_, y_, z_)); b = bpy.context.object; b.scale = (1, 1, 1.9); b.data.materials.append(flat("tf", (1, .5, .15), e=60)); b.visible_shadow = False; put("village", b); bm = bmesh.new(); rod(bm, (x_ * 1.13, y_, z_ - .32), (x_, y_, z_ - .04), .028, 8); rod(bm, (x_, y_, z_ - .12), (x_, y_, z_ - .03), .055, 10); put("village", bm_obj("tb", bm, flat("iron", (.03, .03, .03), .5, .8)))
    crowd = []                                                                        # her people: no modern headbands
    for i, (x_, y_, s_) in enumerate(((-1.55, 3.6, 1.0), (1.45, 3.8, .97), (-2.35, 2.5, 1.03), (2.35, 2.7, 1.0), (1.75, 1.35, 1.04), (-2.6, .3, .98), (2.7, .1, 1.0), (-.62, 4.3, .95), (.80, 4.45, .96))):
        e = put("village", link(D.objects.new("crowd", None))); e.location = (x_, y_, .02); yaw = np.pi + .5 * np.arctan2(x_, 6.5 - y_) + r.normal(0, .12); e.rotation_euler = (0, 0, yaw); e.scale = (s_,) * 3
        for o in [o for o in MAN[1:] if o.name not in ("defaultMaterial", "defaultMaterial.001")]: c = link(D.objects.new("c", o.data)); c.matrix_local = o.matrix_local; c.parent = e
        crowd.append((e, yaw, r.uniform(0, 6)))
    return dict(L=L, crowd=crowd)
# ---- 5. the prayer room
def room():
    wh = pbr("rwall", "white_plaster_02", 1 / 2.4, bump=.4, tint=(.93, .86, .74)); cp = D.materials.new("carpet"); n = N(cp); p = n("SeparateXYZ", i={0: n("NewGeometry")}).node; fx = lambda s, k, o: n("Math", operation="PINGPONG", i={0: n("Math", operation="ADD", i={0: s, 1: o}), 1: k}); dx, dy = fx(p.outputs[0], .5, .5), fx(p.outputs[1], .65, .2)
    line = lambda v, a, w: n("Math", operation="COMPARE", i={0: v, 1: a, 2: w}); bord = n("Math", operation="MAXIMUM", i={0: line(dx, .46, .012), 1: n("Math", operation="MAXIMUM", i={0: line(dx, .40, .006), 1: line(dy, .60, .012)})}); dia = n("Math", operation="COMPARE", i={0: n("Math", operation="PINGPONG", i={0: n("Math", operation="ADD", i={0: n("Math", operation="MULTIPLY", i={0: dx, 1: 5.0}), 1: n("Math", operation="MULTIPLY", i={0: dy, 1: 5.0})}), 1: .5}), 1: .25, 2: .035})
    f = n("TexNoise", i={"Vector": n("NewGeometry"), "Scale": 190.0, "Detail": 3.0}); c = n("MixRGB", i={"Fac": n("Math", operation="MULTIPLY", i={0: dia, 1: .28}), 1: (.17, .022, .020, 1), 2: (.50, .30, .10, 1)}); c = n("MixRGB", i={"Fac": bord, 1: c, 2: (.62, .42, .16, 1)}); out(n, n("BsdfPrincipled", i={"Base Color": c, "Roughness": .95, "Sheen Weight": .4, "Normal": n("Bump", i={"Height": f, "Strength": .5, "Distance": .008})}))
    put("room", mesh("carpet", [(-6, -7, 0), (6, -7, 0), (6, 7, 0), (-6, 7, 0)], [[0, 1, 2, 3]], cp))
    def arch(name, W, H_, holes, y, t):
        c = D.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = t / 2; c.bevel_depth = .015; L = [[(-W / 2, 0), (W / 2, 0), (W / 2, H_), (-W / 2, H_)]]
        for hx, hz_, w, h in holes: a = np.linspace(0, 1, 14); s_ = h - .72 * w; L.append([(hx - w / 2, hz_), *[(hx - w / 2 * np.cos(k * np.pi / 2) ** .9, hz_ + s_ + .72 * w * np.sin(k * np.pi / 2) ** 1.05) for k in a[:-1]], (hx, hz_ + h), *[(hx + w / 2 * np.cos(k * np.pi / 2) ** .9, hz_ + s_ + .72 * w * np.sin(k * np.pi / 2) ** 1.05) for k in a[:-1][::-1]], (hx + w / 2, hz_)])
        for P in L: s = c.splines.new("POLY"); s.points.add(len(P) - 1); [setattr(p, "co", (*v, 0, 1)) for p, v in zip(s.points, P)]; s.use_cyclic_u = True
        c.materials.append(wh); o = put("room", link(D.objects.new(name, c))); o.location = (0, y, 0); o.rotation_euler = (np.pi / 2, 0, 0)
    arch("back", 12, 6.4, [(-2.3, .55, 1.15, 3.3), (0, .55, 1.35, 3.8), (2.3, .55, 1.15, 3.3)], 6.6, .5); arch("mid", 12, 6.4, [(0, 0, 5.4, 5.6)], 1.9, .55); bm = bmesh.new(); box(bm, -6, 0, 0, .2, 14, 6.4); box(bm, 6, 0, 0, .2, 14, 6.4); box(bm, 0, 0, 6.4, 12.4, 14.4, .2); box(bm, 0, -7, 0, 12, .2, 6.4); put("room", bm_obj("shell", bm, wh)); g = flat("lat", (.05, .032, .02), .6); bm = bmesh.new()
    for hx, w, h in ((-2.3, 1.15, 3.3), (0, 1.35, 3.8), (2.3, 1.15, 3.3)):
        for k in np.arange(-w / 2, w / 2 + .01, w / 4): rod(bm, (hx + k, 6.6, .55), (hx + k, 6.6, .55 + h), .018)
        for z in np.arange(.55, .55 + h, .36): rod(bm, (hx - w / 2, 6.6, z), (hx + w / 2, 6.6, z), .018)
    put("room", bm_obj("lattice", bm, g)); m = D.materials.new("beam"); n = N(m); uv = n("Attribute", 1, attribute_name="uvw"); s = n("SeparateXYZ", i={0: uv}).node; a = n("Math", operation="MULTIPLY", i={0: n("Math", operation="SINE", i={0: n("Math", operation="MULTIPLY", i={0: s.outputs[0], 1: np.pi})}), 1: n("Math", operation="POWER", i={0: n("Math", operation="SUBTRACT", i={0: 1.0, 1: s.outputs[1]}), 1: 1.3})}); k = n("Value"); k.default_value = .28; out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (1, .74, .42, 1), "Strength": n("Math", operation="MULTIPLY", i={0: a, 1: k})})}))
    for hx, w, h in ((-2.3, 1.15, 3.3), (0, 1.35, 3.8), (2.3, 1.15, 3.3)):
        for q in np.linspace(-.35, .35, 4): d = Vector((-.40, -1, -.62)); z0 = .6 + h * (.55 + q); P0 = Vector((hx, 6.3, z0)); L_ = z0 / .62 * 1.0; P1 = P0 + d * L_; V = [P0 + Vector((-w / 2, 0, 0)), P0 + Vector((w / 2, 0, 0)), P1 + Vector((w / 2, 0, 0)), P1 + Vector((-w / 2, 0, 0))]; o = put("room", mesh("beam", V, [[0, 1, 2, 3]], m)); attr(o, "uvw", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], "FLOAT_VECTOR"); o.visible_shadow = False
    return dict(k=k)
MAKE = dict(mount=mount, street=street, valley=valley, village=village, room=room)
def place(g):
    if g not in BUILT: BUILT[g] = MAKE[g]()
    for q, L in G.items():
        for o in L: o.hide_render = q != g
        for o in L: [setattr(c, "hide_render", q != g) for c in o.children_recursive]
    return BUILT[g]
def man(x, y, yaw=np.pi, z=0.0): B.manO.location = (x, y, z); B.manO.rotation_euler = (0, 0, yaw); show(B.manO, True)
WHERE = dict(hook="street", xmas="street", end="street", heavy="mount", ask="mount", walad="mount", sky="mount", split="mount", fall="mount", palm="valley", be="valley", servant="valley", carry="village", crowd="village", speaks="village", first="village", prayer="room", never="room")
J = {}
def scene(shot, t, T, at):
    """at(name): seconds from the start of this shot to a named moment of times.json."""
    show(B.manO, False); B.fill.energy = 0; g = WHERE[shot]; P = place(g); k = io(t, T)
    if g == "street":
        P["sn"].set(t + dict(hook=0, xmas=40, end=80)[shot]); light("night", 62, 52, 2.6, .26, (.014, .030, .066), (.50, .68, 1), 1.0, (.30, .60, 1.3), 1.2)
        if shot == "hook": man(.12, 2.1); look((mix(.55, .40, k), mix(-3.9, -2.6, k), 1.42), (.25, 10, mix(3.05, 2.85, k)), 30, (.1, 2.1, 1.4), 2.4, t, .010)
        elif shot == "xmas": look((mix(-1.2, -.5, k), mix(6.0, 8.0, k), 1.7), (.5, 24, mix(5.6, 5.0, k)), 34, (0, 17, 3), 2.6, t, .010)
        else: man(.12, 7.2); look((mix(.2, -.1, k), mix(3.6, -.8, k), mix(1.5, 3.3, k)), (.1, 14, mix(2.7, 3.5, k)), 30, (.1, 8, 1.4), 3.0, t, .010)
    elif g == "mount":
        q = dict(crack=0, fall=0, glow=0, sky=0, earth=0); dk = dict(heavy=mix(.95, .75, k), ask=.72, walad=.66, sky=mix(.6, .42, k), split=.40, fall=.44)[shot]; light("storm", 128, 11, 6.2 * dk, .62 * dk, tuple(np.array((.13, .115, .15)) * dk), (1, .60, .34), 1.15, (.95, .92, 1.1), 1.45)
        cam = ((0, -6, 2.4), (0, 300, 92), 32)
        if shot == "heavy": u = t - at("mountains"); q.update(crack=.55 * float(eo(u, 1.5)) if u > 0 else 0, glow=2.2 * float(eo(u, 1.0)) if u > 0 else 0); v = t - at("collapse"); q["crack"] += .25 * float(eo(v, .6)) if v > 0 else 0; q["glow"] += .9 * float(eo(v, .5)) if v > 0 else 0; e = float(eo(t, T)); cam = ((mix(-3, 1, e), mix(-5, -1, e), 2.4), (0, 300, mix(104, 92, e)), mix(26, 37, e))
        elif shot == "ask": cam = ((mix(-4, -1, k), mix(-5, -3, k), 2.2), (0, 300, 96), mix(33, 36, k))
        elif shot == "walad": u = t - at("walad"); q.update(crack=.32 * float(eo(u, .7)) if u > 0 else 0, glow=1.6 * float(eo(u, .6)) if u > 0 else 0); cam = ((2, mix(-5, -2, k), 2.2), (0, 300, 94), 34)
        elif shot == "sky": u = t - at("tears"); q.update(crack=.35, glow=1.3, sky=float(eo(u, 1.6)) if u > 0 else 0); cam = ((-3, -4, 2.0), (0, 300, mix(125, 150, k)), 32)
        elif shot == "split": u = t - at("splits"); q.update(crack=.45, glow=1.8, earth=float(eo(u, 1.3)) if u > 0 else 0); cam = ((.2, mix(-2.4, -1.0, k), mix(3.6, 4.2, k)), (0, 60, mix(9, 12, k)), 28)
        else: u = t - at("crashing") + .35; h = at("hold"); f = min(u, h - at("crashing") + .35) if u > 0 else 0; f = f if u < h - at("crashing") + .35 else f + .10 * (1 - np.exp(-4 * (t - h))); q.update(crack=mix(.5, 1, eo(t, 1.0)), glow=2.6, earth=1, fall=f * .56); cam = ((mix(0, .6, k), mix(-4, 2, k), mix(2.8, 5.0, k)), (0, 300, mix(92, 100, k)), 30)
        P["M"].set(q["crack"], q["fall"], q["glow"]); P["g"].set(q["earth"]); P["rf"].set(q["sky"]); P["du"].set(q["fall"] * 1.2); P["rk"].set(q["fall"] * 1.9); hold = shot == "fall" and t > at("hold"); j = .05 * min(1, q["fall"] * 2) * (0 if hold else 1) + .02 * (shot == "split" and q["earth"] > 0 and q["earth"] < 1); p, a, mm = cam; look((p[0] + j * np.sin(t * 61), p[1], p[2] + j * np.sin(t * 73)), a, mm, (0, 200, 40), 8, t, .012)
    elif g == "valley":
        P["flow"].inputs["Location"].default_value = (0, -.45 * (t + 7), .15 * t)
        for o, p0, t0, d in P["fall"]:
            z = t - at("be") - t0 * .8 if shot == "be" else (9 if shot == "servant" else -1); gz = float(P["hz"](np.array(p0[0] + d[0] * 2), np.array(p0[1] + d[1] * 2))) + .05; o.location = (p0[0] + d[0] * min(z, 1) * 2, p0[1] + d[1] * min(z, 1) * 2, max(gz, p0[2] - 4.4 * z * z)) if z > 0 else tuple(p0)
        if shot == "palm": light("rise", 140, 12, 4.2, .62, (.20, .25, .33), (1, .72, .48), 1.0, (.78, .90, 1.15), 1.1); look((mix(1.15, .75, k), mix(-3.6, -2.3, k), mix(1.05, 1.25, k)), (-.05, 6, mix(3.5, 3.6, k)), 27, (-.9, 5.2, 2.5), 4, t, .008)
        elif shot == "be": f = float(eo(t - at("be"), 1.2)) if t > at("be") else 0; light("rise", 140, mix(12, 14, f), mix(2.6, 7.5, f), mix(.42, .95, f), (.34, .33, .33), (1, .76, .46), 1.1, tuple(mix(np.array((.62, .80, 1.2)), np.array((1.05, 1, .95)), f)), 1.1); look((mix(.75, .55, k), mix(1.6, 2.2, k), mix(.95, 1.1, k)), (-.75, 5.6, mix(4.3, 4.0, k)), 30, (-.6, 5.2, 4), 3, t, .008)
        else: light("rise", 66, 13, mix(5, 7, k), mix(.75, .95, k), (.42, .38, .33), (1, .76, .46), 1.15, (1.05, 1, .95), 1.15); look((mix(1.6, 1.9, k), mix(-4.2, -5.6, k), mix(1.3, 2.7, k)), (.4, 8, mix(3.6, 4.6, k)), 27, (-.9, 5.2, 2.5), 5, t, .008)
    elif g == "village":
        L = P["L"]; q = dict(carry=.22, crowd=.26, speaks=.12, first=1.0)[shot]
        if shot == "speaks": u = t - at("speaks"); q = mix(.12, 1.6, float(eo(u, .45))) if u > 0 else .12
        if shot == "first": q = mix(1.6, 1.1, k)
        L["door"].data.energy = 420 * q; L["in"].data.energy = 120 * q; L["glow"].node.outputs[0].default_value = 2.4 * q; light("night", 215, 34, 3.4, .34, (.03, .035, .05), (.5, .66, 1), 1.0, (.4, .66, 1.2), 1.1)
        for i, (e, yaw, ph) in enumerate(P["crowd"]): show(e, shot != "carry"); e.rotation_euler = (.012 * np.sin(1.3 * t + ph), .012 * np.sin(1.1 * t + 2 * ph), yaw + .05 * np.sin(.9 * t + ph)); 
        if shot == "carry": look((mix(-.5, .0, k), mix(-6.4, -4.4, k), 1.55), (.1, 6, mix(2.75, 2.55, k)), 30, (0, 5, 1.5), 3.2, t, .016)
        elif shot == "crowd": look((mix(.9, .5, k), mix(-3.2, -2.3, k), 1.75), (0, 6, mix(2.8, 2.65, k)), 30, (0, 4, 1.5), 3.2, t, .008)
        elif shot == "speaks": look((.35, mix(-1.4, -.2, k), 1.62), (0, 6, mix(2.45, 2.2, k)), 32, (0, 5, 1.5), 3.2, t, .006)
        else: look((.12, mix(.6, 2.0, k), 1.55), (0, 6.2, mix(2.35, 2.25, k)), 32, (0, 6, 1.5), 3.2, t, .006)
    else:
        light("rise", 68, 32, 13, 2.2, (.4, .35, .3), (1, .78, .50)); man(0, 2.7 - .9); B.fillO.location = (0, -5, 4); B.fillO.rotation_euler = (1.0, 0, 0); B.fill.size = 4; B.fill.energy = 260; B.fill.color = (.75, .85, 1)
        if shot == "prayer": look((mix(.9, .6, k), mix(-4.6, -3.8, k), 1.35), (0, 6, mix(2.75, 2.65, k)), 28, (0, 1.8, 1.3), 4, t, .006)
        else: look((mix(-1.1, -.8, k), mix(-2.6, -2.0, k), 1.25), (.1, 6, mix(2.95, 2.85, k)), 30, (0, 1.8, 1.4), 3.2, t, .006)
if __name__ == "__main__":
    J.update(json.load(open(os.path.join(OUT, "times.json")))); shots = J["shots"]; ends = [s[1] for s in shots[1:]] + [J["end"]]
    def run(j, t): s0 = shots[j][1]; scene(shots[j][0], t, ends[j] - s0, lambda k: J["at"][k] - s0)
    def render(p): t0 = time.time(); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("F", os.path.basename(p), round(time.time() - t0, 1), flush=True)
    if sys.argv[1] == "--stills":
        for a in sys.argv[2:]: n_, t_ = a.split(":"); run(next(i for i, s in enumerate(shots) if s[0] == n_), float(t_)); render(os.path.join(OUT, f"still-{n_}-{t_}.png"))
    else:
        i, k = map(int, sys.argv[2].split("/")); only = sys.argv[3:]; d = os.path.join(OUT, "draft") if B.DRAFT else OUT; os.makedirs(d, exist_ok=True)
        sh = lambda f: max(q for q, s in enumerate(shots) if f / 24 >= s[1] - 1e-3)       # --part i/k [places]: one place at a time keeps the memory down
        for f in [f for f in range(0, round(J["end"] * 24), 2 if B.DRAFT else 1) if not only or WHERE[shots[sh(f)][0]] in only][i::k]:
            j = sh(f); p = os.path.join(d, f"f{f:05d}.png")
            if not os.path.exists(p): run(j, f / 24 - shots[j][1]); cy.seed = f; render(p)
