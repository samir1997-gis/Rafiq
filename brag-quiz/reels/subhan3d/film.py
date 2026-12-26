#!/usr/bin/env python3
"""h16-subhan (#410): what is hidden inside SubhanAllah, whispered: the root of swimming, the sun and moon in their orbits (21:33), Yunus's call from the dark (21:87).
Built on ../walad/film.py (its man, helpers and skies). Yunus, peace be upon him, is never shown: only a small light in the dark.
  python film.py --stills hook:.5 swim:1 …     python film.py --part 0/2 [sea|deep|belly|space]     frames → out/full/hook-0000.png, finished ones are skipped. DRAFT=1: small, every 2nd frame, out/draft
Times come from out/times.json (film_text.py). Assets: ../tawakkul, ../walad and fetch_assets.py here; ASSETS=folder."""
import importlib.util, json, os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("walad", os.path.join(HERE, "..", "walad", "film.py")); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
import bpy, bmesh
from mathutils import Matrix, Vector
B, D, N, sm, mix, eo, io, link, look, sc, cy = W.B, W.D, W.N, W.sm, W.mix, W.eo, W.io, W.link, W.look, W.sc, W.cy
put, mesh, fbm, gridq, pbr, flat, lamp, show, light, man, out = W.put, W.mesh, W.fbm, W.gridq, W.pbr, W.flat, W.lamp, W.show, W.light, W.man, W.out
val = lambda s, v: setattr(s.node.outputs[0], "default_value", v)
def creature(g, path, length, colour=None, rough=.7):
    """An animated model under one empty: head to −y … we turn it with the empty. Returns the empty."""
    r = B.gltf(path); act = max(D.actions, key=lambda a: a.frame_range[1] if a.users else 0); e = link(D.objects.new(path, None)); put(g, e)
    for o in list(r):
        if o.type == "MESH" and o.name.startswith("Icosphere"): D.objects.remove(o); r.remove(o)
    for o in r:
        if o.parent is None: o.parent = e
        if o.type == "MESH" and colour: m = flat("c" + o.name, colour, rough); o.data.materials.clear(); o.data.materials.append(m)
        if o.type == "MESH" and colour and not o.name.endswith("_0"):                  # loose clothes, not a tight suit
            q = o.modifiers.new("join", "WELD"); q.merge_threshold = .02; x = D.textures.new("folds", "CLOUDS"); x.noise_scale = 1.1; q = o.modifiers.new("loose", "DISPLACE"); q.texture = x; q.strength = .75; q.mid_level = -.1; q = o.modifiers.new("ease", "SMOOTH"); q.factor = .5; q.iterations = 5
    sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = np.concatenate([np.array([(o.matrix_world @ v.co)[:] for v in o.evaluated_get(dg).data.vertices]) for o in r if o.type == "MESH"]); lo, hi = P.min(0), P.max(0); k = length / (hi - lo).max()
    f = link(D.objects.new(path + "0", None)); [setattr(o, "parent", f) for o in r if o.parent == e]; f.parent = e; f.scale = (k,) * 3; f.location = tuple(-k * (lo + hi) / 2); print(path, "axes", (hi - lo).round(1), "scale", round(k, 4)); return e
# ---- 1. the sea and its shore
YS = np.concatenate([np.linspace(-14, 1, 40)[:-1], np.linspace(1.0, 30, 260)[:-1], 30 + 1500 * np.linspace(0, 1, 170) ** 2.2]); XS = np.sinh(np.linspace(-1, 1, 320) * 7) / np.sinh(7) * 900
def sea():
    X, Y = np.meshgrid(XS, YS, indexing="ij"); m = D.materials.new("water"); n = N(m); pos = n("NewGeometry"); tv = n("CombineXYZ"); body = n("RGB"); T1 = n("VectorMath", operation="ADD", i={0: pos, 1: tv}); T2 = n("VectorMath", operation="SUBTRACT", i={0: pos, 1: tv})
    h = n("Math", operation="ADD", i={0: n("TexNoise", i={"Vector": T1, "Scale": 1.1, "Detail": 6.0, "Roughness": .55}), 1: n("Math", operation="MULTIPLY", i={0: n("TexNoise", i={"Vector": T2, "Scale": 4.2, "Detail": 4.0}), 1: .35})})
    foam = n("NewGeometry"); fo = n("Attribute", 2, attribute_name="foam"); fn = n("TexNoise", i={"Vector": T1, "Scale": 5.5, "Detail": 8.0, "Roughness": .7}); ff = n("MapRange", interpolation_type="SMOOTHSTEP", i={"Value": n("Math", operation="ADD", i={0: fn, 1: fo}), "From Min": 1.02, "From Max": 1.20})
    w = n("BsdfPrincipled", i={"Base Color": body, "Roughness": .07, "IOR": 1.33, "Normal": n("Bump", i={"Height": h, "Strength": .55, "Distance": .10})}); fm = n("BsdfPrincipled", i={"Base Color": (.80, .86, .88, 1), "Roughness": .9}); out(n, B.haze(n, n("MixShader", i={0: ff, 1: w, 2: fm}), 60, 1100))
    o = put("sea", mesh("sea", np.stack([X, Y, 0 * X], -1).reshape(-1, 3), gridq(*X.shape), m)); W.attr(o, "foam", np.zeros(X.size))
    gx, gy = np.meshgrid(np.linspace(-40, 40, 300), np.linspace(-14, 9, 160), indexing="ij"); sand = put("sea", mesh("shore", np.stack([gx, gy, shore(gx, gy)], -1).reshape(-1, 3), gridq(*gx.shape), pbr("beach", "coast_sand_05", 1 / 2.6, bump=1.0, tint=(.86, .74, .60), wrap=wet)))
    # the wave: a face that rises, hollows and throws its lip; u along it, s up it
    u, s = np.meshgrid(np.linspace(-60, 60, 420), np.linspace(0, 1, 170), indexing="ij"); wm = D.materials.new("wave"); n = N(wm); a = n("Attribute", 2, attribute_name="up"); p = n("NewGeometry"); st = n("Mapping", i={0: p, "Scale": (1.5, .25, .22)}); q = n("TexNoise", i={"Vector": st, "Scale": 1.6, "Detail": 9.0, "Roughness": .62}); tw = n("CombineXYZ"); st.node.inputs["Location"].default_value = (0, 0, 0); n.t.links.new(tw, st.node.inputs["Location"])
    f = n("MapRange", interpolation_type="SMOOTHSTEP", i={"Value": n("Math", operation="ADD", i={0: q, 1: n("Math", operation="MULTIPLY", i={0: a, 1: .42})}), "From Min": .70, "From Max": .98}); glow = n("RGB"); gs = n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: a, 1: 2.2}), 1: n("Value")}); 
    b = n("BsdfPrincipled", i={"Base Color": (.010, .055, .070, 1), "Roughness": .10, "IOR": 1.33, "Normal": n("Bump", i={"Height": q, "Strength": .9, "Distance": .55}), "Emission Color": (.03, .30, .34, 1), "Emission Strength": n("Math", operation="MULTIPLY", i={0: a, 1: .22})}); out(n, n("MixShader", i={0: f, 1: b, 2: n("BsdfPrincipled", i={"Base Color": (.72, .82, .86, 1), "Roughness": .9, "Normal": n("Bump", i={"Height": q, "Strength": 1.0, "Distance": .4})})}))
    wo = put("sea", mesh("bigwave", np.zeros((u.size, 3)), gridq(*u.shape), wm)); W.attr(wo, "up", s); rk = W.model("namaqualand_boulder_03")[0]; rock = W.inst("sea", rk[0], 0, 1.2, -.75, 2.1 / rk[1], .6); swim = creature("sea", "swimmer.glb", 2.3, (.006, .016, .024), .95)
    ours = {q for L in W.G.values() for x in L for q in (x, *x.children_recursive)} | W.KEEP
    for x in [x for x in sc.objects if x not in ours and x.type in ("MESH", "EMPTY")]: D.objects.remove(x)      # the boulder's own object, left where it was loaded
    return dict(o=o, X=X, Y=Y, tv=tv.node, body=body.node, wo=wo, u=u, s=s, tw=tw.node, rock=rock, swim=swim, sand=sand)
def shore(x, y): return .10 - .085 * (y + 1.0) - .05 * np.maximum(0, y - 2) + .06 * fbm(x / 3, y / 3, 4, 201) + .02 * fbm(x / .5, y / .5, 3, 202)
def wet(n, c, r, nm):                                                                 # the sand darkens and shines where the water has been
    f = n("MapRange", interpolation_type="SMOOTHSTEP", i={"Value": n("SeparateXYZ", 2, i={0: n("NewGeometry")}), "From Min": .02, "From Max": .11}); return n("MixRGB", i={"Fac": f, 1: n("MixRGB", blend_type="MULTIPLY", i={"Fac": 1.0, 1: c, 2: (.42, .40, .40, 1)}), 2: c}), n("MapRange", i={"Value": f, "To Min": .16, "To Max": .9}), nm
def set_sea(P, t, amp=.10, body=(.004, .022, .030), big=0.0, by=16.0, wake=None, rock=False, swim=None, sand=True):
    """amp: how high the swell is (m); big: the wave, 0 none … 1 standing over him at `by`; wake: where the swimmer is; swim: (x, y, z, yaw)."""
    X, Y = P["X"], P["Y"]; z = np.zeros_like(X); r = np.random.default_rng(3)
    for i in range(9): L = 26 / 1.55 ** i; a_ = np.pi / 2 + r.uniform(-.8, .8); k = 2 * np.pi / L; ph = k * (X * np.cos(a_) + Y * np.sin(a_)) + np.sqrt(9.8 * k) * t * .8 + r.uniform(0, 6.3); z += L / 26 * (1 - 2 * np.abs(np.sin(ph / 2)) ** 1.2) * (np.hypot(X, Y) < 40 * L)
    z = amp * z * (sm(.5, 9, Y) if sand else 1); fo = np.zeros_like(X)
    if sand: ed = .05 * np.sin(t * .9) + .03; z += ed; fo = .62 * np.exp(-((z - shore(X, np.minimum(Y, 9)) - .015) / .022) ** 2) * (Y < 8)
    if wake: dx, dy = X - wake[0], wake[1] - Y; fo = np.maximum(fo, (.60 * np.exp(-((np.abs(dx) - .10 - .20 * np.maximum(dy, 0)) / (.07 + .03 * np.maximum(dy, 0))) ** 2) + .52 * np.exp(-(dx / .20) ** 2)) * (dy > -.9) * np.exp(-np.maximum(dy, 0) / 4.5)); z += .05 * np.exp(-((np.abs(dx) - .10 - .20 * np.maximum(dy, 0)) / .12) ** 2) * (dy > -.9) * np.exp(-np.maximum(dy, 0) / 4)
    V = np.stack([X, Y, z], -1); P["o"].data.vertices.foreach_set("co", V.astype(np.float32).ravel()); P["o"].data.attributes["foam"].data.foreach_set("value", fo.astype(np.float32).ravel()); P["o"].data.update(); P["tv"].inputs[0].default_value = .22 * t; P["tv"].inputs[1].default_value = -.30 * t; P["tv"].inputs[2].default_value = .25 * t; P["body"].outputs[0].default_value = (*body, 1)
    show(P["wo"], big > 0); show(P["rock"], rock); show(P["sand"], sand); show(P["swim"], swim is not None)
    if swim: P["swim"].location = swim[:3]; P["swim"].rotation_euler = (0, 0, swim[3]); sc.frame_set(1 + int(t * 24 * .8) % 39)
    if big > 0:
        u, s = P["u"], P["s"]; hh = 17 * big * (1 - .30 * (u / 60) ** 2 + .06 * np.sin(u * .13 + t * .3)); q = 1.18 * np.pi * s ** .92; y = by + .62 * hh * (1 - np.sin(q * .5 + .15)) * 1.0 - .55 * hh * np.maximum(0, q - 2.2) ** 1.5 * .9 + .010 * u ** 2; zz = hh * (1 - np.cos(q)) / 2; d = .5 * fbm(u / 2.2 + 9, s * 6 - t * .7, 5, 210); y = y - d * (.3 + s); zz = zz + .35 * d * s - .3
        P["wo"].data.vertices.foreach_set("co", np.stack([u, y, zz], -1).astype(np.float32).ravel()); P["wo"].data.update(); P["tw"].inputs[2].default_value = -.55 * t
# ---- 2. under the water: the surface from below, the light that comes through it, the whale
class Motes:
    def __init__(s, g, n=900, c=(.5, .8, .85), e=.8): r = np.random.default_rng(8); s.P = np.stack([r.uniform(-7, 7, n), r.uniform(-7, 9, n), r.uniform(-7, 7, n)], 1); s.ph = r.uniform(0, 6.3, (n, 3)); s.z = r.uniform(.003, .010, n); m = D.materials.new("mote"); q = N(m); out(q, q("Emission", i={"Color": (*c, 1), "Strength": e})); s.o = put(g, mesh("motes", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), m, False)); s.o.visible_shadow = False
    def set(s, t, drift=.12): c = np.array(B.cam.location); p = s.P + .12 * np.sin(t * .7 + s.ph) + np.array([0, 0, drift * t]); p = (p - c + 7) % 14 - 7 + c; z = s.z * (np.linalg.norm(p - c, axis=1) > 1.2); q = np.array([(-1, 0, 0), (0, 0, -1), (1, 0, 0), (0, 0, 1)]); s.o.data.vertices.foreach_set("co", (p[:, None] + q[None] * z[:, None, None]).astype(np.float32).ravel()); s.o.data.update()
def deep():
    m = D.materials.new("abyss"); n = N(m); d = n("VectorMath", 0, operation="NORMALIZE", i={0: n("VectorMath", operation="SUBTRACT", i={0: n("NewGeometry"), 1: n("CombineXYZ")})}); z = n("SeparateXYZ", 2, i={0: n("VectorMath", operation="SCALE", i={0: n("NewGeometry", 4), "Scale": -1.0})}); lv = n("Value"); rp = n("ValToRGB", i={0: n("MapRange", i={"Value": z, "From Min": -.9, "From Max": .9})}); c = rp.node.color_ramp; c.elements[0].color = (.0006, .003, .006, 1); c.elements[1].color = (.05, .34, .38, 1); e = c.elements.new(.52); e.color = (.004, .035, .050, 1); out(n, n("Emission", i={"Color": rp, "Strength": lv}))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=160, segments=48, ring_count=32); dome = bpy.context.object; dome.data.materials.append(m); dome.data.polygons.foreach_set("use_smooth", np.ones(len(dome.data.polygons), bool)); put("deep", dome); dome.visible_shadow = False
    m = D.materials.new("ceiling"); n = N(m); p = n("NewGeometry"); tv = n("CombineXYZ"); wp = n("VectorMath", operation="ADD", i={0: n("VectorMath", operation="ADD", i={0: p, 1: tv}), 1: n("VectorMath", operation="SCALE", i={0: n("TexNoise", 1, i={"Vector": p, "Scale": .5, "Detail": 3.0}), "Scale": 1.6})}); v = n("TexVoronoi", 0, feature="SMOOTH_F1", i={"Vector": wp, "Scale": .75, "Smoothness": .5}); ca = n("Math", operation="POWER", i={0: v, 1: 2.4}); r = n("VectorMath", 1, operation="LENGTH", i={0: n("VectorMath", operation="SUBTRACT", i={0: p, 1: (0, 6, 0)})}); g = n("MapRange", interpolation_type="SMOOTHERSTEP", i={"Value": r, "From Min": 0.0, "From Max": 26.0, "To Min": 1.0, "To Max": 0.0}); lc = n("Value"); s = n("Math", operation="MULTIPLY", i={0: n("Math", operation="ADD", i={0: n("Math", operation="MULTIPLY", i={0: ca, 1: n("Math", operation="ADD", i={0: g, 1: .10})}), 1: n("Math", operation="POWER", i={0: g, 1: 6.0})}), 1: lc})
    al = n("MapRange", interpolation_type="SMOOTHERSTEP", i={"Value": r, "From Min": 20.0, "From Max": 60.0, "To Min": 1.0, "To Max": 0.0}); out(n, n("MixShader", i={0: al, 1: n("BsdfTransparent"), 2: n("Emission", i={"Color": (.16, .74, .80, 1), "Strength": s})})); x, y = np.meshgrid(np.linspace(-70, 70, 60), np.linspace(-60, 80, 60), indexing="ij"); ce = put("deep", mesh("ceiling", np.stack([x, y, 0 * x], -1).reshape(-1, 3), gridq(60, 60), m)); ce.visible_shadow = False
    m = D.materials.new("shaft"); n = N(m); uv = n("Attribute", 1, attribute_name="uvw"); xyz = n("SeparateXYZ", i={0: uv}).node; fall = n("Math", operation="POWER", i={0: n("Math", operation="SUBTRACT", i={0: 1.0, 1: xyz.outputs[1]}), 1: 1.5}); sd = n("Math", operation="SINE", i={0: n("Math", operation="MULTIPLY", i={0: xyz.outputs[0], 1: np.pi})}); ls = n("Value"); out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (.30, .82, .84, 1), "Strength": n("Math", operation="MULTIPLY", i={0: n("Math", operation="MULTIPLY", i={0: fall, 1: n("Math", operation="POWER", i={0: sd, 1: 2.0})}), 1: ls})})})); SH = []; r = np.random.default_rng(12)
    for i in range(13):
        x0, y0 = r.uniform(-5, 5), 6 + r.uniform(-3, 8); w0, w1, L = r.uniform(.15, .5), r.uniform(1.0, 2.6), r.uniform(12, 26); dx = x0 * r.uniform(.5, 1.0); V = [(x0 - w0, y0, 0), (x0 + w0, y0, 0), (x0 + w1 + dx, y0 + 1, -L), (x0 - w1 + dx, y0 + 1, -L)]; o = put("deep", mesh("shaft", V, [[0, 1, 2, 3]], m)); W.attr(o, "uvw", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], "FLOAT_VECTOR"); o.visible_shadow = False; SH.append((o, r.uniform(0, 6.3)))
    k = put("deep", lamp("over", "AREA", energy=0, size=14, color=(.45, .90, .95))); k.location = (0, 5, -.3); sw = creature("deep", "swimmer.glb", 2.3, (.006, .016, .024), .95); wh = creature("deep", "whale.glb", 17.0)
    return dict(lv=lv, lc=lc, ls=ls, tv=tv.node, k=k, swim=sw, whale=wh, motes=Motes("deep"), SH=SH)
def set_deep(P, t, lv, lc, ls, power, swim=None, whale=None):
    val(P["lv"], lv); val(P["lc"], lc); val(P["ls"], ls); P["k"].data.energy = power; P["tv"].inputs[0].default_value = .35 * t; P["tv"].inputs[2].default_value = .5 * t; show(P["swim"], swim is not None); show(P["whale"], whale is not None)
    for o, ph in P["SH"]: o.location.x = .35 * np.sin(t * .35 + ph)
    if swim: P["swim"].location = swim[:3]; P["swim"].rotation_euler = (0, 0, swim[3]); sc.frame_set(1 + int(t * 24 * .8) % 39)
    if whale: P["whale"].location = whale[:3]; P["whale"].rotation_euler = (0, 0, whale[3]); sc.frame_set(int(t * 24 * .7) % 119)
# ---- 3. the dark: ribs, black water, one small light
def belly():
    fl = D.materials.new("flesh"); n = N(fl); p = n("NewGeometry"); q = n("TexNoise", i={"Vector": p, "Scale": 1.3, "Detail": 8.0}); out(n, n("BsdfPrincipled", i={"Base Color": n("MixRGB", i={"Fac": q, 1: (.020, .012, .014, 1), 2: (.085, .045, .042, 1)}), "Roughness": .34, "Normal": n("Bump", i={"Height": q, "Strength": 1.0, "Distance": .30})})); a, y = np.meshgrid(np.linspace(-.35, np.pi + .35, 160), np.linspace(-9, 34, 330), indexing="ij"); rib = np.maximum(0, np.cos(2 * np.pi * y / 2.3)) ** 5; R = 1 + .10 * fbm(a * 1.6, y / 3, 4, 220) - .085 * rib; nar = 1 - .55 * sm(16, 34, y); put("belly", mesh("inside", np.stack([3.3 * R * np.cos(a) * nar, y, 4.4 * R * np.sin(a) * nar - .1], -1).reshape(-1, 3), gridq(*a.shape), fl))
    m = D.materials.new("black"); n = N(m); tv = n("CombineXYZ"); h = n("TexNoise", i={"Vector": n("VectorMath", operation="ADD", i={0: n("NewGeometry"), 1: tv}), "Scale": 1.7, "Detail": 4.0}); out(n, n("BsdfPrincipled", i={"Base Color": (.002, .004, .006, 1), "Roughness": .05, "Normal": n("Bump", i={"Height": h, "Strength": .5, "Distance": .10})})); x, y = np.meshgrid(np.linspace(-5, 5, 20), np.linspace(-9, 34, 40), indexing="ij"); put("belly", mesh("pool", np.stack([x, y, 0 * x], -1).reshape(-1, 3), gridq(20, 40), m))
    g = D.materials.new("lg"); n = N(g); k = n("Value"); out(n, n("Emission", i={"Color": (1, .70, .32, 1), "Strength": k})); bpy.ops.mesh.primitive_uv_sphere_add(radius=.055); b = bpy.context.object; b.data.materials.append(g); b.visible_shadow = False; put("belly", b); l = put("belly", lamp("one", "POINT", energy=0, color=(1, .62, .28), shadow_soft_size=.10))
    g = D.materials.new("halo"); n = N(g); hk = n("Value"); e = n("MapRange", interpolation_type="SMOOTHERSTEP", i={"Value": n("VectorMath", 1, operation="LENGTH", i={0: n("TexCoord", 3)}), "To Min": 1.0, "To Max": 0.0}); out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (1, .62, .25, 1), "Strength": n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: e, 1: 3.6}), 1: hk})})})); h = put("belly", mesh("halo", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [[0, 1, 2, 3]], g)); h.visible_shadow = False
    return dict(tv=tv.node, k=k, l=l, b=b, h=h, hk=hk, motes=Motes("belly", 260, (1, .7, .4), .35))
def set_belly(P, t, q, z, y=9.0):
    fl = 1 + .05 * np.sin(t * 7.3) + .04 * np.sin(t * 13.1); val(P["k"], 60 * q * fl); val(P["hk"], .24 * q * fl); P["l"].data.energy = 170 * q * fl; P["tv"].inputs[2].default_value = .4 * t; P["tv"].inputs[1].default_value = -.15 * t
    for o in (P["b"], P["l"], P["h"]): o.location = (.05 * np.sin(t * .8), y, z + .05 * np.sin(t * 1.1))
    P["h"].location.y += .1; P["h"].scale = (1.9,) * 3
# ---- 4. the sun and the moon, each floating in its orbit
def space():
    m = D.materials.new("stars"); n = N(m); v = n("TexVoronoi", 0, i={"Vector": n("NewGeometry"), "Scale": .16}); w = n("TexNoise", i={"Vector": n("NewGeometry"), "Scale": .012, "Detail": 6.0}); st = n("MapRange", i={"Value": v, "From Min": .0, "From Max": .055, "To Min": 1.0, "To Max": 0.0}); out(n, n("AddShader", i={0: n("Emission", i={"Color": (.8, .9, 1, 1), "Strength": n("Math", operation="MULTIPLY", i={0: st, 1: 2.2})}), 1: n("Emission", i={"Color": (.012, .040, .060, 1), "Strength": n("MapRange", i={"Value": w, "From Min": .35, "From Max": .75, "To Max": 1.3})})})); bpy.ops.mesh.primitive_uv_sphere_add(radius=400, segments=48, ring_count=24); d = bpy.context.object; d.data.materials.append(m); put("space", d); d.visible_shadow = d.visible_diffuse = False
    m = D.materials.new("sunball"); n = N(m); tc = n("TexCoord", 3); tv = n("CombineXYZ"); q = n("TexNoise", i={"Vector": n("VectorMath", operation="ADD", i={0: tc, 1: tv}), "Scale": 5.0, "Detail": 9.0, "Roughness": .7}); r = n("ValToRGB", i={0: q}); c = r.node.color_ramp; c.elements[0].position, c.elements[1].position = .32, .68; c.elements[0].color = (.85, .16, .01, 1); c.elements[1].color = (1, .72, .22, 1); out(n, n("Emission", i={"Color": r, "Strength": 1.5}))
    def ball(rad, m): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=96, ring_count=64); o = bpy.context.object; o.scale = (rad,) * 3; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool)); return put("space", o)
    sun = ball(.95, m); sun.visible_shadow = False; m = D.materials.new("moonball"); n = N(m); tc = n("TexCoord", 3); a = n("TexNoise", i={"Vector": tc, "Scale": 1.7, "Detail": 7.0}); v = n("TexVoronoi", 0, i={"Vector": tc, "Scale": 6.0}); v2 = n("TexVoronoi", 0, i={"Vector": tc, "Scale": 17.0}); cr = n("Math", operation="ADD", i={0: n("MapRange", interpolation_type="SMOOTHSTEP", i={"Value": v, "From Max": .30}), 1: n("Math", operation="MULTIPLY", i={0: n("MapRange", interpolation_type="SMOOTHSTEP", i={"Value": v2, "From Max": .32}), 1: .4})}); col = n("MapRange", i={"Value": a, "From Min": .38, "From Max": .62, "To Min": .22, "To Max": .62}); out(n, n("BsdfPrincipled", i={"Base Color": n("CombineXYZ", i={0: col, 1: col, 2: col}), "Roughness": .95, "Normal": n("Bump", i={"Height": n("Math", operation="ADD", i={0: cr, 1: a}), "Strength": .9, "Distance": .05}), "Emission Color": (.5, .62, .75, 1), "Emission Strength": .035})); moon = ball(.52, m)
    halo = D.materials.new("corona"); n = N(halo); e = n("MapRange", interpolation_type="SMOOTHERSTEP", i={"Value": n("VectorMath", 1, operation="LENGTH", i={0: n("TexCoord", 3)}), "To Min": 1.0, "To Max": 0.0}); out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (1, .50, .14, 1), "Strength": n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: e, 1: 3.4}), 1: .75})})})); h = put("space", mesh("corona", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [[0, 1, 2, 3]], halo)); h.visible_shadow = False; l = put("space", lamp("sunl", "POINT", energy=5200, color=(1, .80, .55), shadow_soft_size=1.0)); rim = put("space", lamp("rim", "POINT", energy=900, color=(.5, .8, 1), shadow_soft_size=2.0)); rim.location = (-9, 0, 8)
    tr = []                                                                           # each one's path, lit behind it and faint ahead
    for a_, b_, c in ((4.6, 7.0, (1, .60, .16)), (2.5, 3.9, (.60, .85, 1))):
        m = D.materials.new("path"); n = N(m); u = n("Attribute", 2, attribute_name="u"); hd = n("Value"); fr = n("Math", operation="FRACT", i={0: n("Math", operation="SUBTRACT", i={0: hd, 1: u})}); out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (*c, 1), "Strength": n("MapRange", i={"Value": n("Math", operation="POWER", i={0: n("Math", operation="SUBTRACT", i={0: 1.0, 1: fr}), 1: 3.0}), "To Min": .10, "To Max": 2.6})})})); k = np.linspace(0, 2 * np.pi, 241); j = np.linspace(0, 2 * np.pi, 7); K, Jq = np.meshgrid(k, j, indexing="ij"); w = .012; V = np.stack([(a_ + w * np.cos(Jq)) * np.cos(K), (b_ + w * np.cos(Jq)) * np.sin(K), w * np.sin(Jq)], -1); o = put("space", mesh("orbit", V.reshape(-1, 3), gridq(241, 7), m)); W.attr(o, "u", K / (2 * np.pi)); o.visible_shadow = False; tr.append((o, hd, a_, b_))
    return dict(sun=sun, moon=moon, h=h, l=l, tr=tr, tv=tv.node)
TILT = (Matrix.Rotation(-.42, 3, "X") @ Matrix.Rotation(.30, 3, "Y"), Matrix.Rotation(-.30, 3, "X") @ Matrix.Rotation(-.38, 3, "Y")); MID = Vector((0, 14, -3.2))
def set_space(P, t):
    for (o, hd, a, b), M, x, th in zip(P["tr"], TILT, (P["sun"], P["moon"]), (3.5 + .16 * t, 4.7 + .26 * t)): p = M @ Vector((a * np.cos(th), b * np.sin(th), 0)) + MID; x.location = p; val(hd, th / (2 * np.pi)); o.location = MID; o.rotation_euler = M.to_euler()
    P["h"].location = P["l"].location = P["sun"].location; P["h"].scale = (3.6,) * 3; P["tv"].inputs[2].default_value = .10 * t; P["moon"].rotation_euler = (.2, .1, .12 * t)
W.MAKE.update(sea=sea, deep=deep, belly=belly, space=space)
WHERE = dict(hook="sea", glory="sea", swim="sea", orbit="space", swimmer="deep", above="deep", whale="deep", dark="belly", lift="belly", dawn="sea", beauty="sea", drown="sea", end="sea")
def scene(shot, t, T, at):
    """at(name): seconds from the start of this shot to a named moment of times.json."""
    show(B.manO, False); B.fill.energy = 0; g = WHERE[shot]; P = W.place(g); k = io(t, T); e = lambda name, d, k0=0: float(eo(t - at(name) + k0, d)) if t > at(name) - k0 else 0.0; foc = None; f = 5; sh = .008
    night = lambda p=1.0, h=1.0: light("night", 82, 26, 2.0 * p, .115 * h, (.010, .020, .034), (.55, .72, 1), 1.0, (.42, .70, 1.15), 1.05)
    if g == "sea":
        if shot == "hook": night(); set_sea(P, t, .10); man(.0, .55, z=float(shore(np.array(0.), np.array(.55)))); cam = ((mix(.25, .05, k), mix(-5.2, -4.1, k), 1.30), (0, 14, mix(6.7, 6.4, k)), 25)
        elif shot == "glory": night(1.1, 1.1); set_sea(P, t + 5, .10); man(.45, .55, z=float(shore(np.array(0.), np.array(.55)))); cam = ((mix(-.5, -.2, k), mix(-2.9, -2.5, k), 1.45), (.3, 14, mix(5.0, 4.8, k)), 28)
        elif shot == "swim": light("rise", 60, 42, 5.0, .95, (.30, .42, .44), (1, .86, .68), 1.0, (.95, 1, 1.02), 1.0); y = 13 + .62 * t; set_sea(P, t, .05, (.010, .105, .115), wake=(0, y - .9), swim=(0, y, -.03, SW), sand=False); cam = ((0, y - .8 + .2 * k, mix(14.5, 13.2, k)), (0, y + 1.9, 0), 27); f = 11
        elif shot == "dawn": a = float(eo(t, 1.2)); light("rise", 90, 7, mix(1.6, 5.5, a), mix(.35, 1.05, a), (.42, .30, .22), (1, .70, .42), 1.12, (1.22, .92, .66), 1.15); set_sea(P, t, .10, (.008, .040, .046), sand=False); cam = ((0, 6 + .6 * k, mix(.35, 1.5, a)), (0, 30, mix(8.6, 9.6, k)), 25); f = 8
        elif shot == "beauty": light("rise", 88, 9, 5.0, 1.0, (.46, .30, .20), (1, .66, .36), 1.2, (1.32, .84, .52), 1.2); set_sea(P, t, .08, (.010, .040, .044)); man(.0, .4, z=float(shore(np.array(0.), np.array(.4)))); cam = ((mix(.5, .3, k), mix(-4.6, -5.0, k), 1.3), (0, 14, 6.6), 25)
        elif shot == "drown": a = float(sm(0, 1, t / T)); light("night", -62, 38, 6.5 - 3.6 * a, .15 - .06 * a, (.010, .020, .034), (.62, .80, 1), 1.0, (.42, .70, 1.15), 1.05); set_sea(P, t, .55, (.003, .018, .024), big=.45 + .62 * a, by=mix(24, 12.5, a), rock=True, sand=False); man(0, 1.2, z=.62); cam = ((mix(.5, .2, k), mix(-5.6, -6.4, k), 1.5), (0, 14, mix(6.6, 8.2, k)), 24); sh = .02
        else: light("rise", 90, 6, 4.6, 1.0, (.42, .32, .26), (1, .72, .46), 1.08, (1.16, .92, .74), 1.15); set_sea(P, t, .06, (.008, .036, .042)); man(0, .5, z=float(shore(np.array(0.), np.array(.5)))); cam = ((mix(.2, 0, k), mix(-4.0, -5.4, k), 1.35), (0, 14, mix(6.6, 7.0, k)), 25)
    elif g == "deep":
        light("night", 90, 80, 0, 0, (.002, .020, .030))
        if shot == "swimmer": y = 4.6 + .50 * t; set_deep(P, t, .50, .36, .10, 300, swim=(0, y, -1.15, SW)); cam = ((.5, mix(2.6, 3.4, k), mix(-9.6, -10.4, k)), (.1, y + 1.7, mix(1.5, 1.2, k)), 27); f = 11
        elif shot == "above": a = float(io(t, T)); set_deep(P, t + 6, mix(.14, .75, a), mix(.42, .62, a), mix(.05, .16, a), 300); z = mix(-26, -3.2, a); cam = ((0, 1, z), (0, 7.2, z + 11), 25); f = 11
        else: a = t / T; set_deep(P, t, mix(.34, .10, a), .25, .03, 9000, whale=(mix(-5, 4.0, a), 21, mix(-26.5, -27.5, a), WH)); P["k"].location = (0, 16, -12); cam = ((0, 0, -29.6), (0, 21, mix(-22.8, -22.2, k)), 26); f = 11
        if shot != "whale": P["k"].location = (0, 5, -.3)
    elif g == "belly":
        light("night", 90, 80, 0, 0, (0, 0, 0))
        if shot == "dark": set_belly(P, t, mix(.0, 1.0, float(eo(t - .25, 2.5)) if t > .25 else 0) * (1 + .25 * k), .85); cam = ((0, mix(-1.6, 1.8, k), 1.15), (0, 9, mix(4.0, 3.7, k)), 25)
        else: a = float(io(t, T)); set_belly(P, t + 20, mix(1.25, 2.6, a), mix(.85, 3.0, a ** 1.3)); cam = ((0, 1.8, 1.15), (0, 9, mix(3.7, 4.0, a)), 25)
        f = 4
    else: light("night", 90, 80, 0, 0, (0, 0, 0)); set_space(P, t); cam = ((mix(-.7, .7, k), -4.5, mix(1.2, 1.7, k)), (0, 12, mix(1.7, 1.5, k)), 24); f = 11
    p, a, mm = cam; look(p, a, mm, (0, 6, 1.2), f, t, sh); [P[q].set(t) for q in ("motes",) if q in P]
SW, WH = np.pi, np.pi / 2
if __name__ == "__main__":
    J = json.load(open(os.path.join(OUT, "times.json"))); S_ = J["shots"]; SH = {n_: (s0, round((e0 - s0) * 24)) for (n_, s0), e0 in zip(S_, [s[1] for s in S_[1:]] + [J["end"]])}
    def run(n_, t): scene(n_, t, SH[n_][1] / 24, lambda k: J["at"][k] - SH[n_][0])
    def render(p): t0 = time.time(); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("F", os.path.basename(p), round(time.time() - t0, 1), flush=True)
    if sys.argv[1] == "--stills":
        for a in sys.argv[2:]: n_, t_ = a.split(":"); run(n_, float(t_)); render(os.path.join(OUT, f"still-{n_}-{t_}.png"))
    else:
        i, k = map(int, sys.argv[2].split("/")); only = sys.argv[3:]; d = os.path.join(OUT, "draft" if B.DRAFT else "full"); os.makedirs(d, exist_ok=True)
        for n_, f in [(n_, f) for n_ in SH if not only or WHERE[n_] in only for f in range(0, SH[n_][1], 2 if B.DRAFT else 1)][i::k]:
            p = os.path.join(d, f"{n_}-{f:04d}.png")
            if not os.path.exists(p): run(n_, f / 24); cy.seed = f; render(p)
