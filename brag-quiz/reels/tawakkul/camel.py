"""The realistic camel for film.py: "camel" by its Sketchfab author (CC BY 4.0, see CREDITS.md), given a skeleton, a walk and a rope here.
It faces +x, feet on z = 0, about 2.3 m tall. rig() returns an armature; walk_pose() is a pure function of time."""
import numpy as np, bpy
from mathutils import Vector, Matrix
HIND = [(-.75, 1.36), (-.70, 1.00), (-.93, .60), (-.82, .14), (-.64, .02)]            # hip, stifle, hock, fetlock, toe  (x, z)
FORE = [(.60, 1.34), (.36, .66), (.48, .14), (.62, .02)]                              # shoulder, carpus, fetlock, toe
NECK = [(.80, 1.52), (1.08, 1.50), (1.24, 1.78), (1.36, 2.10)]; HEAD = (1.72, 2.12)   # base … poll, muzzle
Y = {"hind": .245, "fore": .26}; CHIN = Vector((1.68, 0, 1.93))
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]; o = next(x for x in new if x.type == "MESH")
    M = o.matrix_world.copy(); o.parent = None; o.data.transform(M); o.matrix_world = Matrix()
    for x in new:
        if x is not o: bpy.data.objects.remove(x)
    o.name = "camel"; return o
def parts(m):
    n = len(m.vertices); P = np.empty(n * 3); m.vertices.foreach_get("co", P); P = P.reshape(-1, 3); _, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True); inv = inv.ravel(); par = np.arange(inv.max() + 1)
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    E = np.empty(len(m.edges) * 2, int); m.edges.foreach_get("vertices", E)
    for a, b in inv[E.reshape(-1, 2)]: par[f(a)] = f(b)
    r = np.array([f(i) for i in inv]); u, c = np.unique(r, return_counts=True); return P, [np.flatnonzero(r == k) for k in u[np.argsort(-c)]]
def rig(o):
    P, ps = parts(o.data); body = max((p for p in ps[:3]), key=lambda i: np.ptp(P[i, 2])); rope = max((p for p in ps[:3] if p is not body), key=lambda i: P[i, 0].min())
    W = {}; w = lambda b: W.setdefault(b, np.zeros(len(P)))
    x, y, z = P.T; isb = np.zeros(len(P), bool); isb[body] = 1
    chain = {}                                                                        # legs: by height, blended over the joints
    for kind, J, xr, blend in (("hind", HIND, (-9, -.45), .07), ("fore", FORE, (.10, .95), .07)):
        for s, sg in (("L", 1), ("R", -1)):
            on = isb & (y * sg > 0) & (x > xr[0]) & (x < xr[1]); fade = 1 - smooth(1.02, 1.42, z)                   # the top of the leg melts into the body
            if kind == "hind": fade = fade * (1 - smooth(-.55, -.40, x))
            else: fade = fade * smooth(.12, .28, x) * (1 - smooth(.74, .92, x))
            left = np.where(on & ~((np.abs(y) < .10) & (x < -.74) & (z < 1.6)), fade, 0.0); zs = [j[1] for j in J]
            for k in range(len(J) - 1):
                lo = zs[k + 1]; f = smooth(lo - blend, lo + blend, z) if k < len(J) - 2 else np.ones(len(P)); w(f"{kind}{s}{k}")[:] += left * f; left = left * (1 - f)
    q = np.array(NECK + [HEAD]); isn = isb & (x > .70); pt = np.stack([x, z], 1); S = np.zeros(len(P)); D = np.full(len(P), 9.0)        # neck: nearest point along the curve
    for k in range(len(q) - 1):
        d = q[k + 1] - q[k]; t = np.clip(((pt - q[k]) @ d) / (d @ d), 0, 1); e = np.linalg.norm(pt - q[k] - t[:, None] * d, axis=1); m = e < D; D[m] = e[m]; S[m] = k + t[m]
    S = np.where(isn, S, 0); head = x > 1.22; S = np.where(isb & head & (z > 2.02), np.maximum(S, 3.0), S)
    left = np.where(isn, smooth(.72, .98, x), 0.0)
    for k in range(4):
        f = 1 - smooth(k + 1 - .35, k + 1 + .35, S) if k < 3 else np.ones(len(P)); w(f"neck{k}")[:] += left * f; left = left * (1 - f)
    tail = isb & (x < -.76) & (np.abs(y) < .10) & (z > .90) & (z < 1.72); w("tail")[tail] = 1 - smooth(1.45, 1.72, z[tail])
    for p in ps:                                                                      # halter goes with the head; rug, saddle and tassels with the back
        if p is not body and P[p, 0].min() > 1.2: w("neck3")[p] = 1
    tot = sum(W.values()); over = tot > 1; 
    for b in W: W[b][over] /= tot[over]
    w("spine")[:] = np.clip(1 - sum(v for b, v in W.items() if b != "spine"), 0, 1)
    a = bpy.data.armatures.new("bones"); A = bpy.data.objects.new("bones", a); bpy.context.scene.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT")
    def bone(n, h, t, par=None):
        b = a.edit_bones.new(n); b.head = h; b.tail = t; b.roll = 0
        if par: b.parent = a.edit_bones[par]
    bone("spine", (-.4, 0, 1.6), (.5, 0, 1.6)); bone("tail", (-.86, 0, 1.70), (-.92, 0, 1.0), "spine")
    for kind, J in (("hind", HIND), ("fore", FORE)):
        for s, sg in (("L", 1), ("R", -1)):
            for k in range(len(J) - 1): bone(f"{kind}{s}{k}", (J[k][0], Y[kind] * sg, J[k][1]), (J[k + 1][0], Y[kind] * sg, J[k + 1][1]), f"{kind}{s}{k-1}" if k else "spine")
    q = NECK + [HEAD]
    for k in range(4): bone(f"neck{k}", (q[k][0], 0, q[k][1]), (q[k + 1][0], 0, q[k + 1][1]), f"neck{k-1}" if k else "spine")
    bpy.ops.object.mode_set(mode="OBJECT")
    for b, v in W.items():
        g = o.vertex_groups.new(name=b); idx = np.flatnonzero(v > .002)
        for i in idx: g.add([int(i)], float(v[i]), "REPLACE")
    # the model's own rope hangs straight down: cut it off below the chin, film.py hangs a simulated one there
    import bmesh; cut = np.zeros(len(P), bool); cut[rope] = P[rope, 2] < 1.84; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(cut)], context="VERTS"); bm.to_mesh(o.data); bm.free()
    md = o.modifiers.new("rig", "ARMATURE"); md.object = A; o.parent = A; return A
# ---- the walk: a camel moves both legs of one side almost together
CYCLE, STRIDE, DUTY = 1.30, 1.16, .62; PH = {"hindL": 0.0, "foreL": .13, "hindR": .5, "foreR": .63}
def foot(ph, amt):                                                                    # ankle offset from rest (forward, up) and how far the foot is tipped
    ph %= 1; R = STRIDE * DUTY / 2
    if ph < DUTY: u = ph / DUTY; return R * (1 - 2 * u) * amt, 0.0, .42 * smooth(.80, 1, u) * amt
    u = (ph - DUTY) / (1 - DUTY); e = u * u * (3 - 2 * u); return R * (-1 + 2 * e) * amt, (.17 * np.sin(np.pi * u) ** 1.2) * amt, (.42 * (1 - smooth(0, .3, u)) + .55 * np.sin(np.pi * min(1, u * 1.15)) * (u < .87) - .12 * smooth(.6, 1, u)) * amt
rot = lambda v, a: np.array([v[0] * np.cos(a) + v[1] * np.sin(a), -v[0] * np.sin(a) + v[1] * np.cos(a)])                     # positive = toe goes down and back
def ik(p, q, l1, l2, side):                                                           # middle joint of two bones from p to q
    d = q - p; L = min(np.linalg.norm(d), (l1 + l2) * .9995); d = d / np.linalg.norm(d); c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); h = np.sqrt(max(0, 1 - c * c)) * l1; return p + d * c * l1 + side * h * np.array([-d[1], d[0]])
ang = lambda v: np.arctan2(v[1], v[0])
def pose(A, t, amt=1.0, ground=lambda leg, dx: 0.0, neck=(0, 0, 0, 0), turn=0.0, tail=0.0):
    """Set the bones for walk time t (s). amt 0 = standing. neck: extra bend per neck bone (rad, + = down). turn: the head looks sideways (rad)."""
    ph = t / CYCLE; bob = (-.028 + .014 * np.cos(4 * np.pi * (ph + .06))) * amt + .004 * np.sin(t * 1.9) * (1 - amt); pitch = .012 * np.sin(4 * np.pi * ph + .6) * amt; roll = .030 * np.sin(2 * np.pi * (ph + .10)) * amt; J = {}
    c = np.array([0, 1.45]); B = lambda p: c + rot(np.array(p) - c, pitch) + np.array([0, bob])
    out = {}
    for leg, o in PH.items():
        kind = leg[:4]; JJ = [np.array(j) for j in (HIND if kind == "hind" else FORE)]; dx, dz, tip = foot(ph + o, amt); g = ground(leg, dx); ank = JJ[-2] + np.array([dx, dz + g + .05 * smooth(.0, .42, abs(tip)) * (dz < .02)]); toe = ank + rot(JJ[-1] - JJ[-2], tip); top = B(JJ[0])
        if kind == "hind": hock = ank + rot(JJ[2] - JJ[3], .55 * tip - .28 * dx); st = ik(top, hock, np.linalg.norm(JJ[1] - JJ[0]), np.linalg.norm(JJ[2] - JJ[1]), 1); pts = [top, st, hock, ank, toe]
        else: car = ik(top, ank, np.linalg.norm(JJ[1] - JJ[0]), np.linalg.norm(JJ[2] - JJ[1]), -1 if tip < .05 and dz < .01 else 1); pts = [top, car, ank, toe]
        for k in range(len(pts) - 1): out[f"{leg}{k}"] = (ang(pts[k + 1] - pts[k]) - ang(JJ[k + 1] - JJ[k]), pts[k])
    return bob, pitch, roll, out, ph
def apply(A, t, amt=1.0, ground=lambda leg, dx: 0.0, neck=(0, 0, 0, 0), turn=0.0, tail=0.0, key=None):
    bob, pitch, roll, legs, ph = pose(A, t, amt, ground); T = Matrix.Translation; Ry = lambda a, c: T(c) @ Matrix.Rotation(-a, 4, "Y") @ T(-Vector(c))       # -a: counter-clockwise in the x-z plane seen from -y
    pb = A.pose.bones; rest = {b.name: b.bone.matrix_local for b in pb}; mats = {}
    S = T((0, 0, bob)) @ Ry(-pitch, (0, 0, 1.45)) @ T((0, 0, 1.0)) @ Matrix.Rotation(roll, 4, "X") @ T((0, 0, -1.0)); mats["spine"] = S
    for b, (a, p) in legs.items():
        J = HIND if b.startswith("hind") else FORE; k = int(b[-1]); yy = Y[b[:4]] * (1 if b[4] == "L" else -1); h = Vector((J[k][0], yy, J[k][1])); mats[b] = T((p[0], yy, p[1])) @ Matrix.Rotation(-a, 4, "Y") @ T(-h)
    N = S; nod = [.030 * np.sin(4 * np.pi * ph + k * .5) * amt + .010 * np.sin(t * .8 + k) for k in range(4)]; nod[3] = -.8 * sum(nod[:3])
    for k in range(4): h = Vector((NECK[k][0], 0, NECK[k][1])); N = N @ T(h) @ Matrix.Rotation(turn * (.18, .22, .25, .35)[k], 4, "Z") @ Matrix.Rotation(nod[k] + neck[k], 4, "Y") @ T(-h); mats[f"neck{k}"] = N
    h = Vector((-.86, 0, 1.70)); mats["tail"] = S @ T(h) @ Matrix.Rotation(.22 * np.sin(t * 2.3) + tail, 4, "X") @ T(-h)
    for n in [b.name for b in pb]:
        b = pb[n]; M = mats[n] @ rest[n]
        if b.parent: b.matrix_basis = (rest[b.parent.name].inverted() @ rest[n]).inverted() @ (mats[b.parent.name] @ rest[b.parent.name]).inverted() @ M
        else: b.matrix_basis = rest[n].inverted() @ M
        if key is not None:
            b.rotation_mode = "QUATERNION"
            for f in ("location", "rotation_quaternion"): b.keyframe_insert(f, frame=key)
    return mats["neck3"] @ CHIN, legs
