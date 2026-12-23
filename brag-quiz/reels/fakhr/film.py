#!/usr/bin/env python3
"""h13-fakhr (#404): "Don't be proud of your wealth…" (Ibn ʿUthaymīn), over the desert, man and lantern of reels/tawakkul/film.py.
Each thing he names stands in gold before the same man and crumbles on its word; only the lantern lit on "taqwa" stays.
  python film.py --stills wealth:.5 car:1 …        python film.py --part 0/4      frames → out/f00000.png, finished ones are skipped. DRAFT=1: small, every 2nd frame
Times come from out/times.json (film_text.py). Assets: ../tawakkul/fetch_assets.py and fetch_assets.py here; ASSETS=folder."""
import json, os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "tawakkul")); OUT = os.path.join(HERE, "out")
import importlib.util; sp = importlib.util.spec_from_file_location("desert", os.path.join(HERE, "..", "tawakkul", "film.py")); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
import bpy, bmesh
from mathutils import Matrix, Vector
D, H, N, sm, mix, eo, io, link, look, sc, cy = B.D, B.H, B.N, B.sm, B.mix, B.eo, B.io, B.link, B.look, B.sc, B.cy
cy.transparent_max_bounces = 256                                                       # what is eaten away is see-through: too few layers and it hangs there as black patches
for o in (B.rope.o, B.loops.o, B.cam3): D.objects.remove(o)
rng = np.random.default_rng(11)
def show(o, on):
    for x in [o, *o.children_recursive]: x.hide_render = not on
def noise(P, s, seed=0):                                                              # a cheap smooth noise in space
    r = np.random.default_rng(seed); v = 0
    for k in range(3): f = r.normal(0, 1, (4, 3)) * s * 1.9 ** k; v = v + sum(np.sin(P @ q + r.uniform(0, 6.28)) for q in f) * .55 ** k
    return v
def goldmat(name, glow=0.0, base=(1.0, .60, .19), size=1.5, mirror=False):
    """Gold that is eaten away where the field `f` is below `k`, with a hot edge."""
    m = D.materials.new(name); n = N(m); f = n("Attribute", 2, attribute_name="f"); k = n("Value"); k.default_value = -1
    pos = n("TexCoord", 3); g = n("TexNoise", i={"Vector": pos, "Scale": 13.0 / size, "Detail": 6.0, "Roughness": .6}); ro = n("MapRange", i={"Value": g, "From Min": .3, "From Max": .7, "To Min": .02 if mirror else .16, "To Max": .03 if mirror else .40})
    b = n("BsdfPrincipled", i={"Base Color": (*base, 1), "Metallic": 0.0 if glow else 1.0, "Roughness": ro, "Normal": n("Bump", i={"Height": g, "Strength": 0.0 if mirror else .12, "Distance": .007 * size})})
    d = n("Math", operation="SUBTRACT", i={0: f, 1: k}); edge = n("MapRange", i={"Value": d, "From Min": 0.0, "From Max": .022, "To Min": 1.0, "To Max": 0.0}); e = n("Math", operation="ADD", i={0: n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: edge, 1: 2.0}), 1: 4.5}), 1: glow})
    em = n("Emission", i={"Color": (1, .50, .14, 1), "Strength": e}); a = n("Math", operation="GREATER_THAN", i={0: d, 1: 0.0})
    n.t.links.new(n("MixShader", i={0: a, 1: n("BsdfTransparent"), 2: n("AddShader", i={0: b, 1: em})}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m, k
fm = D.materials.new("flake"); n = N(fm); n.t.links.new(n("AddShader", i={0: n("BsdfPrincipled", i={"Base Color": (1, .60, .19, 1), "Metallic": 1.0, "Roughness": .32}), 1: n("Emission", i={"Color": (1, .50, .14, 1), "Strength": .55})}), n.t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
class Thing:
    """One gold thing: a mesh that is eaten from the top and the windward side, and its flakes, carried off to the right."""
    def __init__(s, name, bm, at, size=1.0, edge=.10, n=6000, flake=.016, glowmesh=None, sway=None):
        s.sway = sway; s.at = np.array([at[0], at[1], at[2] if len(at) > 2 else float(H(at[0], at[1]))]); s.fl = flake; s.size = size
        for _ in range(7):
            L = [e for e in bm.edges if e.calc_length() > edge]
            if not L: break
            bmesh.ops.subdivide_edges(bm, edges=L, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); m = D.meshes.new(name); bm.to_mesh(m); bm.free(); s.o = link(D.objects.new(name, m)); s.o.location = s.at
        V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3); F = np.empty(len(m.polygons) * 3, int); m.polygons.foreach_get("vertices", F); F = F.reshape(-1, 3); s.V = V
        lo, hi = V.min(0), V.max(0); q = (V - lo) / (hi - lo + 1e-6); raw = .85 * (1 - q[:, 2]) + .35 * q[:, 0] + .11 * noise(V / size, 2.2, 3); s.lo, s.hi = lo, hi
        srt = np.sort(raw); rank = lambda r: np.interp(r, srt, np.linspace(0, 1, len(srt))); f = rank(raw); a = m.attributes.new("f", "FLOAT", "POINT"); a.data.foreach_set("value", f.astype(np.float32))
        g, k = goldmat(name, size=size); s.ks = [k]; m.materials.clear(); m.materials.append(g)
        if glowmesh is not None:                                                      # the last faces are lit windows
            w, k2 = goldmat(name + "w", mirror=True, base=(.86, .90, .94)) if glowmesh == "mirror" else goldmat(name + "w", 5.0); s.ks.append(k2); m.materials.append(w); lay = m.attributes.get("win"); wv = np.zeros(len(m.polygons), int); lay.data.foreach_get("value", wv); m.polygons.foreach_set("material_index", wv)
        A = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); i = rng.choice(len(F), n, p=A / A.sum()); u = rng.random((n, 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]
        w = np.column_stack([1 - u.sum(1), u]); s.P = (V[F[i]] * w[..., None]).sum(1); s.f = (f[F[i]] * w).sum(1); s.r = rng.random((n, 6)); s.n = n; s.ax = rng.normal(0, 1, (n, 3)); s.ax /= np.linalg.norm(s.ax, axis=1, keepdims=True)
        fmx = D.meshes.new(name + "fl"); fmx.vertices.add(4 * n); fmx.loops.add(4 * n); fmx.loops.foreach_set("vertex_index", np.arange(4 * n)); fmx.polygons.add(n); fmx.polygons.foreach_set("loop_start", np.arange(0, 4 * n, 4)); fmx.update(calc_edges=True); fmx.materials.append(fm); s.d = link(D.objects.new(name + "fl", fmx)); show(s.o, False); show(s.d, False)
    def set(s, t, t0, dur):
        """t0: when it starts to go, dur: how long until it is gone."""
        K = lambda x: 1.06 * np.clip((x - t0) / dur, 0, 1) ** 1.35 - .03; k = float(K(t)); show(s.o, k < 1.0); show(s.d, t > t0)
        for q in s.ks: q.node.outputs[0].default_value = k if t > t0 else -1
        if s.sway: s.o.data.vertices.foreach_set("co", s.sway(s.V, np.full(len(s.V), t)).ravel()); s.o.data.update()
        if t <= t0: return
        tr = t0 + dur * np.clip((s.f + .03) / 1.06, 0, 1) ** (1 / 1.35); age = np.clip(t - tr, 0, None); on = t > tr; p = s.sway(s.P, np.minimum(t, tr)) if s.sway else s.P; r = s.r; z = s.size; heavy = r[:, 0] < .42
        wind = np.where(heavy, .35, 1.5 + 1.6 * r[:, 1]) * z ** .5; dx = wind * age ** 1.55 / (1 + .10 * age); lift = np.where(heavy, -2.6 * age ** 2, (.55 * r[:, 2] - .06) * z ** .5 * age ** 1.3)
        q = np.column_stack([p[:, 0] + dx, p[:, 1] + (r[:, 3] - .5) * .7 * age * z ** .5, p[:, 2] + lift]); tb = np.minimum(age, 1.2)[:, None] * .16 * z ** .5
        q += tb * np.column_stack([np.sin(q[:, 2] * 3.1 / z ** .5 + t * 3 + r[:, 4] * 2), np.sin(q[:, 0] * 2.3 / z ** .5 + t * 2.2 + r[:, 4] * 3), np.sin(q[:, 0] * 2.9 / z ** .5 - t * 2.7 + r[:, 5] * 2)]); q += s.at; g = H(q[:, 0], q[:, 1]) + .006; q[:, 2] = np.maximum(q[:, 2], g)
        sz = s.fl * (.45 + 1.1 * r[:, 5] ** 2) * on * np.clip(1.15 - age / np.where(heavy, 6, 2.6 + 2 * r[:, 2]), 0, 1); a = r[:, 4] * 6.28 + age * (6 + 9 * r[:, 1]) * ~(q[:, 2] <= g + .001); ax = s.ax; h = np.cross(ax, [.3, .5, .8]); h /= np.linalg.norm(h, axis=1, keepdims=True); j = np.cross(ax, h); c, d = np.cos(a)[:, None], np.sin(a)[:, None]; e1, e2 = h * c + ax * d, j
        Q = np.stack([q + (e1 * x + e2 * y) * sz[:, None] for x, y in ((-1, -.7), (1, -.5), (.8, .8), (-.7, .6))], 1); s.d.data.vertices.foreach_set("co", Q.ravel()); s.d.data.update()
# ---- the things, each a bmesh standing on z = 0
def addm(bm, me, M=Matrix()): me = me.copy(); me.transform(M); bm.from_mesh(me); D.meshes.remove(me)
def prim(bm, kind, M, **k): return getattr(bmesh.ops, "create_" + kind)(bm, matrix=M, **k)["verts"]
T, S, R = Matrix.Translation, (lambda x, y, z: Matrix.Diagonal((x, y, z, 1))), (lambda a, ax: Matrix.Rotation(a, 4, ax))
def box(bm, x, y, z, w, d, h): return prim(bm, "cube", T((x, y, z + h / 2)) @ S(w, d, h), size=1)
def cyl(bm, x, y, z, r, h, r2=None, seg=40): return prim(bm, "cone", T((x, y, z + h / 2)), cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
def rod(bm, a, b, r, seg=16): a, b = Vector(a), Vector(b); return prim(bm, "cone", T((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), cap_ends=True, segments=seg, radius1=r, radius2=r, depth=(b - a).length)
def ball(bm, x, y, z, r, sq=1.0): return prim(bm, "uvsphere", T((x, y, z)) @ S(1, 1, sq), u_segments=40, v_segments=24, radius=r)
def smooth(bm, ang=.6):
    for f in bm.faces: f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > ang: e.smooth = False
    return bm
def imported(path, width, yaw=0.0, axis=0, skip=(), lid=0.0):
    """A downloaded model as one mesh, `width` metres along x, standing on z = 0."""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B.AS, path)); new = [o for o in D.objects if o not in a]; [setattr(o, "rotation_mode", "XYZ") or setattr(o, "rotation_euler", (lid, 0, 0)) for o in new if "lid" in o.name]; bpy.context.view_layer.update(); bm = bmesh.new()
    for o in new:
        if o.type == "MESH" and not any(k in o.name.lower() for k in skip): addm(bm, o.data, o.matrix_world)
    for o in new: D.objects.remove(o)
    
    bm.transform(R(yaw, "Z")); P = np.array([v.co for v in bm.verts]); lo, hi = P.min(0), P.max(0); k = width / (hi - lo)[axis]; bm.transform(S(k, k, k) @ T((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); return bm
def wealth():
    bm = imported("treasure_chest/treasure_chest.gltf", 1.25, np.pi * CH, lid=LID); bm.transform(T((0, .25, .12)) @ R(-.10, "X")); c = D.meshes.new("coin"); b = bmesh.new(); cyl(b, 0, 0, 0, .052, .012, seg=20); smooth(b).to_mesh(c); b.free()
    r = np.random.default_rng(2)
    for i in range(620):                                                              # a spill of coins, a heap in and before the chest
        a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .62; x, y = 1.25 * q * np.cos(a), -.15 + .85 * q * np.sin(a); z = max(0, .46 * (1 - q) ** 1.1) * r.uniform(.72, 1); addm(bm, c, T((x, y, z)) @ R(r.normal(0, .5), "X") @ R(r.normal(0, .5), "Y"))
    for i in range(130): a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .5; addm(bm, c, T((.46 * q * np.cos(a), .25 + .24 * q * np.sin(a), .62 + .20 * (1 - q) * r.uniform(.6, 1))) @ R(r.normal(0, .5), "X") @ R(r.normal(0, .5), "Y"))
    return bm
def mirror():                                                                         # an oval glass in a gold frame, on a stand, turned a little to him
    bm = bmesh.new(); lay = bm.faces.layers.int.new("win"); a = np.linspace(0, 2 * np.pi, 73)[:-1]; cz, w, h = 1.30, .52, .84; g = bm.faces.new([bm.verts.new((w * np.cos(q), -.015, cz + h * np.sin(q))) for q in -a]); back = bm.faces.new([bm.verts.new((w * np.cos(q), .02, cz + h * np.sin(q))) for q in a]); g[lay] = 1
    g.normal_update(); g[lay] = 1
    if g.normal.y > 0: g.normal_flip()
    for q0, q1 in zip(a, np.roll(a, -1)):
        for m_, rr in ((1.0, .055), (1.13, .022)): rod(bm, (w * m_ * np.cos(q0), 0, cz + (h + w * (m_ - 1)) * np.sin(q0)), (w * m_ * np.cos(q1), 0, cz + (h + w * (m_ - 1)) * np.sin(q1)), rr, 12)
    for q in a[::3]: ball(bm, w * 1.13 * np.cos(q), 0, cz + (h + w * .13) * np.sin(q), .036)
    for x, z, rr in ((0, .10, .11), (-.13, .05, .07), (.13, .05, .07), (-.24, .0, .045), (.24, .0, .045)): ball(bm, x, 0, cz + h + z + .03, rr)
    for x in (-1, 1): rod(bm, (x * .74, 0, .05), (x * .74, 0, 1.55), .034); ball(bm, x * .74, 0, 1.60, .062); rod(bm, (x * .74, -.36, .04), (x * .74, .36, .04), .036); rod(bm, (x * .74, 0, cz), (x * .56, 0, cz), .024); ball(bm, x * .74, -.36, .05, .05); ball(bm, x * .74, .36, .05, .05)
    rod(bm, (-.74, 0, .22), (.74, 0, .22), .026); smooth(bm); bm.transform(R(.34, "Z")); return bm
def swings():
    bm = bmesh.new(); part = bm.verts.layers.int.new("part"); h = 2.05
    for x in (-1.3, 1.3): rod(bm, (x * 1.06, -.75, 0), (x, 0, h), .038); rod(bm, (x * 1.06, .75, 0), (x, 0, h), .038); rod(bm, (x * 1.03, -.40, .95), (x * 1.03, .40, .95), .022)
    rod(bm, (-1.42, 0, h), (1.42, 0, h), .045)
    for i, x in enumerate((-.58, .58)):
        v = [*rod(bm, (x - .21, 0, .52), (x - .21, 0, h), .011, 8), *rod(bm, (x + .21, 0, .52), (x + .21, 0, h), .011, 8), *box(bm, x, 0, .50, .50, .20, .035)]
        for q in v: q[part] = i + 1
    return smooth(bm)
def arch(bm, lay, x, y, z, w, h, seg=10):                                             # a lit window with a round top and a frame, facing −y
    a = np.linspace(0, np.pi, seg); P = [(x + w / 2, z), *[(x + w / 2 * np.cos(q), z + h - w / 2 + w / 2 * np.sin(q)) for q in a], (x - w / 2, z)]; f = bm.faces.new([bm.verts.new((px, y - .02, pz)) for px, pz in P]); f[lay] = 1; f.normal_update()
    for p, q in zip(P[:-1], P[1:]): rod(bm, (p[0], y - .02, p[1]), (q[0], y - .02, q[1]), w * .09, 6)
def palace():                                                                         # a columned mansion with square towers: never domes or minarets, it must not look like a mosque
    bm = bmesh.new(); lay = bm.faces.layers.int.new("win"); box(bm, 0, 0, -3, 11, 4, 7.0); box(bm, 0, 0, 3.96, 11.4, 4.4, .28); box(bm, 0, -.6, -3, 4.8, 4.0, 3.4); box(bm, 0, -1.6, 3.55, 5.2, 2.2, .5)
    for x in (-2.15, -1.3, 1.3, 2.15): cyl(bm, x, -2.35, .30, .19, 3.25, .16, 24); box(bm, x, -2.35, .12, .50, .58, .30); box(bm, x, -2.35, 3.38, .48, .48, .18)
    a = [bm.verts.new(p) for p in ((-2.7, -2.75, 3.98), (2.7, -2.75, 3.98), (0, -2.75, 5.35), (-2.7, -.5, 3.98), (2.7, -.5, 3.98), (0, -.5, 5.35))]
    for f in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)): bm.faces.new([a[i] for i in f])
    for i in range(3): box(bm, 0, -2.75 - .28 * i, -.55 - .15 * i, 5.4 + .4 * i, .6, .62)
    for x in (-5.4, 5.4): box(bm, x, -.6, -3, 2.0, 2.9, 8.9); box(bm, x, -.6, 5.9, 2.3, 3.2, .22); prim(bm, "cone", T((x, -.6, 7.12)) @ R(np.pi / 4, "Z"), cap_ends=True, segments=4, radius1=1.62, radius2=.02, depth=2.0)
    for x in (-3.3, 3.3):
        for q in (-.9, -.3, .3, .9): box(bm, x + q, -1.95, 4.24, .30, .3, .34)
    arch(bm, lay, 0, -2.62, .15, 1.15, 2.5)
    for x in (-3.9, -3.1, 3.1, 3.9): arch(bm, lay, x, -2.0, .35, .50, 1.25); arch(bm, lay, x, -2.0, 2.2, .50, 1.15)
    for x in (-1.72, 1.72): arch(bm, lay, x, -2.62, .5, .34, 1.4)
    for x in (-5.4, 5.4):
        for z in (.4, 2.3, 4.2): arch(bm, lay, x - .42, -2.05, z, .46, 1.15); arch(bm, lay, x + .42, -2.05, z, .46, 1.15)
    bm.faces.ensure_lookup_table(); return smooth(bm)
def city():
    bm = bmesh.new(); lay = bm.faces.layers.int.new("win"); r = np.random.default_rng(8)
    for x, y, w, h in ((-13, 4, 3.0, 15), (-9.6, 0, 2.6, 21), (-6.4, 3, 2.4, 13), (-3.4, 1, 2.8, 25), (0, 3, 3.2, 34), (3.6, 1, 2.6, 22), (6.6, 3, 2.6, 28), (10, 0, 2.8, 17), (13.4, 3, 3.0, 23), (-16.5, 2, 2.8, 19), (17, 2, 3, 14)):
        box(bm, x, y, -5, w, w, h + 5); box(bm, x, y, h, w * .7, w * .7, h * .07); cyl(bm, x, y, h * 1.07, .12, h * .16, .02, 8); nx, nz = 5, int(h / 1.05)
        for i in range(nx):
            for j in range(nz):
                if r.random() < .55: a, b, z = x - w / 2 + (i + .22) * w / nx, w / nx * .56, 1 + j * 1.0; f = bm.faces.new([bm.verts.new(p) for p in ((a, y - w / 2 - .03, z), (a + b, y - w / 2 - .03, z), (a + b, y - w / 2 - .03, z + .55), (a, y - w / 2 - .03, z + .55))]); f[lay] = 1
    return smooth(bm)
PIV = 2.05
def sway(V, t):                                                                       # the two seats swing on their own; the frame stands still
    V = V.copy(); m = (np.abs(np.abs(V[:, 0]) - .58) < .27) & (np.abs(V[:, 1]) < .15) & (V[:, 2] < PIV - .05); a = np.where(V[:, 0] < 0, .42 * np.sin(2.6 * t + .4), .36 * np.sin(2.5 * t + 2.2)) * m; y, z = V[:, 1], V[:, 2] - PIV; V[:, 1], V[:, 2] = y * np.cos(a) - z * np.sin(a), PIV + y * np.sin(a) + z * np.cos(a); return V
MAKE = {"wealth": lambda: Thing("wealth", wealth(), (.42, 2.5), 1.5, .09, 8000, .017),
        "beauty": lambda: Thing("beauty", mirror(), (.50, 2.3), 1.5, .06, 7000, .015, glowmesh="mirror"),
        "body": lambda: Thing("body", imported("dumbbell.glb", 1.9), (.45, 2.5), 1.5, .08, 7000, .018),
        "children": lambda: Thing("children", swings(), (.55, 3.2), 1.6, .07, 6500, .017, sway=sway),
        "palace": lambda: Thing("palace", palace(), (2.2, 24, 1.6), 8, .55, 15000, .075, glowmesh=True),
        "car": lambda: Thing("car", imported("car.glb", 3.5, CARYAW), (1.02, 4.9), 2.2, .10, 9000, .020),
        "city": lambda: Thing("city", city(), (4, 62, 2.0), 22, 1.3, 20000, .20, glowmesh=True)}
CH = float(os.environ.get("CH", 0)); LID = float(os.environ.get("LID", -1.9)); CARYAW = float(os.environ.get("CARYAW", .5)); THINGS = {}
def thing(k):
    if k not in THINGS: THINGS[k] = MAKE[k]()
    return THINGS[k]
key = D.lights.new("key", "AREA"); key.shape = "DISK"; keyO = link(D.objects.new("key", key)); rim = D.lights.new("rim", "AREA"); rim.shape = "DISK"; rimO = link(D.objects.new("rim", rim))
def lamp(l, o, p, q, size, e, c): o.location = p; o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); l.size = size; l.energy = e; l.color = c
WARM, COOL = (1, .72, .42), (.62, .78, 1)
def man(x, y, yaw=np.pi / 2): B.manO.location = (x, y, float(H(x, y)) - .02); B.manO.rotation_euler = (0, 0, yaw); show(B.manO, True)
grass = []
def sprouts():                                                                        # green blades round the man and the lantern, grown by `scale`
    r = np.random.default_rng(3)
    for i in range(980):
        a, q = r.uniform(0, 6.28), r.uniform(.02, 1) ** .60 * 3.4; x, y = .35 + q * np.cos(a), .1 + .8 * q * np.sin(a); o = link(D.objects.new("sprout", GREEN[r.integers(len(GREEN))])); o.location = (x, y, float(H(x, y)) - .01); o.rotation_euler = (r.normal(0, .12), r.normal(0, .12), r.uniform(0, 6.28)); grass.append((o, q, r.uniform(.8, 1.7)))
GREEN = []
def greens():
    for d in B.tufts:
        g = d.copy(); GREEN.append(g)
        for i, m in enumerate(g.materials):
            m2 = m.copy(); g.materials[i] = m2
            for nd in m2.node_tree.nodes:
                if nd.type == "HUE_SAT": nd.inputs["Hue"].default_value, nd.inputs["Saturation"].default_value, nd.inputs["Value"].default_value = .55, 1.25, 4.0
def scene(shot, t, T):
    for o in (B.manO, B.postO, B.lan, B.glowO, B.flame, B.peg, B.fillO): show(o, False)
    for x in THINGS.values(): show(x.o, False); show(x.d, False)
    for o, *_ in grass: show(o, False)
    B.prints([]); B.glow.energy = 0; B.fill.energy = 0; key.energy = rim.energy = 0; night = dict(B.NIGHT); at = SPEC.get(shot, {}); k = io(t, T)
    if shot in ("wealth", "beauty", "body", "children", "car"):                       # the same man, from behind; the thing before him
        th = thing(shot); B.light(**{**night, "az": at["az"]}); th.set(t, at["go"], at["dur"]); man(-.52, .15); a = th.at; h = th.hi[2]
        lamp(key, keyO, (a[0] - 2.6, a[1] - 2.4, a[2] + 3.0), (a[0], a[1], a[2] + h * .45), 1.6, 330, WARM); lamp(rim, rimO, (a[0] + 2.8, a[1] + 2.2, a[2] + 2.2), (a[0], a[1], a[2] + h * .5), 1.2, 210, COOL)
        x, y, z = at["cam"]; look((x + mix(-.10, .10, k), y + mix(0, .30, k), z), (at["to"][0], 2.5, at["to"][1]), at["mm"], (a[0], a[1] - .3, a[2] + .8), 4.0, t, .010)
    elif shot == "palace":
        th = thing("palace"); B.light(**{**night, "az": 116}); th.set(t, .52, .95); man(-.45, .2); a = th.at; lamp(key, keyO, (a[0] - 12, a[1] - 13, 13), (a[0], a[1], 4), 6, 14000, WARM); lamp(rim, rimO, (-2.2, -1.6, 2.6), (-.45, .2, 1.2), 1, 28, COOL)
        look((.15, -3.9 + .4 * k, 1.15), (.45, 8, 2.75), 34, (0, 14, 2), 4, t, .010)
    elif shot == "world":                                                             # everything at once, then none of it
        u = at["go"]; B.light(**{**night, "az": 116}); man(-.25, .3)
        for i, (q, p) in enumerate((("city", 0), ("palace", .10), ("car", .16), ("wealth", .22), ("beauty", .05))): thing(q).set(t, u + p, 1.25)
        lamp(key, keyO, (-14, 4, 15), (4, 30, 6), 8, 26000, WARM); lamp(rim, rimO, (-2.6, .2, 3.4), (.6, 2.8, .6), 1.6, 380, WARM); look((mix(.10, -.10, k), mix(-5.4, -6.6, k), mix(1.35, 1.75, k)), (.5, 10, mix(3.1, 3.5, k)), 30, (0, 6, 1), 5.6, t, .012)
    elif shot == "but":                                                               # alone in the dark; the lantern lights on its word
        for o in (B.postO, B.lan, B.peg): show(o, True)
        on = t - at_taq(); f = float(eo(on, .5)) if on > 0 else 0; B.light(**{**night, "az": 128, "sky": .090, "power": 1.15}); man(.10, .35); show(B.flame, on > 0); show(B.glowO, True); B.glow.energy = 95 * f * (1 + .06 * np.sin(t * 11) + .05 * np.sin(t * 17.3)); lamp(rim, rimO, (2.6, 3.0, 2.8), (.2, .3, 1.2), 1.2, 26, COOL)
        kk = io(t, T); look((mix(.20, .62, kk), mix(-5.2, -3.1, kk), mix(1.35, 1.28, kk)), (.55, .3, mix(1.95, 1.62, kk)), 34, (.6, 0, 1.0), 4, t, .010)
    else:                                                                             # dawn: green comes up round the light that stayed
        for o in (B.postO, B.lan, B.peg, B.flame, B.glowO): show(o, True)
        if not grass: greens(); sprouts()
        B.light(**{**B.DAWN, "az": 100}); man(.10, .35); B.glow.energy = 40 * (1 + .06 * np.sin(t * 11)); lamp(key, keyO, (-3.0, -3.6, 2.6), (.4, .2, .8), 2.4, 190, (1, .80, .58))
        for o, q, s in grass: g = float(eo(t - .15 - q * .42, .95)) if t > .15 + q * .42 else 0; show(o, g > 0); o.scale = (s * (.5 + .5 * g), s * (.5 + .5 * g), s * max(g, .001) * 1.25)
        look((mix(.62, .30, k), mix(-3.0, -4.6, k), mix(.95, 1.55, k)), (.50, .3, mix(1.62, 2.10, k)), 34, (.4, 0, .9), 4.5, t, .010)
SPEC = {"wealth": dict(az=112, go=1.1, dur=1.05, cam=(-.25, -3.0, 1.45), to=(.18, 1.55), mm=33), "beauty": dict(az=104, go=0.5, dur=0.86, cam=(-.12, -3.0, 1.28), to=(.14, 1.70), mm=33), "body": dict(az=120, go=0.66, dur=0.88, cam=(-.35, -2.8, 1.35), to=(.16, 1.50), mm=33),
        "children": dict(az=108, go=0.72, dur=0.9, cam=(.0, -3.1, 1.30), to=(.26, 1.72), mm=33), "car": dict(az=116, go=0.5, dur=0.88, cam=(-.10, -4.2, 1.45), to=(.50, 1.75), mm=33), "world": dict(go=1.45)}
J = {}
def at_taq(): return J["taqwa"] - dict(J["shots"])["but"]
if __name__ == "__main__":
    J.update(json.load(open(os.path.join(OUT, "times.json")))); SPEC["world"]["go"] = J["ever"] - dict(J["shots"])["world"] - .15; shots = J["shots"]; ends = [s[1] for s in shots[1:]] + [J["end"]]
    def render(p): t0 = time.time(); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("F", os.path.basename(p), round(time.time() - t0, 1), flush=True)
    if sys.argv[1] == "--stills":
        for a in sys.argv[2:]: n_, t_ = a.split(":"); T_ = next(e - s[1] for s, e in zip(shots, ends) if s[0] == n_); scene(n_, float(t_), T_); render(os.path.join(OUT, f"still-{n_}-{t_}.png"))
    else:
        i, k = map(int, sys.argv[2].split("/")); d = os.path.join(OUT, "draft") if B.DRAFT else OUT; os.makedirs(d, exist_ok=True)
        for f in np.array_split(np.arange(0, round(J["end"] * 24), 2 if B.DRAFT else 1), k)[i]:
            j = max(q for q, s in enumerate(shots) if f / 24 >= s[1] - 1e-3); p = os.path.join(d, f"f{f:05d}.png")
            if not os.path.exists(p): scene(shots[j][0], f / 24 - shots[j][1], ends[j] - shots[j][1]); cy.seed = int(f); render(p)
