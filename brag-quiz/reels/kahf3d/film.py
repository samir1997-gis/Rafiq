#!/usr/bin/env python3
"""h15-kahf (#408): the ten ayat and the Dajjal, as a story: ten lanterns before a cave, a dry valley that turns green when he tells the sky to rain and then
to dust (18:7-8), and the young men who go into the cave (18:10). Built on ../walad/film.py (its valley, rock, man and helpers). The Dajjal is never shown.
  python film.py --stills hook:.5 green:1 …     python film.py --part 0/1 [valley|cave]     frames → out/full/hook-0000.png, finished ones are skipped. DRAFT=1: small, every 2nd frame, out/draft
Two versions, a and b, differ only in the hook. Times come from out/times-a.json and times-b.json (film_text.py). Assets: ../tawakkul, ../walad and fetch_assets.py here; ASSETS=folder."""
import importlib.util, json, os, sys, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
sp = importlib.util.spec_from_file_location("walad", os.path.join(HERE, "..", "walad", "film.py")); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
import bpy, bmesh
from mathutils import Matrix, Vector
B, D, N, sm, mix, eo, io, link, look, sc, cy = W.B, W.D, W.N, W.sm, W.mix, W.eo, W.io, W.link, W.look, W.sc, W.cy
put, mesh, fbm, gridq, pbr, flat, lamp, model, inst, show, light, man = W.put, W.mesh, W.fbm, W.gridq, W.pbr, W.flat, W.lamp, W.model, W.inst, W.show, W.light, W.man
# ---- 1. the valley, made to grow and to die: `grow` and `die` are how far (m) each has spread from the stream
C0 = np.array([.2, 6.0])
def coin():
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=.085, depth=.014); o = bpy.context.object; me = o.data; D.objects.remove(o); b = bmesh.new(); b.from_mesh(me); bmesh.ops.bevel(b, geom=[e for e in b.edges if e.calc_face_angle(0) > 1], offset=.004, segments=2); b.to_mesh(me); b.free(); me.materials.append(flat("gold", (1.0, .60, .13), .24, 1.0)); return me
class Rain:
    def __init__(s, g, n=2600):
        r = np.random.default_rng(3); s.P = np.stack([r.uniform(-6, 6, n), r.uniform(1.8, 17, n), r.uniform(0, 9, n)], 1); s.v = r.uniform(11, 14, n); s.w = r.uniform(.0025, .0050, n) * (.6 + s.P[:, 1] * .16); s.n = n
        m = D.materials.new("rain"); q = N(m); W.out(q, q("MixShader", i={0: .42, 1: q("BsdfTransparent"), 2: q("Emission", i={"Color": (.72, .84, 1, 1), "Strength": .75})})); s.o = put(g, mesh("rain", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), m, False)); s.o.visible_shadow = False
    def set(s, t, k):                                                                 # k: 0 none, 1 pouring
        show(s.o, k > 0); p = s.P.copy(); p[:, 2] = (p[:, 2] - s.v * t) % 9; p += np.array([B.cam.location.x, B.cam.location.y, 0]); on = np.arange(s.n) < k * s.n; w = s.w * on; L = .46 * on; a = np.stack([p + np.stack([sx * w, 0 * w, 0 * w], 1) + np.stack([-.05 * u, 0 * u, u], 1) for sx, u in ((-1, 0 * L), (1, 0 * L), (1, L), (-1, L))], 1); s.o.data.vertices.foreach_set("co", a.astype(np.float32).ravel()); s.o.data.update()
def valley():
    P = W.valley(); L = W.G["valley"]; bpy.context.view_layer.update(); r = np.random.default_rng(7)
    m = D.materials["meadow"]; n = N.__new__(N); n.t = m.node_tree; o = [x for x in n.t.nodes if x.type == "OUTPUT_MATERIAL"][0]; green = o.inputs[0].links[0].from_socket; pos = n("NewGeometry"); g_, d_ = n("Value"), n("Value")
    tx = lambda k, data=False: B.tex(n, f"mud_cracked_dry_03_{k}.jpg", (1 / 2.6,) * 3, data, pos); h = tx("Displacement", True); c = n("MixRGB", blend_type="MULTIPLY", i={"Fac": 1.0, 1: tx("Diffuse"), 2: (1.0, .86, .70, 1)}); dry = B.haze(n, n("BsdfPrincipled", i={"Base Color": c, "Roughness": .95, "Normal": n("Bump", i={"Height": h, "Strength": 1.0, "Distance": .09})}), 90, 900)
    dist = n("VectorMath", 1, operation="LENGTH", i={0: n("VectorMath", operation="SUBTRACT", i={0: n("VectorMath", operation="MULTIPLY", i={0: pos, 1: (1, 1, 0)}), 1: (*C0, 0)})}); dist = n("Math", operation="ADD", i={0: dist, 1: n("Math", operation="MULTIPLY", i={0: n("Math", operation="SUBTRACT", i={0: n("TexNoise", i={"Vector": pos, "Scale": .9, "Detail": 6.0}), 1: .5}), 1: 7.0})})
    wave = lambda v: n("MapRange", interpolation_type="SMOOTHSTEP", i={"Value": n("Math", operation="SUBTRACT", i={0: v, 1: dist}), "From Min": 0.0, "From Max": 2.2}); f = n("Math", operation="MULTIPLY", i={0: wave(g_), 1: n("Math", operation="SUBTRACT", i={0: 1.0, 1: wave(d_)})}); n.t.links.new(n("MixShader", i={0: f, 1: dry, 2: green}), o.inputs[0])
    plants, stream, palm = [], None, []
    dates = {me.name for me in D.meshes if me.materials and me.materials[0] and me.materials[0].name.startswith("date")}
    for o in L:
        if o.name.startswith("stream"): stream = o
        elif o.name.split(".")[0] in ("trunk", "fronds", "rachis", "stalks") or o.data.name in dates: palm.append(o)
        elif o.name.split(".")[0] == "i": plants.append((o, o.scale.x, float(np.hypot(o.location.x - C0[0], o.location.y - C0[1])) + r.uniform(-1.2, 1.2)))
    # the palm: one thing that can rise and be blown away as sand
    base = Vector((-.95, 5.2, float(P["hz"](np.array(-.95), np.array(5.2))) - .1)); e = put("valley", link(D.objects.new("palm", None))); e.location = base; bpy.context.view_layer.update()
    for o in palm: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    ks = []
    for m in {o.data.materials[0] for o in palm}:
        n = N.__new__(N); n.t = m.node_tree; o = [x for x in n.t.nodes if x.type == "OUTPUT_MATERIAL"][0]; s_ = o.inputs[0].links[0].from_socket; k = n("Value"); k.default_value = 0; ks.append(k.node); q = n("TexNoise", i={"Vector": n("NewGeometry"), "Scale": 7.0, "Detail": 5.0}); z = n("SeparateXYZ", 2, i={0: n("NewGeometry")})
        v = n("Math", operation="SUBTRACT", i={0: n("Math", operation="MULTIPLY", i={0: k, 1: 2.0}), 1: n("Math", operation="ADD", i={0: n("Math", operation="SUBTRACT", i={0: 1.0, 1: n("Math", operation="DIVIDE", i={0: z, 1: 6.0})}), 1: q})}); br = n("MixShader", i={0: n("MapRange", i={"Value": k, "From Max": .30}), 1: s_, 2: n("BsdfDiffuse", i={"Color": (.40, .28, .17, 1)})}); n.t.links.new(n("MixShader", i={0: n("MapRange", i={"Value": v, "From Min": -.02, "From Max": .02}), 1: br, 2: n("BsdfTransparent")}), o.inputs[0])
    me = coin(); coins = [(put("valley", link(D.objects.new("coin", me))), r.uniform(0, 1), r.normal(0, 1, 3), r.uniform(-6, 6, 3), r.uniform(.8, 1.5)) for _ in range(230)]
    # the sand it all becomes
    k = 5200; gr = dict(p=np.stack([-.95 + r.normal(0, .75, k), 5.2 + r.normal(0, .75, k), r.uniform(.3, 5.6, k)], 1), t=r.uniform(0, .35, k), v=np.stack([r.uniform(1.2, 3.4, k), r.normal(0, .5, k), r.uniform(-.5, 1.1, k)], 1), s=r.uniform(.008, .026, k)); gr["o"] = put("valley", mesh("grains", np.zeros((k * 4, 3)), np.arange(k * 4).reshape(-1, 4), flat("grain", (.52, .36, .21), .9), False))
    return dict(P, gv=g_.node, dv=d_.node, plants=plants, stream=stream, palm=e, ks=ks, coins=coins, gr=gr, rain=Rain("valley"), palmo=palm)
def set_valley(P, t, grow, die, palm, gone, rain, coins, flow, tc):
    P["gv"].outputs[0].default_value, P["dv"].outputs[0].default_value = grow, die; P["flow"].inputs["Location"].default_value = (0, -.45 * (t + 7), .15 * t); P["stream"].location.z = mix(-.9, 0, float(eo(max(0, grow - 1), 9))) - .9 * float(sm(2, 16, die))
    for o, s, d in P["plants"]: k = float(sm(0, 3.2, grow - d)) * (1 - float(sm(0, 2.6, die - d))); o.scale = (s * k,) * 3; o.hide_render = k < .02
    w = .82 * (.35 + .65 * palm) * min(1, palm * 4 + .01); P["palm"].scale = (w, w, max(.01, .80 * palm))
    for o in P["palmo"]: o.hide_render = palm < .02 or gone > .98
    for k in P["ks"]: k.outputs[0].default_value = gone
    P["rain"].set(t, rain); g = P["gr"]; show(g["o"], 0 < gone)
    if gone > 0:
        u = np.clip(tc - g["t"] - (5.6 - g["p"][:, 2]) * .10, 0, None)[:, None]; p = g["p"] + g["v"] * u * (.5 + u) + np.array([0, 0, -1.3]) * u * u; p[:, 2] = np.maximum(p[:, 2], .02); s = (g["s"] * (u[:, 0] > 0) * np.clip(2.6 - u[:, 0], 0, 1))[:, None, None]; g["o"].data.vertices.foreach_set("co", (p[:, None] + np.array([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)])[None] * s).astype(np.float32).ravel()); g["o"].data.update()
    for i, (o, u0, q, w, s) in enumerate(P["coins"]):                                 # out of the ruins far off, streaming by the camera like a swarm; later they lie in the grass and go
        if coins == 0: o.hide_render = True; continue
        if coins < 2:
            u = (coins - 1) * 1.7 - u0 * .75
            if not 0 < u < 1: o.hide_render = True; continue
            x, y, z = mix(-7.5, 3.4, u ** .8) + .55 * q[0] * (1 - .3 * u), mix(24, -1.5, u) + .8 * q[1], .55 + 1.15 * np.sin(np.pi * min(1, u * 1.05)) + .32 * q[2] + .12 * np.sin(9 * u + i); z = max(z, .15); o.rotation_euler = tuple(w * u * 2 + q)
        else: x, y = -.35 + .95 * q[0], 1.0 + .8 * q[1]; z = float(P["hz"](np.array(x), np.array(y))) + .03 + .16 * max(0, 1 - np.hypot(q[0], q[1])) * u0; o.rotation_euler = (.5 * q[2], .5 * w[1] / 6, w[2])
        k = 1 if coins < 2 else 1 - float(sm(0, 1, (die - 1 - 2.2 * u0) / 2)); o.hide_render = k < .02; o.location = (x, y, z); o.scale = (s * k,) * 3
# ---- 2. the cave and its ten lanterns
MOUTH = 15.2
def cave():
    r = np.random.default_rng(61); x, z = np.meshgrid(np.linspace(-26, 26, 560), np.concatenate([np.linspace(-.6, 7, 150), np.linspace(7, 17, 90)[1:]]), indexing="ij"); f = (np.abs(x + .25 * np.sin(z * 1.3)) / 2.5) ** 2.3 + (np.maximum(z, 0) / 4.4) ** 2.3 + .55 * fbm(x / 1.6, z / 1.6, 4, 140) * sm(.3, 1.2, np.abs(x) + z)
    y = MOUTH + 1.9 * fbm(x / 6, z / 6, 5, 141) - .9 * W.ridged(x / 5, z / 7, 6, 142) + .16 * np.maximum(z, 0) + 1.5 * np.maximum(0, z - 9 - 2.2 * fbm(x / 5, x * 0, 3, 143)) - .010 * x ** 2 * (np.abs(x) > 5) + 13 * (1 - sm(.25, 1.02, f)) ** .8; rk = pbr("cliff", "rock_face_03", 1 / 5.5, bump=2.4, tint=(.95, .80, .66)); put("cave", mesh("cliff", np.stack([x, y, z], -1).reshape(-1, 3), gridq(*x.shape)[:, ::-1], rk))
    gx, gy = np.meshgrid(np.linspace(-26, 26, 420), np.linspace(-9, 30, 420), indexing="ij"); hz = lambda x, y: .30 * fbm(x / 5, y / 5, 4, 150) * sm(1.2, 4, np.abs(x)) + .05 * fbm(x / .9, y / .9, 4, 151) + .05 * np.maximum(0, np.abs(x) - 2.4); put("cave", mesh("cground", np.stack([gx, gy, hz(gx, gy)], -1).reshape(-1, 3), gridq(420, 420), pbr("cdirt", "mud_cracked_dry_03", 1 / 3.2, bump=1.0, tint=(.80, .64, .48))))
    st = model("namaqualand_boulder_03")[0]; G1 = model("grass_medium_02"); S1 = model("shrub_01")
    for _ in range(46):
        x_, y_ = r.choice([-1, 1]) * r.uniform(2.9, 11), r.uniform(1, 15); s = r.uniform(.12, .9) * (1 if y_ < 10 else 1.8); inst("cave", st[0], x_, y_, float(hz(np.array(x_), np.array(y_))) - .2 * s, s / st[1], r.uniform(0, 6))
    for _ in range(420):
        x_, y_ = r.choice([-1, 1]) * (1.75 + 6 * r.random() ** 1.4), r.uniform(-1, 15); me, h = (G1 + S1)[r.integers(len(G1 + S1))]; inst("cave", me, x_, y_, float(hz(np.array(x_), np.array(y_))) - .03, r.uniform(.18, .42) / max(h, .1), r.uniform(0, 6))
    lan = []; ms = [o for o in B.gltf("wooden_lantern_01/wooden_lantern_01.gltf")]; me = [o for o in ms if o.type == "MESH"]; T = [(o.data, o.matrix_world.copy()) for o in me]; [q.transform(M) for q, M in T]; [D.objects.remove(o) for o in ms]; zz = [v.co.z for q, _ in T for v in q.vertices]; z0, h0 = min(zz), max(zz) - min(zz); S = .62; gm = [m for q, _ in T for m in q.materials if m.name.startswith("wooden_lantern_01_glass")]
    for m in set(gm): n = N(m); W.out(n, n("MixShader", i={0: .06, 1: n("BsdfTransparent"), 2: n("BsdfGlossy", i={"Roughness": .15})}))      # clear glass, so the flame shows
    for i in range(10):                                                               # five each side, the first ones nearest
        sd = -1 if i % 2 == 0 else 1; y_ = 3.3 + (i // 2) * 2.25; x_ = sd * (1.38 + .05 * (i // 2)); gz = float(hz(np.array(x_), np.array(y_))); [inst("cave", q, x_, y_, gz - z0 * S / h0, S / h0, sd * .4 + r.uniform(-.2, .2)) for q, _ in T]
        fm = D.materials.new("flame"); n = N(fm); k = n("Value"); W.out(n, n("Emission", i={"Color": (1, .50, .15, 1), "Strength": k})); bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(x_, y_, gz + S * .42)); b = bpy.context.object; b.scale = (1, 1, 1.8); b.data.materials.append(fm); b.visible_shadow = False; put("cave", b); l = put("cave", lamp("ll", "POINT", energy=0, color=(1, .55, .22), shadow_soft_size=.07)); l.location = (x_, y_, gz + S * .42); lan.append((k.node, l, r.uniform(0, 6)))
    IN = []
    for y_, z_, e in ((MOUTH + 2.2, 2.6, .75), (MOUTH + 5.0, 1.6, .9), (MOUTH + 8.5, 1.2, .8), (MOUTH + 11.0, 1.0, .5)): l = put("cave", lamp("deep", "POINT", energy=0, color=(1, .62, .28), shadow_soft_size=.5)); l.location = (0, y_, z_); IN.append((l, e))
    g = D.materials.new("cglow"); n = N(g); tc = n("TexCoord", 3); k = n("Value"); e = n("MapRange", interpolation_type="SMOOTHERSTEP", i={"Value": n("VectorMath", 1, operation="LENGTH", i={0: tc}), "From Max": 1.0, "To Min": 1.0, "To Max": 0.0}); W.out(n, n("AddShader", i={0: n("BsdfTransparent"), 1: n("Emission", i={"Color": (1, .62, .25, 1), "Strength": n("Math", operation="MULTIPLY", i={0: n("Math", operation="POWER", i={0: e, 1: 1.7}), 1: k})})})); h = put("cave", mesh("chalo", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [[0, 1, 2, 3]], g)); h.location = (0, MOUTH + 4.4, 1.9); h.scale = (3.4, 1, 3.6); h.visible_shadow = False
    men = []                                                                          # the young men, only ever from behind
    for i, (x_, y0, s_) in enumerate(((-.95, 1.9, 1.0), (.90, .9, .97), (-.10, 3.6, 1.02), (.05, -.7, .99))):
        e = put("cave", link(D.objects.new("youth", None))); e.scale = (s_,) * 3
        for o in [o for o in W.MAN[1:] if o.name not in ("defaultMaterial", "defaultMaterial.001")]: c = link(D.objects.new("c", o.data)); c.matrix_local = o.matrix_local; c.parent = e
        men.append((e, x_, y0, 1.7 * i))
    ours = {q for L in W.G.values() for o in L for q in (o, *o.children_recursive)} | W.KEEP
    for o in [o for o in sc.objects if o not in ours and o.type in ("MESH", "EMPTY")]: print("stray", o.name); D.objects.remove(o)   # a model's own object, left where it was loaded
    return dict(lan=lan, IN=IN, glow=k.node, men=men, hz=hz)
def set_cave(P, t, lit, inside, walk=None):
    """lit: ten numbers 0-1; inside: the light in the cave; walk: metres the young men have gone, None = not there."""
    for (k, l, ph), q in zip(P["lan"], lit): fl = 1 + .10 * np.sin(t * 11 + ph) + .06 * np.sin(t * 23 + 2 * ph); k.outputs[0].default_value = 46 * q * fl; l.data.energy = 42 * q * fl
    for l, e in P["IN"]: l.data.energy = 620 * e * inside
    P["glow"].outputs[0].default_value = .05 * inside
    for e, x, y0, ph in P["men"]:
        show(e, walk is not None)
        if walk is not None: y = y0 + walk; e.location = (x * (1 - .15 * sm(8, 15, y)), y, .02 + .022 * abs(np.sin(2.9 * walk + ph))); e.rotation_euler = (-.03, .022 * np.sin(2.9 * walk + ph), np.pi + .05 * np.sin(1.4 * walk + ph))
W.MAKE.update(valley=valley, cave=cave); WHERE = dict(fight="valley", left="cave", hook="cave", rain="valley", green="valley", gold="valley", lord="valley", ask="cave", mind="cave", deco="valley", dust="valley", young="cave", dua="cave", kahf="cave", ten="cave", end="cave")
def scene(shot, t, T, at):
    """at(name): seconds from the start of this shot to a named moment of times.json."""
    show(B.manO, False); B.fill.energy = 0; g = WHERE[shot]; P = W.place(g); k = io(t, T); e = lambda name, d, k0=0: float(eo(t - at(name) + k0, d)) if t > at(name) - k0 else 0.0
    if g == "valley":
        q = dict(grow=0, die=0, palm=0, gone=0, rain=0, coins=0, tc=0); dry = dict(tint=(1, .72, .48), sat=.85)
        if shot == "rain": q.update(rain=e("rain", .5), grow=0); light("storm", 128, 14, mix(4.2, 1.5, e("rain", .8)), .40, (.20, .20, .24), (1, .74, .52), .8, (.72, .80, 1.0), 1.35); cam = ((mix(.9, .7, k), mix(-3.4, -2.7, k), 1.35), (-.1, 8, mix(5.6, 5.4, k)), 25)
        elif shot == "fight":                                                          # version b: alone on the plain under a red sky; then away from it
            a = e("away", .9); fl = .42 * max(np.exp(-9 * max(0, t - x)) * (t >= x) for x in (at("fight"), at("fight") + .13)); light("storm", 128, 11, 3.0 + 9 * fl, .34 + .9 * fl, (.14, .10, .12), (1, .52, .34), 1.0, tuple(mix(np.array((1.25, .66, .60)), np.array((1.2, 1.1, 1.2)), min(1, fl))), 1.4); man(.1, 1.0 - 1.3 * a); cam = ((mix(.35, .1, k), mix(-3.9, -3.3, k) - 3.0 * a, 1.35 + .3 * a), (0, 8, mix(5.3, 5.1, k) + .5 * a), 25)
        elif shot == "green": a = e("grow", 1.9); q.update(rain=mix(.8, .0, a), grow=mix(0, 60, a ** 2.2) + 7 * a, palm=e("palm", 1.5)); light("rise", 140, 13, mix(2.6, 7.0, a), mix(.42, .92, a), (.30, .32, .34), (1, .76, .50), 1.1, tuple(mix(np.array((.70, .82, 1.1)), np.array((1, 1, 1)), a)), 1.1); cam = ((mix(.7, .4, k), mix(-5.4, -6.6, k), mix(1.3, 1.6, k)), (-.3, 8, mix(6.1, 6.6, k)), 25)
        elif shot == "gold": q.update(grow=80, palm=1, coins=1 + min(.999, t / T)); light("rise", 140, 14, 7.4, .92, (.32, .32, .34), (1, .76, .50), 1.1, (1, 1, 1), 1.1); cam = ((mix(.6, .3, k), mix(-6.4, -5.9, k), 1.45), (-.4, 8, 6.4), 26)
        elif shot == "lord": q.update(grow=80, palm=1, coins=2); a = e("lord", .7); light("storm", 128, 11, mix(6.0, 1.9, a), mix(.80, .24, a), (.16, .12, .13), (1, .56, .34), 1.0, tuple(mix(np.array((1.0, .92, .95)), np.array((1.25, .62, .58)), a)), 1.35); cam = ((mix(.4, .2, k), mix(-5.6, -6.4, k), 1.3), (-.2, 8, mix(6.4, 7.2, k)), 25)
        elif shot == "deco": q.update(grow=80, palm=1, coins=2); light("rise", 140, 15, 7.6, .95, (.34, .33, .33), (1, .78, .54), 1.1, (1.04, 1, .96), 1.1); cam = ((mix(.3, .0, k), mix(-6.0, -5.2, k), mix(1.5, 1.35, k)), (-.3, 8, mix(6.5, 6.2, k)), 25)
        else: u = max(0, t - at("dust") + .15); a = e("dust", 1.6, .15); q.update(grow=80, palm=1, coins=2, die=0 if u == 0 else 1.5 + 16 * u ** 1.5, gone=min(1, u / 1.35), tc=u); light("rise", 140, 14, mix(7.4, 3.4, a), mix(.92, .60, a), (.38, .30, .22), (1, .70, .42), 1.0, tuple(mix(np.array((1.0, .98, .95)), np.array((.92, .70, .50)), a)), 1.15); cam = ((mix(.1, .3, k), mix(-5.2, -6.2, k), mix(1.35, 1.6, k)), (-.3, 8, mix(6.2, 6.5, k)), 25)
        p, a, mm = cam; set_valley(P, t + dict(fight=-20, rain=0, green=3, gold=6, lord=9, deco=12, dust=15)[shot], q["grow"], q["die"], q["palm"], q["gone"], q["rain"], q["coins"], 0, q["tc"]); look(p, a, mm, (0, 5, 2), 5, t, .010)
    else:
        lit, ins, walk = [0] * 10, 0, None; night = lambda p=1.0, h=1.0: light("night", 215, 38, 2.1 * p, .30 * h, (.03, .035, .05), (.5, .66, 1), 1.0, (.4, .66, 1.2), 1.1)
        if shot == "hook": s0 = at("ten"); lit = [1.0 if t < .02 else float(np.clip(1.15 - .30 * e("which", .25, .02) * (1 + .0 * i) - 3 * max(0, t - at("which") - .10 - .045 * (9 - i)), 0, 1)) for i in range(10)]; night(); man(0, .9 + .10 * k); cam = ((mix(.25, .10, k), mix(-5.4, -4.2, k), 1.35), (0, 14, mix(7.6, 7.2, k)), 25)
        elif shot == "left": lit = [float(eo(t - at("tenb") - .07 * i, .20)) if t > at("tenb") + .07 * i else 0 for i in range(10)]; night(); man(0, 1.0); cam = ((mix(.25, .10, k), mix(-5.2, -4.4, k), 1.35), (0, 14, mix(7.6, 7.3, k)), 25)
        elif shot == "ask": lit = [e("first", .35) if i < 2 else 0 for i in range(10)]; night(.8, .9); cam = ((mix(-.5, -.2, k), mix(-1.9, -.9, k), .95), (0, 14, mix(6.8, 6.4, k)), 25)
        elif shot == "mind": lit = [1.0] * 10; ins = .5; night(); man(-.50, 1.0); cam = ((mix(.30, .10, k), mix(-4.6, -5.0, k), 1.38), (0, 14, mix(7.4, 7.6, k)), 25)    # he stands there, and the one who came to mind walks up beside him
        elif shot == "young": lit = [.8] * 10; ins = .20; night(.9); walk = 1.75 * t - 1.2; cam = ((mix(.9, .6, k), mix(-5.6, -4.6, k), 1.5), (0, 14, mix(7.4, 7.1, k)), 25)
        elif shot == "dua": lit = [.8] * 10; ins = mix(.20, 1.0, k); night(.9); T0 = at("youngT"); walk = 1.75 * T0 - 1.2 + .42 * t + 1.33 * (1 - np.exp(-t)); cam = ((mix(.5, 0, k), mix(-2.6, 3.0, k), mix(1.5, 1.45, k)), (0, 16, mix(7.0, 6.4, k)), mix(25, 24, k))
        elif shot == "kahf": ins = mix(.35, 1.5, e("cave", .45, .05)); lit = [.35] * 10; night(.6, .8); cam = ((0, mix(5.2, 6.6, k), 1.4), (0, 16, mix(6.3, 6.1, k)), 23)
        elif shot == "ten": lit = [float(eo(t - at("count") - .16 * i, .22)) if t > at("count") + .16 * i else 0 for i in range(10)]; ins = .9; night(); cam = ((mix(0, .15, k), mix(-2.4, -3.6, k), mix(1.5, 1.9, k)), (0, 14, mix(6.9, 7.4, k)), 25)
        else: lit = [1] * 10; ins = .9; night(); man(0, .9); cam = ((mix(.15, 0, k), mix(-4.0, -5.4, k), mix(1.5, 1.35, k)), (0, 14, mix(7.2, 7.6, k)), 25)
        set_cave(P, t, lit, ins, walk); p, a, mm = cam
        if shot == "mind": a_ = float(eo(t - at("mind") + .25, 1.5)) if t > at("mind") - .25 else 0; o = P["men"][1][0]; show(o, a_ > 0); w_ = 3.6 * a_; o.location = (.52 + .5 * (1 - a_), -2.6 + w_, .02 + .022 * abs(np.sin(2.9 * w_))); o.rotation_euler = (-.03, .022 * np.sin(2.9 * w_), np.pi + .10 * (1 - a_))
        look(p, a, mm, (0, 14, 2) if shot == "kahf" else (0, 6, 1.5), 4, t, .010)
if __name__ == "__main__":
    SH = {}                                                                            # shot → its length and its moments; what both versions share is rendered once
    for v in "ab":
        J = json.load(open(os.path.join(OUT, f"times-{v}.json"))); S_ = J["shots"]
        for (n_, s0), e0 in zip(S_, [s[1] for s in S_[1:]] + [J["end"]]):
            q = (round((e0 - s0) * 24), {k: round(x - s0, 3) for k, x in J["at"].items()}); own = {k: x for k, x in q[1].items() if 0 <= x <= q[0] / 24}
            if n_ in SH: assert SH[n_][0] == q[0] and all(abs(SH[n_][1][k] - x) < .02 for k, x in own.items()), (n_, SH[n_], q)
            else: SH[n_] = q
    def run(n_, t): scene(n_, t, SH[n_][0] / 24, lambda k: SH["young"][0] / 24 if k == "youngT" else SH[n_][1][k])
    def render(p): t0 = time.time(); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("F", os.path.basename(p), round(time.time() - t0, 1), flush=True)
    if sys.argv[1] == "--stills":
        for a in sys.argv[2:]: n_, t_ = a.split(":"); run(n_, float(t_)); render(os.path.join(OUT, f"still-{n_}-{t_}.png"))
    else:
        i, k = map(int, sys.argv[2].split("/")); only = sys.argv[3:]; d = os.path.join(OUT, "draft" if B.DRAFT else "full"); os.makedirs(d, exist_ok=True)
        for n_, f in [(n_, f) for n_ in SH if not only or WHERE[n_] in only for f in range(0, SH[n_][0], 2 if B.DRAFT else 1)][i::k]:
            p = os.path.join(d, f"{n_}-{f:04d}.png")
            if not os.path.exists(p): run(n_, f / 24); cy.seed = f; render(p)
