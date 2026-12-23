#!/usr/bin/env python3
"""The realistic version of the tawakkul film (#403): Blender (Cycles, CPU) as a module, one still or a run of frames at a time.
  python film.py --stills ask:1.2 tie:.8 …            python film.py --part 0/4 [--fps 30]      frames → out/film/f00000.png, finished ones are skipped
Shots and their times come from out/film/times.json (film_text.py writes it). Sky, sand, camel, robe: see CREDITS.md; assets from fetch_assets.py."""
import os, sys, json, time, numpy as np, bpy
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import camel as C
AS = os.environ.get("ASSETS", os.path.join(HERE, "assets")); OUT = os.path.join(HERE, "out", "film-stop" if os.environ.get("HOOK") == "stop" else "film"); os.makedirs(OUT, exist_ok=True)
DRAFT = bool(os.environ.get("DRAFT")); RES = (270, 480) if DRAFT else (720, 1280); SPP = int(os.environ.get("SPP", 20)); sm = C.smooth; mix = lambda a, b, k: a + (b - a) * k
eo = lambda t, d: 1 - (1 - min(1, max(0, t / d))) ** 3; io = lambda t, d: float(sm(0, d, t))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection; D = bpy.data
def link(o): col.objects.link(o); return o
# ---- the desert: one height function for the dunes, the feet, the rope and the post
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); far = sm(3.5, 26, y) + .55 * sm(5, 22, -y)
    wx = x + 3.1 * np.sin(y * .11 + .7) + 1.4 * np.sin(x * .13 + y * .05); r = lambda p, s: (1 - np.abs(np.sin(p))) ** s
    big = 5.2 * r(wx * .034 + y * .047 + .55, 1.25) + 2.6 * r(wx * .075 - y * .060 + 1.9, 1.3); low = .10 * np.sin(x * .33 + y * .21 + 1) + .07 * np.sin(x * .21 - y * .47) + .03 * np.sin(x * .9 + y * .7)
    return far * big * (.35 + .65 * sm(6, 60, np.abs(y))) + low
def grid(name, X, Y, mat, z=None):
    nx, ny = len(X), len(Y); xx, yy = np.meshgrid(X, Y); zz = H(xx, yy) if z is None else z(xx, yy); V = np.stack([xx, yy, zz], -1).reshape(-1, 3); i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m = D.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set("co", V.ravel()); m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, 4)); m.update(calc_edges=True); m.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); m.materials.append(mat); return link(D.objects.new(name, m)), V
class N:                                                                              # a small helper for shader nodes
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear()
    def __call__(s, kind, _out=0, **k):
        n = s.t.nodes.new("ShaderNode" + kind); links = k.pop("i", {})
        for a, v in k.items(): setattr(n, a, v)
        for a, v in links.items():
            q = n.inputs[a]
            if hasattr(v, "links"): s.t.links.new(v, q)
            else: q.default_value = v
        return n.outputs[_out]
HAZE = {}                                                                             # far dunes melt into the sky's own colour
def haze(n, bsdf, lo=22, hi=150):
    d = n("CameraData", 2); f = n("MapRange", i={"Value": d, "From Min": lo, "From Max": hi, "To Max": .86}); e = n("Emission", i={"Color": (0, 0, 0, 1)}); HAZE.setdefault("nodes", []).append(e.node); return n("MixShader", i={0: f, 1: bsdf, 2: e})
sand = D.materials.new("sand"); n = N(sand); pos = n("NewGeometry"); warp = n("TexNoise", i={"Vector": pos, "Scale": .55, "Detail": 3.0}); big = n("TexNoise", i={"Vector": pos, "Scale": .22, "Detail": 4.0})
wp = n("VectorMath", operation="ADD", i={0: pos, 1: n("VectorMath", operation="SCALE", i={0: n("TexNoise", 1, i={"Vector": pos, "Scale": .9, "Detail": 2.0}), "Scale": .55})})
rip = n("TexWave", 1, wave_type="BANDS", bands_direction="X", wave_profile="TRI", i={"Vector": wp, "Scale": 2.3, "Distortion": 3.2, "Detail": 2.0, "Detail Scale": .8}); amp = n("MapRange", i={"Value": warp, "From Min": .38, "From Max": .62, "To Min": .25, "To Max": 1.0})
gr = n("TexNoise", i={"Vector": pos, "Scale": 420.0, "Detail": 2.0}); gr2 = n("TexNoise", i={"Vector": pos, "Scale": 38.0, "Detail": 5.0, "Roughness": .65})
h1 = n("Math", operation="MULTIPLY", i={0: rip, 1: amp}); b1 = n("Bump", i={"Height": h1, "Strength": .55, "Distance": .018}); b2 = n("Bump", i={"Height": gr2, "Strength": .35, "Distance": .012, "Normal": b1}); b3 = n("Bump", i={"Height": gr, "Strength": .30, "Distance": .002, "Normal": b2})
rmp = n("ValToRGB", i={0: n("Math", operation="ADD", i={0: n("Math", operation="MULTIPLY", i={0: big, 1: .62}), 1: n("Math", operation="MULTIPLY", i={0: gr, 1: .38})})}); cr = rmp.node.color_ramp; cr.elements[0].position, cr.elements[1].position = .30, .72; cr.elements[0].color, cr.elements[1].color = (.36, .205, .105, 1), (.66, .44, .26, 1)
n("OutputMaterial", i={0: haze(n, n("BsdfPrincipled", i={"Base Color": rmp, "Roughness": .82, "Normal": b3, "Specular IOR Level": .25}))}) if False else n.t.links.new(haze(n, n("BsdfPrincipled", i={"Base Color": rmp, "Roughness": .82, "Normal": b3, "Specular IOR Level": .25})), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
PX, PY = (-9.0, 11.0), (-6.4, 2.4)                                                    # the near strip, fine enough for footprints
Xs = np.concatenate([np.linspace(-150, -9, 330)[:-1], np.linspace(-9, 11, 240), np.linspace(11, 150, 330)[1:]]); Ys = np.concatenate([np.linspace(-40, -6.4, 110)[:-1], np.linspace(-6.4, 2.4, 105), 2.4 + 200 * np.linspace(0, 1, 420)[1:] ** 1.7])
inside = lambda x, y: (x > PX[0] + .5) & (x < PX[1] - .5) & (y > PY[0] + .5) & (y < PY[1] - .5)      # the two surfaces overlap for half a metre, so no edge shows
dunes, _ = grid("dunes", Xs, Ys, sand, lambda x, y: H(x, y) - .12 * inside(x, y)); near, NV = grid("near", np.linspace(*PX, 1050), np.linspace(*PY, 460), sand); NV[:, 2] += -.004 + .010 * np.clip(np.minimum.reduce([NV[:, 0] - PX[0], PX[1] - NV[:, 0], NV[:, 1] - PY[0], PY[1] - NV[:, 1]]) / .35, 0, 1); NZ = NV[:, 2].copy()
LAST = [None]
def prints(P):
    """Footprints: a dent, a raised rim, the two toes of a camel. P: (x, y, depth 0-1, heading)."""
    if P == LAST[0]: return
    LAST[0] = P; z = NZ.copy()
    for px, py, d, a in P:
        i = np.flatnonzero((np.abs(NV[:, 0] - px) < .42) & (np.abs(NV[:, 1] - py) < .42))
        if not len(i): continue
        dx, dy = NV[i, 0] - px, NV[i, 1] - py; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); wob = .004 * np.sin(3 * np.arctan2(v, u) + px * 9) + .002 * np.sin(8 * np.arctan2(v, u) + py * 7); r = np.hypot(u / 1.14, v) + wob
        z[i] += d * (-.040 * (1 - sm(.070, .135, r)) + .009 * np.exp(-((r - .165) / .045) ** 2) + .010 * np.exp(-(v / .016) ** 2) * (u > .03) * (r < .13))
    near.data.vertices.foreach_set("co", np.column_stack([NV[:, :2], z]).ravel()); near.data.update()
# ---- things
def tex(n, f, scale, data=False, vec=None):
    im = D.images.load(os.path.join(AS, f), check_existing=True); 
    if data: im.colorspace_settings.name = "Non-Color"
    return n("TexImage", image=im, projection="BOX", projection_blend=.3, i={"Vector": n("Mapping", i={"Vector": vec or n("TexCoord", 3), "Scale": scale})})
wood = D.materials.new("wood"); n = N(wood); g = n("TexNoise", i={"Vector": n("Mapping", i={"Vector": n("TexCoord", 3), "Scale": (26, 26, 1.6)}), "Scale": 1.0, "Detail": 7.0, "Roughness": .62}); r2 = n("ValToRGB", i={0: g}); cr = r2.node.color_ramp; cr.elements[0].position, cr.elements[1].position = .33, .68; cr.elements[0].color, cr.elements[1].color = (.055, .030, .017, 1), (.34, .205, .115, 1)
bw = n("Bump", i={"Height": g, "Strength": .9, "Distance": .02}); n.t.links.new(n("BsdfPrincipled", i={"Base Color": r2, "Roughness": .78, "Normal": bw}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
ropem = D.materials.new("rope"); n = N(ropem); g = n("TexNoise", i={"Vector": n("NewGeometry"), "Scale": 260.0, "Detail": 3.0}); r3 = n("ValToRGB", i={0: g}); cr = r3.node.color_ramp; cr.elements[0].position, cr.elements[1].position = .3, .7; cr.elements[0].color, cr.elements[1].color = (.33, .215, .11, 1), (.74, .56, .34, 1)
n.t.links.new(n("BsdfPrincipled", i={"Base Color": r3, "Roughness": .9, "Normal": n("Bump", i={"Height": g, "Strength": .8, "Distance": .003}), "Sheen Weight": .3}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
class Rope:                                                                           # three twisted strands round a centre line
    def __init__(s, name, n=260, r=.0165, sides=7): s.n, s.r, s.k = n, r, sides; s.o, _ = None, None; s.make(name)
    def make(s, name):
        F = []; k, n = s.k, s.n
        for q in range(3):
            i = np.arange(n - 1)[:, None]; j = np.arange(k)[None]; a = q * n * k; F.append(np.stack([a + i * k + j, a + i * k + (j + 1) % k, a + (i + 1) * k + (j + 1) % k, a + (i + 1) * k + j], -1).reshape(-1, 4))
        F = np.concatenate(F); m = D.meshes.new(name); m.vertices.add(3 * n * k); m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, 4)); m.update(calc_edges=True); m.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); m.materials.append(ropem); s.o = link(D.objects.new(name, m))
    def set(s, P):
        P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], s.n); Q = np.stack([np.interp(u, L, P[:, i]) for i in range(3)], 1)
        for _ in range(3): Q[1:-1] = .25 * Q[:-2] + .5 * Q[1:-1] + .25 * Q[2:]
        T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; A = np.empty_like(T); a = np.cross(T[0], (0.31, .52, .79)); a /= np.linalg.norm(a)
        for i in range(s.n): a = a - T[i] * (a @ T[i]); a /= np.linalg.norm(a) + 1e-9; A[i] = a
        B = np.cross(T, A); ph = u / .085 * 2 * np.pi; V = []; th = np.arange(s.k) / s.k * 2 * np.pi
        for q in range(3): c = ph + q * 2 * np.pi / 3; ctr = Q + s.r * .56 * (np.cos(c)[:, None] * A + np.sin(c)[:, None] * B); V.append((ctr[:, None] + s.r * .60 * (np.cos(th)[None, :, None] * A[:, None] + np.sin(th)[None, :, None] * B[:, None])).reshape(-1, 3))
        s.o.data.vertices.foreach_set("co", np.concatenate(V).ravel()); s.o.data.update()
def verlet(P, Pp, seg, pins, dt=1 / 240, drag=.012):                                  # one step of a rope: gravity, length, the sand
    V = (P - Pp) * (1 - drag); on = P[:, 2] < H(P[:, 0], P[:, 1]) + .024; V[on, :2] *= .55; Q = P + V + np.array([0, 0, -9.81]) * dt * dt
    for _ in range(14):
        for i, p in pins.items(): Q[i] = p
        for par in (0, 1):
            a, b = Q[par:-1:2], Q[par + 1::2]; m = min(len(a), len(b)); d = b[:m] - a[:m]; l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; c = d * (1 - seg / l) * .5; a[:m] += c; b[:m] -= c
        g = H(Q[:, 0], Q[:, 1]) + .017; Q[:, 2] = np.maximum(Q[:, 2], g)
    for i, p in pins.items(): Q[i] = p
    return Q, P
POST = np.array([1.05, -.28]); PZ = float(H(*POST)); PR = .062; PH_ = 1.12
def post():
    import bmesh; m = D.meshes.new("post"); bm = bmesh.new(); rng = np.random.default_rng(4); K, R = 90, 40; vs = []
    for k in range(K + 1):
        z = -.25 + (PH_ + .25) * k / K; ring = []
        for j in range(R): a = 2 * np.pi * j / R; r = PR * (1.10 - .16 * k / K) + .006 * np.sin(3 * a + z * 4) + .0035 * np.sin(9 * a + z * 11) + rng.normal(0, .0009); ring.append(bm.verts.new((np.cos(a) * r + .012 * np.sin(z * 3), np.sin(a) * r, z + (.018 * np.sin(2 * a + 1) if k == K else 0))))
        vs.append(ring)
    for k in range(K):
        for j in range(R): bm.faces.new((vs[k][j], vs[k][(j + 1) % R], vs[k + 1][(j + 1) % R], vs[k + 1][j]))
    c = bm.verts.new((0, 0, PH_ + .012)); [bm.faces.new((vs[K][j], vs[K][(j + 1) % R], c)) for j in range(R)]; bm.to_mesh(m); m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), bool)); m.materials.append(wood); o = link(D.objects.new("post", m)); o.location = (*POST, PZ); return o
postO = post(); KNOT = PZ + .80
def gltf(path):
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(AS, path)); return [o for o in D.objects if o not in a]
def group(objs, name): e = link(D.objects.new(name, None)); [setattr(o, "parent", e) for o in objs if o.parent is None]; return e
lan = group(gltf("wooden_lantern_01/wooden_lantern_01.gltf"), "lantern"); LP = Vector((POST[0] + .165, POST[1] - .05, PZ + .50)); lan.location = LP; lan.scale = (.92,) * 3
glow = D.lights.new("glow", "POINT"); glow.color = (1, .50, .17); glow.shadow_soft_size = .022; glowO = link(D.objects.new("glow", glow)); glowO.location = LP + Vector((0, 0, .235))
peg = bpy.ops.mesh.primitive_cylinder_add(radius=.008, depth=.20, location=(POST[0] + .11, POST[1] - .035, LP.z + .478), rotation=(0, np.pi / 2, 0)); peg = bpy.context.object; peg.data.materials.append(wood)
fm = D.materials.new("flame"); n = N(fm); n.t.links.new(n("Emission", i={"Color": (1, .46, .13, 1), "Strength": 60.0}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(radius=.014, location=LP + Vector((0, 0, .225))); flame = bpy.context.object; flame.scale = (1, 1, 2.0); flame.data.materials.append(fm); flame.visible_shadow = False
for m in [m for m in D.materials if m.name.startswith("wooden_lantern_01_glass")]: n = N(m); n.t.links.new(n("MixShader", i={0: .10, 1: n("BsdfTransparent"), 2: n("BsdfGlossy", i={"Roughness": .08})}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
rng = np.random.default_rng(7); tufts = []                                            # dry grass here and there
for o in gltf("grass_medium_01/grass_medium_01.gltf"):
    if o.type == "MESH" and any(k in o.name for k in ("large", "mid")): tufts.append(o.data); 
    D.objects.remove(o)
for m in {x for d in tufts for x in d.materials}:
    for nd in m.node_tree.nodes:
        if nd.type == "BSDF_PRINCIPLED" and nd.inputs["Base Color"].links:
            src = nd.inputs["Base Color"].links[0].from_socket; hs = m.node_tree.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = .455, .70, 1.9; m.node_tree.links.new(src, hs.inputs["Color"]); m.node_tree.links.new(hs.outputs[0], nd.inputs["Base Color"]); break
def tuft(x, y, s):
    for _ in range(9): o = link(D.objects.new("tuft", tufts[rng.integers(len(tufts))])); a, r = rng.uniform(0, 6.28), .13 * s * rng.uniform(0, 1); X, Yy = x + r * np.cos(a), y + r * np.sin(a); o.location = (X, Yy, float(H(X, Yy)) - .01); o.rotation_euler = (rng.normal(0, .15), rng.normal(0, .15), a); o.scale = (s * rng.uniform(.8, 1.7),) * 3
for x, y, s in ((-2.7, 1.9, 1.5), (3.1, 2.3, 1.3), (-.4, 3.3, 1.7), (5.6, 3.9, 1.8), (-5.2, 3.1, 1.6), (2.0, 5.2, 1.7), (7.9, 2.4, 1.4), (-1.6, -1.9, 1.1), (4.3, -2.0, 1.1), (-7.5, 4.6, 1.9), (9.5, 5.6, 2.0), (.2, 7.5, 2.0)): tuft(x, y, s)
# ---- the man, always from behind or in shadow: a robe and a headcloth, no face
TIPS, HAND = [], {}
def man():
    r = gltf("robe.glb"); ms = [o for o in r if o.type == "MESH"]
    for o in ms: M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix()
    for o in r:
        if o not in ms: D.objects.remove(o)
    k = 1.52 / 156; P = Matrix.Translation((0, 0, 1.52)) @ Matrix.Scale(k, 4) @ Matrix.Translation((-8, 0, -8.7))
    for o in ms:
        o.data.transform(P); q = len(o.data.vertices); V = np.empty(q * 3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); s = np.sign(V[:, 1]); a = np.abs(V[:, 1]); arm = sm(.20, .34, a - .10 * (1.42 - V[:, 2])); th = -.62 * arm * s                       # the sleeves hang down more than in the model
        py, pz = .17 * s, 1.36; dy, dz = V[:, 1] - py, V[:, 2] - pz; V[:, 1], V[:, 2] = np.where(arm > 0, py + dy * np.cos(th) - dz * np.sin(th), V[:, 1]), np.where(arm > 0, pz + dy * np.sin(th) + dz * np.cos(th), V[:, 2]); o.data.vertices.foreach_set("co", V.ravel()); o.data.update(); TIPS.append(V)
    lo = min(V[:, 2].min() for V in TIPS)
    for o, V in zip(ms, TIPS): b = V[:, 2] < .75; V[b, 2] = .75 - (.75 - V[b, 2]) * (.75 - .055) / (.75 - lo); o.data.vertices.foreach_set("co", V.ravel()); o.data.update()                                       # the hem down to the sand
    im = [n.image for m in {m for o in ms for m in o.data.materials} for n in m.node_tree.nodes if n.type == "TEX_IMAGE"][0]; px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); q = px.reshape(-1, 4); b = q[:, 2] > q[:, 0] * .95; q[b, :3] = q[b, :3].mean(1, keepdims=True) * (1.0, .55, .30); im.pixels.foreach_set(px); im.update()      # no blue pattern
    for q in (1, -1): A = np.concatenate(TIPS); A = A[A[:, 1] * q > np.max(A[:, 1] * q) - .06]; HAND[q] = A.mean(0)
    h = gltf("cloth.glb"); hm = [o for o in h if o.type == "MESH"]
    for o in hm: M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix(); o.data.transform(Matrix.Translation((0, 0, 1.55)) @ Matrix.Scale(.235, 4))
    for o in h:
        if o not in hm: D.objects.remove(o)
    for m in {m for o in hm for m in o.data.materials}:
        for nd in m.node_tree.nodes:
            if nd.type == "BSDF_PRINCIPLED": nd.inputs["Base Color"].default_value = (.70, .64, .54, 1) if "khotra" in m.name else (.03, .025, .02, 1); nd.inputs["Roughness"].default_value = .9
    dk = D.materials.new("shade"); n = N(dk); n.t.links.new(n("BsdfPrincipled", i={"Base Color": (.05, .028, .018, 1), "Roughness": .8}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(radius=.080, location=(0, 0, 1.655)); hd = bpy.context.object; hd.scale = (1, .84, 1.22); hd.data.materials.append(dk)
    wt = D.materials.new("thobe"); n = N(wt); n.t.links.new(n("BsdfPrincipled", i={"Base Color": (.62, .57, .48, 1), "Roughness": .9}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.12, radius2=.10, depth=1.0, location=(0, 0, .46)); th = bpy.context.object; th.scale = (.72, 1, 1); th.data.materials.append(wt); th.data.polygons.foreach_set("use_smooth", np.ones(len(th.data.polygons), bool))
    return group(ms + hm + [hd, th], "man")
manO = man()
cam3 = C.load(os.path.join(AS, "camel.glb")); BONES = C.rig(cam3); rope, loops = Rope("rope"), Rope("loops", 200)
def fur(o):                                                                           # a short coat: it catches the light along the edge of the neck and legs
    g = o.vertex_groups.new(name="fur"); P, ps = C.parts(o.data); body = max((p for p in ps[:3]), key=lambda i: np.ptp(P[i, 2])); ok = P[body]; ok = body[(ok[:, 2] > .10)]; g.add([int(i) for i in ok], 1.0, "REPLACE")
    o.modifiers.new("fur", "PARTICLE_SYSTEM"); ps = o.particle_systems[0]; s = ps.settings; s.type = "HAIR"; s.count = 9000; s.hair_length = .020; s.hair_step = 2; s.child_type = "INTERPOLATED"; s.rendered_child_count = 9; s.child_length = 1; s.clump_factor = .25; s.roughness_2 = .010; s.root_radius, s.tip_radius, s.radius_scale = 1.0, .15, .0011; ps.vertex_group_density = "fur"; s.use_advanced_hair = True; s.tangent_factor = 0; s.normal_factor = .008; s.object_align_factor = (0, 0, -.012)
cm = cam3.data.materials[0]
for nd in cm.node_tree.nodes:
    if nd.type == "BSDF_PRINCIPLED": nd.inputs["Roughness"].default_value = .82; nd.inputs["Specular IOR Level"].default_value = .22; nd.inputs["Sheen Weight"].default_value = .25
if os.environ.get("FUR"): fur(cam3)
# ---- light and camera
W = D.worlds.new("sky"); sc.world = W; n = N(W); tc = n("TexCoord"); mp = n("Mapping", i={"Vector": tc}).node; env = n.t.nodes.new("ShaderNodeTexEnvironment"); n.t.links.new(mp.outputs[0], env.inputs[0]); hs = n("HueSaturation", i={"Color": env.outputs[0]}).node; bg = n("Background", i={"Color": hs.outputs[0]}).node; n.t.links.new(bg.outputs[0], n.t.nodes.new("ShaderNodeOutputWorld").inputs[0])
sun = D.lights.new("sun", "SUN"); sunO = link(D.objects.new("sun", sun)); fill = D.lights.new("fill", "AREA"); fill.shape = "DISK"; fill.size = 3; fillO = link(D.objects.new("fill", fill)); cd = D.cameras.new("cam"); cam = link(D.objects.new("cam", cd)); sc.camera = cam; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.dof.use_dof = True
SKY = {"night": ("qwantani_moonrise_puresky.exr", -36.3), "dawn": ("klippad_sunrise_2.exr", -36.0)}                               # file, where its moon or sun is (degrees along the picture)
def light(kind, az, el, power, sky, haze_, tint=(1, 1, 1), sat=1.0, val=1.0):
    f, src = SKY[kind]; env.image = D.images.load(os.path.join(AS, f), check_existing=True); mp.inputs["Rotation"].default_value = (0, 0, np.radians(src - az)); hs.inputs["Saturation"].default_value = sat; bg.inputs[1].default_value = sky
    sun.energy = power; sun.color = tint; sun.angle = np.radians(.6 if kind == "night" else 1.6); d = Vector((np.cos(np.radians(az)) * np.cos(np.radians(el)), np.sin(np.radians(az)) * np.cos(np.radians(el)), np.sin(np.radians(el)))); sunO.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for e in HAZE["nodes"]: e.inputs[0].default_value = (*haze_, 1); e.inputs[1].default_value = 1
def look(p, q, mm, focus=None, f=2.8, t=0, shake=.004):
    p, q = Vector(p), Vector(q); s = lambda a, b: shake * (np.sin(t * a + b) + .5 * np.sin(t * a * 2.3 + b * 3)); p = p + Vector((s(1.3, 0), s(1.1, 2), s(1.7, 4))); p.z = max(p.z, float(H(p.x, p.y)) + .12); cam.location = p; cam.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler(); cam.rotation_euler.rotate_axis("Z", s(.9, 1) * .5); cd.lens = mm; cd.dof.focus_distance = (Vector(focus) - p).length if focus is not None else (q - p).length; cd.dof.aperture_fstop = f
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 3; cy.sample_clamp_indirect = 3; cy.caustics_reflective = cy.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.compression = 20
def bake_walk(x0, t, v=C.STRIDE / C.CYCLE, y=0.0, back=9):                             # where every foot has already come down
    P = []
    for leg, o in C.PH.items():
        rest = (C.HIND[-1][0] + C.HIND[-2][0]) / 2 if leg[0] == "h" else (C.FORE[-1][0] + C.FORE[-2][0]) / 2; yy = y + C.Y[leg[:4]] * (1 if leg[4] == "L" else -1)
        for k in range(-back, 40):
            t0 = (k - o) * C.CYCLE
            if t0 > t: break
            P.append((x0 + v * t0 + rest + C.STRIDE * C.DUTY / 2, yy + .02 * np.sin(k * 5 + o * 9), min(1, (t - t0) / .12), 0))
    return P
def put(x, y=0.0, yaw=0.0): BONES.location = (x, y, float(H(x, y))); BONES.rotation_euler = (0, 0, yaw); bpy.context.view_layer.update()
def step(x, t, amt=1.0, y=0.0, yaw=0.0, **k):
    put(x, y, yaw); z0 = float(H(x, y)); c, s = np.cos(yaw), np.sin(yaw)
    def g(leg, dx): rest = (C.HIND if leg[0] == "h" else C.FORE)[-2][0] + dx; ly = C.Y[leg[:4]] * (1 if leg[4] == "L" else -1); return float(H(x + rest * c - ly * s, y + rest * s + ly * c)) - z0 - .018
    p, _ = C.apply(BONES, t, amt, ground=g, **k); return np.array(BONES.matrix_basis @ p)
V = C.STRIDE / C.CYCLE
def helix(tight, tail):                                                               # the hitch on the post, pulled tight as `tight` goes 0 → 1, and the end that leaves it
    a = np.linspace(0, 2 * np.pi * 3.25, 90); r = PR + .020 + (1 - tight) * .045 * (1 + .5 * np.sin(a * 1.3)); z = KNOT + .036 * (a / (2 * np.pi) - 1.6) * mix(1.5, 1, tight) - (1 - tight) * .03 * np.cos(a); return np.column_stack([POST[0] + r * np.cos(a + 2.4), POST[1] + r * np.sin(a + 2.4), z])
def sag(a, b, slack, n=60): u = np.linspace(0, 1, n)[:, None]; p = np.array(a) * (1 - u) + np.array(b) * u; p[:, 2] -= (4 * u * (1 - u))[:, 0] * slack; p[:, 2] = np.maximum(p[:, 2], H(p[:, 0], p[:, 1]) + .018); return p
def limp(seed=0):                                                                     # a loose end lying from the post out over the sand
    h = helix(.35, 0); a = h[-1]; q = [a, a + (.03, -.03, -.25), (a[0] + .02, a[1] - .10, PZ + .02)]; u = np.linspace(0, 1, 60); x = POST[0] - .02 - 2.0 * u; y = POST[1] - .16 - .55 * u + .16 * np.sin(u * 8) * u; return h, np.vstack([np.array(q), np.column_stack([x, y, H(x, y) + .018])])
SIM = {}
def drag(shot, t, chin, L=3.5, n=70, pre=3.0, end=None):
    """The rope behind a walking camel, simulated from `pre` seconds before the shot. chin(t) → where it hangs from; end(t) → who holds the other end (None: nobody)."""
    s = SIM.get(shot); seg = L / (n - 1)
    if s is None or s["t"] > t + 1e-6: c = chin(-pre); e = end(-pre) if end else None; u = np.linspace(0, 1, n)[:, None]; P = c * (1 - u) + (e if e is not None else c + np.array([-2.2, .1, -c[2] + .02])) * u; s = SIM[shot] = {"t": -pre, "P": P, "Q": P.copy()}
    while s["t"] < t - 1e-9:
        s["t"] += 1 / 240; pins = {0: chin(s["t"])}; e = end(s["t"]) if end else None
        if e is not None: pins[n - 1] = e
        s["P"], s["Q"] = verlet(s["P"], s["Q"], seg, pins)
    return s["P"]
NIGHT = dict(kind="night", az=112, el=13.8, power=1.7, sky=.135, haze_=(.020, .040, .072), tint=(.66, .80, 1), sat=1.15); DAWN = dict(kind="dawn", az=104, el=9.9, power=5.5, sky=.34, haze_=(.60, .36, .20), tint=(1, .56, .26), sat=1.4); AZ = dict(hook=122, end=122, ask=100, ask2=96, wander=108, no=78, keep=106, lose=106, gap=106, tie=118, idle=80, sun=101, plant=101)
def scene(shot, t, T):
    """One moment of one shot. t: seconds into it, T: how long it lasts."""
    for o in (manO, postO, lan, glowO, flame, peg, loops.o, rope.o, cam3, fillO): show(o, True)
    light(**{**(DAWN if shot in ("sun", "plant") else NIGHT), "az": AZ[shot]}); glow.energy = 55 * (1 + .05 * np.sin(t * 11) + .04 * np.sin(t * 17.3)); fill.energy = 0; put(0)
    if shot == "end": t -= T                                                           # the last shot runs up to the first frame of the film, so it loops
    if shot in ("hook", "end"):                                                       # it is walking off, the rope trailing, coming towards us
        show(manO, False); show(loops.o, False); x0 = -2.2; x = lambda s: x0 + V * s; w = lambda s: s + .5; pr = 0
        chin = lambda s: np.array([x(s) + 1.70, 0, float(H(x(s), 0)) + 1.93 + .02 * np.sin(4 * np.pi * w(s) / C.CYCLE)]); c = step(x(t), w(t), turn=-.10 - .16 * io(t - .8, 1.2)); P = drag(shot, t, chin, pre=3.0 if shot == "hook" else T + 2.5); P = P + (c - P[0]) * np.linspace(1, 0, len(P))[:, None] ** 3; rope.set(P); prints(bake_walk(x0 - V * .5, w(t)))
        for o in (postO, lan, glowO, flame, peg): show(o, False)
        k = eo(t, max(T, 2.6)) if t > 0 else .5 * (t / 4) ** 2 * 1.0; fx = x(t) + 1.0; look((fx + mix(2.55, 2.15, k), mix(-3.9, -3.5, k), .50), (fx - mix(.42, .50, k), 0, mix(1.98, 1.92, k)), 33, (x(t) + 1.4, -.1, 1.9), 3.2, t, .010); fill.energy = 120; fill.color = (.78, .86, 1); fillO.location = (fx + 3.4, -4.6, 3.6); aim(fillO, (fx, 0, 1.3))
    elif shot in ("keep", "lose", "gap"):                                             # the same post twice: tied, then only the rope
        show(manO, False); tied = shot == "keep"; k = eo(t, max(T, 1.2)); prints([])
        if tied: c = step(-1.75, t, 0, y=.55, turn=-.35 + .1 * np.sin(t)); h = helix(1, 0); loops.set(h); rope.set(sag(h[0], c, .16)); prints([(-1.75 + a, .55 + b, 1, 0) for a, b in ((-.72, .245), (-.72, -.245), (.55, .26), (.55, -.26))])
        else:
            h, tl = limp(); show(loops.o, False); far = shot == "lose"
            if far: step(3.6 + V * t, t + .3, y=6.2, yaw=.35); prints([(p[0] * 1 - 1.9, p[1] + .5, p[2], 0) for p in bake_walk(-6, 9)])
            else: show(cam3, False); prints([(p[0] - 1.9, p[1] + .5, p[2], 0) for p in bake_walk(-6, 9)])
        if not tied:
            u = np.linspace(0, 1, 90); fall = 1 if far else eo(t - .10, .55); g = np.column_stack([POST[0] - .16 - 1.35 * u, POST[1] - .30 - .55 * u + .22 * np.sin(u * 9) * (1 - .3 * u), 0 * u]); g[:, 2] = H(g[:, 0], g[:, 1]) + .018; up = np.column_stack([POST[0] - PR - .03 - .02 * u, POST[1] - PR - .02 - .03 * u, KNOT - .9 * u]); rope.set(g if fall >= 1 else up * (1 - fall) + g * fall)
        a, b = ((.52, -3.05, .98), (.52, -2.72, .95)) if shot != "gap" else ((.34, -3.3, .70), (.62, -2.45, .78)); k2 = k if shot != "gap" else io(t, T); look(Vector(a).lerp(Vector(b), k2), (.52 if tied else .30, 0, mix(1.52, 1.46, k2) if tied else mix(1.32, 1.26, k2)), 33 if tied else 28, (*POST, KNOT) if tied else (.1, -.4, .1), 2.4, t, .006)
    elif shot == "ask":                                                               # he stands with the rope in his hand, his back to us
        show(loops.o, False); c = step(-1.55, t, 0, y=.95, turn=-.55 + .22 * io(t - 1.2, 1.2), neck=(.06, .04, 0, -.05)); m = (.30, -.62); manO.location = (*m, float(H(*m)) - .05); manO.rotation_euler = (0, 0, np.radians(222) + .03 * np.sin(t * .9)); bpy.context.view_layer.update(); hand = np.array(manO.matrix_basis @ Vector(HAND[-1])); rope.set(np.vstack([sag(c, hand, .30), sag(hand, hand + (.02, -.03, -.62), 0, 14)[1:]]))
        prints([(-1.55 + a, .95 + b, 1, 0) for a, b in ((-.72, .245), (-.72, -.245), (.55, .26), (.55, -.26))]); k = io(t, T); look((mix(1.75, 1.35, k), mix(-5.0, -4.3, k), 1.12), (mix(-.18, -.22, k), 0, mix(2.05, 1.98, k)), 34, (m[0], m[1], 1.3), 2.8, t, .008)
    elif shot == "ask2":                                                              # the camel alone, waiting: nobody is on screen while the Prophet ﷺ is named
        show(loops.o, False); show(manO, False); [show(o, False) for o in (postO, lan, flame, peg)]; c = step(-1.55, t + 2, 0, y=.95, turn=-.95 + .10 * np.sin(t * 1.3), neck=(.05, .04, 0, -.02)); P = sag(c, (c[0] - .06, c[1] - .05, float(H(c[0], c[1])) + .02), 0, 24); rope.set(np.vstack([P, [P[-1] + (-.05 * q, .03 * np.sin(q), 0) for q in range(1, 24)]])); prints([]); k = io(t, T)
        look((mix(1.30, 1.18, k), mix(-3.45, -3.0, k), 1.50), (mix(.26, .22, k), 0, mix(2.06, 2.02, k)), 38, c + (0, 0, .15), 2.2, t, .008); fill.energy = 60; fill.color = (1, .80, .58); fillO.location = (1.8, -2.2, 2.4); aim(fillO, (.1, .6, 1.8))
    elif shot == "wander":                                                            # down at the sand: the rope drops, the feet leave
        show(manO, False); show(loops.o, False); x = lambda s: -2.0 + V * max(0, s - .15); chin = lambda s: np.array([x(s) + 1.70, .15, float(H(x(s), .15)) + 1.93]); rel = -.75; hold = np.array([-.35, -.55, PZ + .95]); s = lambda q: max(0, q - .15) + .9; amt = io(t - .05, .5); step(x(t), s(t), amt, y=.15)
        P = drag("wander", t, chin, 3.1, 64, 2.0, lambda q: hold if q < rel else None); rope.set(P); prints([(p[0], p[1] + .15, p[2], 0) for p in bake_walk(x(t) - V * s(t), s(t))]); k = io(t, T); look((mix(1.25, 1.75, k), mix(-3.4, -3.1, k), .34), (mix(-.15, .55, k), 0, mix(1.55, 1.62, k)), 30, (mix(-.4, .6, k), -.2, .5), 2.8, t, .010)
    elif shot == "no":                                                                # it stops and looks straight at us
        show(manO, False); show(loops.o, False); [show(o, False) for o in (postO, lan, glowO, flame, peg)]; tn = eo(t - .02, .42); c = step(0, 0, 0, turn=-1.42 * tn, neck=(.05 * tn, .06 * tn, .08 * tn, -.05 + .27 * tn)); rope.set(np.vstack([sag(c, (c[0] - .03, c[1] - .02, float(H(c[0], c[1])) + .02), 0, 20), np.column_stack([c[0] - .03 - np.linspace(.03, 1.8, 30), c[1] - .02 + .12 * np.sin(np.linspace(0, 5, 30)), H(c[0] - np.linspace(.03, 1.8, 30), c[1] + 0 * np.linspace(0, 1, 30)) + .02])])); prints(bake_walk(-V * 6, 6))
        k = eo(t, .5); look((2.05, mix(-3.7, -3.0, k), 1.72), (1.22, 0, mix(2.14, 2.20, k)), 44, (c[0], c[1], c[2] + .2), 2.8, t, .008); fill.energy = 30; fill.color = (1, .78, .55); fillO.location = (3.2, -3.4, 2.7); aim(fillO, (1.3, -.3, 2))
    elif shot == "tie":                                                               # the hitch goes tight
        show(manO, False); u = float(json_T["tight"]) - json_T["at"]["tie"]; tt = eo(t - u + .10, .30); c = step(-1.80, t, 0, y=.62, turn=-.30 - .10 * tt); h = helix(tt, 0); loops.set(h); rope.set(sag(h[0], c, mix(.62, .10, tt))); prints([]); k = io(t, T); look((mix(.60, .72, k), mix(-2.05, -1.72, k), 1.02), (mix(.72, .80, k), 0, mix(1.36, 1.28, k)), 36, (*POST, KNOT), 2.0, t, .005 + .012 * (1 - tt))
    elif shot in ("sun", "plant"):                                                    # morning: it is still there
        u = t + (0 if shot == "sun" else 2.2); glow.energy = 1.5; h = helix(1, 0); loops.set(h); c = step(-1.70, u, 0, y=.70, turn=-.28 + .12 * np.sin(u * .7), neck=(.02, .02, 0, -.02)); rope.set(sag(h[0], c, .22)); prints([(-1.7 + a, .7 + b, 1, 0) for a, b in ((-.72, .245), (-.72, -.245), (.55, .26), (.55, -.26))])
        show(manO, False); k = io(t, max(T, 1.5))
        if shot == "sun": look((mix(.40, .30, k), mix(-6.4, -7.1, k), .80), (mix(.34, .30, k), 0, mix(2.45, 2.60, k)), 34, (*POST, 1), 4.0, t, .006)
        else: look((mix(1.75, .85, k), mix(-6.6, -5.9, k), .95), (mix(.42, .25, k), 0, mix(2.50, 2.40, k)), 34, (*POST, 1), 4.0, t, .006)
        fill.energy = 90; fill.color = (1, .80, .60); fillO.location = (-1.5, -6, 3.5); aim(fillO, (-.5, 0, 1.2))
    elif shot == "idle":                                                              # only its footprints
        for o in (manO, postO, lan, glowO, flame, peg, loops.o, rope.o): show(o, False)
        a = 1.15; q = V * 1.9 * t; step(3.4 + q * np.cos(a), 1.9 * t + .2, y=21 + q * 1.9, yaw=a * .8); show(cam3, t < T - 1.0); Pp = []
        for j in range(7): u = j * 1.0; Pp += [(-1.05 + u * .42, -2.3 + u, 1, 1.18), (-.60 + u * .42, -1.8 + u, 1, 1.18), (-1.10 + u * .42, -1.95 + u, .8, 1.18), (-.62 + u * .42, -1.45 + u, .8, 1.18)]
        prints([p for p in Pp if p[1] < 1.75]); k = io(t, T); look((-1.05, mix(-4.9, -4.3, k), 1.02), (mix(-.35, -.15, k), 0, mix(1.55, 1.50, k)), 30, (-.6, -.8, 0), 4.0, t, .006)
def show(o, on):
    o.hide_render = not on
    for c in o.children: 
        if c is not cam3: show(c, on)
def aim(o, q): o.rotation_euler = (Vector(q) - o.location).to_track_quat("-Z", "Y").to_euler()
json_T = {}
if __name__ == "__main__":
    json_T.update(json.load(open(os.environ.get("TIMES") or os.path.join(OUT, "times.json")))); shots = json_T["shots"]; ends = [s[1] for s in shots[1:]] + [json_T["end"]]; json_T["at"] = {n: s for n, s in shots}
    def at(t): i = max(j for j, s in enumerate(shots) if t >= s[1] - 1e-6); return shots[i][0], t - shots[i][1], ends[i] - shots[i][1]
    if sys.argv[1] == "--stills":
        for a in sys.argv[2:]: n_, t_ = a.split(":"); T_ = next(e - s[1] for s, e in zip(shots, ends) if s[0] == n_); scene(n_, float(t_), T_); sc.render.filepath = os.path.join(OUT, f"still-{n_}-{t_}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print("STILL", a, round(time.time() - t0, 1), flush=True)
    else:
        i, k = map(int, sys.argv[2].split("/")); fps = 24; F = range(0, round(json_T["end"] * fps), 2 if DRAFT else 1); cy.seed = 0; F = np.array_split(np.array(F), k)[i]; only = os.environ.get("SHOTS")
        for f in F:
            p = os.path.join(OUT, "draft" if DRAFT else "", f"f{f:05d}.png"); sh = at(f / fps)
            if os.path.exists(p) or (only and sh[0] not in only.split(",")): continue
            t0 = time.time(); scene(*sh); cy.seed = int(f); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("F", f, round(time.time() - t0, 1), flush=True)
