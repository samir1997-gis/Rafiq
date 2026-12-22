#!/usr/bin/env python3
"""h12-tawakkul (#403): tawakkul vs tawākul, told with the camel (al-Tirmidhī 2517). A 3D night desert (scene.js, meshes.py) under kinetic
type; the camel is loose from frame 0, tied on "Tie it", and the sun comes up on "AND trust". Script: brag-quiz/scripts/tawakkul.md.
Callum says the English, Rafiq every تَوَكُّل / تَواكُل; every move sits on its word (timings.py). Figures are faceless; the Prophet ﷺ is
only ever words on screen.

  python3 meshes.py && python3 build.py [three.module.js, esbuild on PATH or in $ESBUILD]   then   python3 render.py out/raw.mp4
"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); TAW = os.environ.get("VERSION") == "taw"; STOP = TAW or os.environ.get("VERSION") == "stop"; VO = os.path.join(ROOT, "brag-quiz/voice/tawakkul")
if STOP: OUT = os.path.join(OUT, os.environ["VERSION"]); os.makedirs(OUT, exist_ok=True)                    # version B: the "STOP" hook, a feeling in every line ("taw": the same with "STOP having tawaakul")
VOICE = lambda n: os.path.join(ROOT, "brag-quiz/voice/tawakkul-v2", n)
SR = 48000; CREAM, GOLD, INK, TEAL, RED = "#FFF6E2", "#F4C04E", "#14232A", "#2E7263", "#E5482F"
def load(f, tempo=1.0):
    af = ["-af", f"atempo={tempo}"] if tempo != 1 else []
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x):
    r = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 4).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
# line: (gap before it, tempo A, tempo B). The questions open early and close late (FORMATS.md, "Ask, don't answer yet")
ORDER = [("h1", .04, 1.1, 1.08), ("h2", .06, 1.1, 1.16), ("q", .16, 1.12, 1.18), ("wr", .16, 1.1, 1.12), ("no", .20, 1.05, 1.05), ("a", .06, 1.06, 1.06), ("c3x", .12, 1.05, 1.05),
         ("w1", .22, 1, 1), ("c1", .08, 1.12, 1.14), ("gp", .24, 1.08, 1.12), ("w2", .34, 1, 1), ("c2", .08, 1.1, 1.18), ("e", .28, 1.1, 1.18)]
ORDER = [(n, g * (.6 if STOP else .8), (b if STOP else a) * (1 if n in ("w1", "w2", "a") else 1.20 if STOP else 1.05)) for n, g, a, b in ORDER]   # 35 s at most (FORMATS.md)
AV = {"h1": "a-h1n", "h2": "a-h2n", "q": "../tawakkul/q2", "wr": "a-wr", "no": "a-no", "a": "../tawakkul/a", "c3x": "../tawakkul/c3c", "w1": "../tawakkul/w1", "c1": "../tawakkul/c1", "gp": "a-gp", "w2": "../tawakkul/w2", "c2": "a-c2", "e": "a-e"}
BV = {**AV, "h1": "b-h1", "h2": "b-h2", "q": "../tawakkul-stop/q2b", "wr": "b-wrb", "no": "b-no", "c3x": "../tawakkul-stop/c3c", "c1": "../tawakkul-stop/c1", "gp": "b-gp", "c2": "b-c2", "e": "b-e"}
if TAW: ORDER.insert(1, ("hw", .0, 1.0)); BV.update(h1="../tawakkul-v3/d-h1", hw="../tawakkul/w2", h2="../tawakkul-v3/d-h2b")                                # Rafiq says the word: Callum says both alike
def tight(x, keep=.06 if STOP else .10):                                                    # pauses inside a line cut down to `keep`; returns the sound and where each cut fell
    q = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")) < 10 ** ((-33 if STOP else -40) / 20); out, cuts, i, n = [], [], 0, len(x)
    ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0]))
    for a, b in zip(ed[::2], ed[1::2]):
        if a > 0 and b < n and b - a > (keep + .04) * SR: h = int(keep * SR / 2); out.append(x[i:a + h]); cuts.append((a + h, b - h)); i = b - h
    out.append(x[i:]); f = 96
    for o in out[:-1]: o[-f:] *= np.linspace(1, 0, f)
    for o in out[1:]: o[:f] *= np.linspace(0, 1, f)
    return np.concatenate(out), cuts
LINES, L, W, t = [], {}, {}, 0.0
for i, (n, gap, tempo) in enumerate(ORDER):
    src = (BV if STOP else AV)[n]; x = load(VOICE(src) + ".mp3", tempo)
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.where(e > 10 ** (-42 / 20))[0]; a, b = max(0, on[0] - int(.02 * SR)), min(len(x), on[-1] + int(.07 * SR))
    x, cuts = tight(x[a:b].copy()); f = int(.012 * SR); rm = lambda s: max(0, s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u)); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** ((-17 - lufs(x)) / 20)      # every line, Callum's or Rafiq's, at one level
    t += gap; k = n if n not in L else n + "_2"; L[k] = round(float(t), 3); W[k] = [(w, float(rm(max(0, s / tempo - a / SR))), float(rm(en / tempo - a / SR))) for w, s, en in json.load(open(VOICE(src) + ".words.json"))]
    LINES.append((x, t)); t += len(x) / SR
END = round(t + .85, 2)
def at(k, key, nth=0):
    h = [s for w, s, e in W[k] if key in re.sub(r"[^a-z']", "", w.lower())]; assert h, (k, key, W[k]); return round(L[k] + h[nth], 3)
AW = [s for w, s, e in W["a"]]; T_TRUST = L["a"] + AW[1]
TM = dict(lock=L["h2"] - .06, q=L["q"] - .10, wander=L["wr"] - .10, tie=L["a"] - .10, tight=at("c3x", "tie") + .16, sun0=at("c3x", "and") - .04, tk=L["w1"] - .10, part=at("c1", "part"), trust=at("c1", "then") - .05,
          gap=L["gp"] - .12, tl=L["w2"] - .10, end=L["e"] - .14); TM["ans"] = TM["tie"]
TM["shots"] = [["hook", 0], ["lock", TM["lock"]], ["ask", TM["q"]], ["wander", TM["wander"]], ["tie", TM["tie"]], ["sun", TM["sun0"]], ["plant", TM["tk"]], ["gap", TM["gap"]], ["idle", TM["tl"]], ["end", TM["end"]]]
NEV = .06; NO = at("no", "no"); TM["shakes"] = [[NEV + .05, .16], [NO + .03, .10], [TM["tight"], .05], [TM["sun0"] + .04, .09]]; CUTS = [TM[k] for k in ("lock", "q", "wander", "tie", "tk", "gap", "tl", "end")]

js, snds = [], []; T = js.append
def snd(f, t0, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t0), v, d))
def IN(s, t, y=46, d=.5, blur=14): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur({blur}px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{t:.3f});')
def POP(s, t, k=.55, d=.45): T(f'tl.fromTo("{s}",{{opacity:0,scale:{k}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(1.5)"}},{t:.3f});')
def SIDE(s, t, x): T(f'tl.fromTo("{s}",{{opacity:0,x:{x},filter:"blur(12px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"back.out(1.3)"}},{t:.3f});'); snd("ref/tap.wav", t, .30)
def OUTS(s, t, y=-60, d=.24): T(f'tl.to("{s}",{{opacity:0,y:{y},duration:{d},ease:"power2.in"}},{t:.3f});')
def PULSE(s, t, k=1.14): T(f'tl.fromTo("{s}",{{scale:1}},{{scale:{k},duration:.16,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{t:.3f});')
def DRAW(s, t, d=.5): T(f'tl.fromTo("{s}",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{d},ease:"power2.inOut"}},{t:.3f});')
for c in CUTS: snd("soft/whoosh.wav", c - .16, .42)

# 1 the hook. The whole line is on frame 0; NEVER slams
T(f'tl.fromTo("#never",{{scale:1.07}},{{scale:1,duration:.20,ease:"power3.in"}},{NEV - .06:.3f});'); T(f'tl.fromTo("#never",{{scaleY:.82,scaleX:1.1}},{{scaleY:1,scaleX:1,duration:.5,ease:"elastic.out(1,.45)",immediateRender:false}},{NEV + .14:.3f});')
snd("crash.wav", NEV + .02, .55, 1.5); snd("soft/impact.wav", NEV + .06, .5, 1.6)
T(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.75,duration:.04,ease:"power2.out"}},{NEV + .10:.3f});tl.to("#flash",{{opacity:0,duration:.35,ease:"power2.out"}},{NEV + .15:.3f});')
for i in range(3): T(f'tl.fromTo("#ring{i}",{{opacity:.9,scale:.15}},{{opacity:0,scale:{1.5 + i * .45},duration:{.7 + i * .15},ease:"power3.out",immediateRender:false}},{NEV + .12 + i * .06:.3f});')
rng = np.random.default_rng(5)
for i in range(26):
    a, r = rng.uniform(0, 6.28), rng.uniform(260, 640); T(f'tl.fromTo("#sp{i}",{{opacity:1,x:0,y:0,scale:1}},{{opacity:0,x:{r * np.cos(a):.0f},y:{r * .7 * np.sin(a):.0f},scale:.2,duration:{rng.uniform(.5, .95):.2f},ease:"power3.out",immediateRender:false}},{NEV + .12:.3f});')
for i, key in enumerate(("having", "taw") if TAW else ("that", "might", "not", "be", "taw") if STOP else ("confuse", "taw", "with", "this", "word")):
    h = L["hw"] if TAW and key == "taw" else at("h1", key); T(f'tl.fromTo("#hk{i}",{{y:0,scale:1}},{{y:-10,scale:1.1,duration:.14,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{h:.3f});tl.to("#hk{i}",{{opacity:1,duration:.12,ease:"power2.out"}},{h:.3f});')
    if key in ("not", "this") or TAW and key == "taw": T(f'tl.fromTo("#hk{i}",{{color:"{CREAM}"}},{{color:"{GOLD}",duration:.12,ease:"power2.out",immediateRender:false}},{h:.3f});'); snd("soft/thump.wav", h, .5); DRAW("#circ", h + .08, .45); snd("soft/scratch.wav", h + .1, .35)
OUTS("#s1", TM["lock"] - .20, -90)
# 2 the lock-in: two words, one hidden
SO, B2 = at("h2", "another" if TAW else "sounds"), at("h2", "and")
SIDE("#cdA", TM["lock"] + .10, -420); SIDE("#cdB", SO, 420); IN("#lk5", SO + .12); IN("#lk4", B2 + .02); PULSE("#cdB", at("h2", "one"), 1.12); snd("soft/thump.wav", at("h2", "one"), .45); OUTS("#s2", TM["q"] - .22, -70)
if TAW: DRAW("#nox", at("h2", "not"), .4); snd("soft/scratch.wav", at("h2", "not"), .4); T(f'tl.to("#cdA",{{filter:"brightness(.55)",duration:.3,ease:"power2.out"}},{at("h2", "not") + .1:.3f});')
# 3 the question, left hanging
IN("#q0", at("q", "man") - .1, 30); SIDE("#q1", at("q", "should") - .05, -460); SIDE("#q2", at("q", "leave") - .1, 460); OUTS("#s5", TM["wander"] - .22, -70)
# 4 the first rehook: the wrong answer everyone gives … NO
IN("#w1t", L["wr"], 30); IN("#w2t", at("wr", "leave") - .08, 30); r = at("wr", "right"); POP("#w3t", r - .05, .5); snd("ref/tap.wav", r, .4); OUTS("#wrA", NO - .20, -50, .18)
T(f'tl.fromTo("#no",{{opacity:0,scale:2.1}},{{opacity:1,scale:1,duration:.22,ease:"power3.in"}},{NO - .14:.3f});'); snd("crash.wav", NO, .40, 1.2); snd("soft/impact.wav", NO + .02, .5, 1.4); OUTS("#s8", TM["tie"] - .16, -60, .18)
T(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.45,duration:.04,ease:"power2.out",immediateRender:false}},{NO + .06:.3f});tl.to("#flash",{{opacity:0,duration:.3,ease:"power2.out"}},{NO + .11:.3f});')
# 5 his ﷺ answer: tie it … AND trust, and the sun comes up
POP("#a1", L["a"] - .04, .6); snd("soft/thump.wav", L["a"], .5); POP("#a2", T_TRUST - .04, .6); snd("soft/shimmer.wav", T_TRUST, .3, 1.2)
IN("#a1e", at("c3x", "tie") - .05, 24); snd("soft/creak.wav", TM["tight"] - .25, .5, .6); snd("soft/impact.wav", TM["tight"], .4, 1.2)
T(f'tl.fromTo("#a2e",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.32,ease:"back.out(1.5)"}},{at("c3x", "and") - .02:.3f});'); snd("soft/shimmer.wav", TM["sun0"], .7, 2.4); snd("soft/impact.wav", TM["sun0"], .45, 1.6); IN("#a2t", at("c3x", "trust") - .04, 18)
T(f'tl.fromTo("#sunf",{{opacity:0}},{{opacity:.6,duration:.16,ease:"power2.out"}},{TM["sun0"] - .06:.3f});tl.to("#sunf",{{opacity:0,duration:.9,ease:"power2.out"}},{TM["sun0"] + .10:.3f});'); IN("#src2", T_TRUST + .2, 16); OUTS("#s6", TM["tk"] - .22, -70)
# 6 so that is tawakkul
POP("#tw", L["w1"] - .04, .5); snd("soft/shimmer.wav", L["w1"], .30, 1.3); IN("#twl", L["w1"] + .15, 24); PULSE("#kk", L["w1"] + .42, 1.35); PULSE("#kk", L["w1"] + .66, 1.35); snd("soft/tick.wav", L["w1"] + .42, .5); snd("soft/tick.wav", L["w1"] + .62, .5)
SIDE("#p1", at("c1", "do") - .04, -460); SIDE("#p2", at("c1", "trust") - .06, 460); snd("soft/shimmer.wav", TM["trust"] + .55, .4, 1.4); OUTS("#s3", TM["gap"] - .22, -70)
# 7 the second rehook: then what is the other word?
IN("#g1", L["gp"], 30); IN("#g2", at("gp", "don") - .30, 30); POP("#g3", at("gp", "call") + .1, .5); snd("soft/thump.wav", at("gp", "call") + .1, .5)
T(f'tl.fromTo("#g3 .q",{{rotation:-9}},{{rotation:9,duration:.09,ease:"sine.inOut",yoyo:true,repeat:{max(5, int((TM["tl"] - at("gp", "don")) / .09) - 2)},immediateRender:false}},{at("gp", "don"):.3f});'); snd("soft/rumble.wav", at("gp", "don"), .35, max(.6, TM["tl"] - at("gp", "don"))); OUTS("#s9", TM["tl"] - .18, -60, .18)
# 8 tawākul: one sound stretched
POP("#tl", L["w2"] - .04, .5); IN("#tll", L["w2"] + .15, 24); snd("soft/impact.wav", L["w2"], .5, 1.4)
st = at("c2", "stretch"); T(f'tl.fromTo("#aa",{{scaleX:1}},{{scaleX:2.7,duration:.55,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#aa",{{scaleX:1.35,duration:.4,ease:"back.out(1.5)"}},{st + .75:.3f});')
T(f'tl.fromTo("#tll .r",{{x:0}},{{x:104,duration:.55,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#tll .r",{{x:22,duration:.4,ease:"back.out(1.5)"}},{st + .75:.3f});tl.fromTo("#tll .l",{{x:0}},{{x:-104,duration:.55,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#tll .l",{{x:-22,duration:.4,ease:"back.out(1.5)"}},{st + .75:.3f});'); snd("ref/swoosh-low.wav", st, .4)
T(f'tl.fromTo("#alif",{{scaleY:1}},{{scaleY:1.28,duration:.4,ease:"power2.inOut",yoyo:true,repeat:1,immediateRender:false}},{st:.3f});'); IN("#str", at("c2", "one") - .03, 20, .3); OUTS("#str", at("c2", "do") - .26, -30)
SIDE("#n1", at("c2", "do") - .06, -460); SIDE("#n2", at("c2", "call") - .06, 460); OUTS("#s4", TM["end"] - .20, -70)
# 9 the ask
wk = at("e", "your"); IN("#e1", L["e"] - .02, 30); SIDE("#v1", at("e", "which"), -420); SIDE("#v2", wk, 420); IN("#or", wk + .15, 0)
c = at("e", "comment"); POP("#cm", c - .05, .7); T(f'tl.fromTo("#hand",{{y:0}},{{y:20,duration:.3,ease:"power1.inOut",yoyo:true,repeat:5,immediateRender:false}},{c + .1:.3f});'); snd("soft/tick-lo.wav", c, .5)
sn = at("e", "send"); OUTS("#ask", sn - .30, -60); IN("#snd", sn - .04, 30); snd("ref/short-swoosh.wav", sn, .3); PULSE("#snd b", at("e", "never"), 1.08)

F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:#000;font-family:FR;color:{CREAM}}}#gl,.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#gl{{transform-origin:50% 50%}}#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,10,14,.55) 100%),linear-gradient(rgba(5,16,22,.62),transparent 44%,transparent 70%,rgba(8,12,12,.55))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;line-height:1.08;text-shadow:0 5px 0 rgba(4,14,18,.55),0 10px 40px rgba(0,0,0,.65)}}.ar{{font-family:AR;direction:rtl;line-height:1.5}}.w{{display:inline-block}}.hid{{opacity:0}}
.g{{color:{GOLD}}}.rd{{color:{RED}}}.pill{{display:inline-flex;align-items:center;gap:22px;padding:20px 44px 22px;border-radius:999px;font-size:60px;text-shadow:none;box-shadow:0 18px 40px rgba(0,0,0,.45)}}.pt{{background:{TEAL};color:{CREAM}}}.pc{{background:{CREAM};color:{INK}}}.pr{{background:#8f2a1d;color:{CREAM}}}
.card{{position:absolute;width:460px;height:330px;border-radius:44px;background:linear-gradient(160deg,rgba(255,250,236,.98),rgba(240,225,190,.98));color:{INK};text-align:center;box-shadow:0 26px 60px rgba(0,0,0,.5),inset 0 -10px 0 rgba(168,132,44,.35)}}.card .ar{{font-size:140px;line-height:1.45;height:205px}}.card i{{font-style:normal;font-size:52px;display:block;margin-top:8px}}
.ring{{position:absolute;left:190px;top:40px;width:700px;height:700px;border-radius:50%;border:12px solid {GOLD};opacity:0}}.sp{{position:absolute;left:534px;top:390px;width:16px;height:16px;border-radius:50%;background:#ffe2a0;box-shadow:0 0 22px 6px #ffb347;opacity:0}}
#logo{{position:absolute;top:84px;left:0;right:0;display:flex;justify-content:center;gap:14px;align-items:center;direction:ltr}}#logo div{{position:relative;width:58px;height:58px;border-radius:16px;background:{CREAM};color:{INK};font:38px/50px AR;text-align:center}}#logo em{{position:absolute;right:9px;top:8px;width:9px;height:9px;border-radius:50%;background:#B4322A}}#logo b{{font:44px/58px AR;text-shadow:0 2px 12px rgba(0,0,0,.6)}}"""
h = lambda i, w: f'<span class="w" id="hk{i}" style="opacity:.86">{w}</span>'
BIG = lambda w, z, y: f'<div class="t rd" id="never" style="top:{y}px;font-size:{z}px;line-height:1;text-shadow:0 10px 0 #5e140a,0 24px 60px rgba(0,0,0,.7)">{w}</div>'
CIRC = lambda d: f'<svg class="fx" viewBox="0 0 1080 1920"><path id="circ" pathLength="1" d="{d}" fill="none" stroke="{GOLD}" stroke-width="9" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
HOOK = (BIG("STOP!", 330, 205) + f'<div class="t" style="top:560px;font-size:112px">{h(0,"That")} {h(1,"might")}<br>{h(2,"NOT")} {h(3,"be")}</div><div class="t" style="top:815px;font-size:112px">{h(4,"tawakkul")}</div>' + CIRC("M 350 745 C 358 680 570 670 592 738 C 605 812 366 822 341 758 C 332 715 425 682 535 690")) if STOP else (
        BIG("NEVER", 290, 225) + f'<div class="t" style="top:545px;font-size:112px">{h(0,"confuse")}<br>{h(1,"tawakkul")}</div><div class="t" style="top:805px;font-size:96px">{h(2,"with")} {h(3,"THIS")} {h(4,"word")}</div>' + CIRC("M 425 855 C 432 795 620 785 641 850 C 654 918 441 928 416 866 C 407 825 492 795 588 802"))
NOX, CB = "", '<div style="font-size:190px;line-height:205px">?</div><i>? ? ?</i>'
if TAW:
    HOOK = BIG("STOP", 370, 205) + f'<div class="t" style="top:590px;font-size:112px">{h(0,"having")}</div><div class="t" style="top:735px;font-size:150px">{h(1,"tawaakul")}</div>' + CIRC("M 190 835 C 200 735 850 720 885 825 C 905 930 215 945 175 850 C 160 780 420 742 640 742")
    NOX = '<svg style="position:absolute;inset:0" viewBox="0 0 460 330"><path id="nox" pathLength="1" d="M 60 275 C 170 215 290 130 405 50" fill="none" stroke="#e8432e" stroke-width="20" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'; CB = '<div class="ar">تَواكُل</div><i>means… ?</i>'
body = f"""<canvas id="gl" width="1080" height="1920"></canvas><div class="fx" id="vig"></div><div class="fx" id="sunf" style="opacity:0;background:radial-gradient(circle at 60% 55%,#fff1c9,#ffb14a 45%,transparent 80%)"></div>
<div id="logo"><div>ر<em></em></div><b>رَفِيق</b></div>
<div class="sc" id="s1">{''.join(f'<div class="ring" id="ring{i}"></div>' for i in range(3))}{''.join(f'<div class="sp" id="sp{i}"></div>' for i in range(26))}
{HOOK}</div>
<div class="sc" id="s2"><div class="card hid" id="cdA" style="left:60px;top:260px"><div class="ar">تَوَكُّل</div><i>tawakkul</i>{NOX}</div><div class="card hid" id="cdB" style="left:560px;top:260px;background:linear-gradient(160deg,#a8331f,#6e1d12);color:{CREAM}">{CB}</div>
 <div class="t hid" id="lk5" style="top:640px;font-size:70px">sounds almost the same</div><div class="t hid" id="lk4" style="top:745px;font-size:74px;white-space:nowrap">might be the one <span class="g">you’ve</span> got</div></div>
<div class="sc" id="s8"><div id="wrA" class="sc"><div class="t hid" id="w1t" style="top:235px;font-size:92px">Trusting Allah means</div><div class="t hid" id="w2t" style="top:350px;font-size:120px">you <span class="g">leave it loose</span></div><div class="t hid" id="w3t" style="top:520px;font-size:130px">right?</div></div><div class="t rd hid" id="no" style="top:225px;font-size:400px;line-height:1;text-shadow:0 12px 0 #5e140a,0 24px 60px rgba(0,0,0,.7)">NO!</div></div>
<div class="sc" id="s9"><div class="t hid" id="g1" style="top:235px;font-size:88px">What do you call it</div><div class="t hid" id="g2" style="top:345px;font-size:88px;white-space:nowrap">when you <span class="rd">DON’T</span> tie it?</div><div class="t hid" id="g3" style="top:500px"><span class="w q rd" style="font-size:330px;line-height:1;text-shadow:0 10px 0 #5e140a,0 24px 60px rgba(0,0,0,.7)">?</span></div></div>
<div class="sc" id="s3"><div class="t ar hid" id="tw" style="top:150px;font-size:250px;line-height:1.55">تَوَ<span class="g">كُّ</span>ل</div><div class="t hid" id="twl" style="top:530px;font-size:92px">tawa<span class="g w" id="kk">kk</span>ul</div>
 <div class="t hid" id="p1" style="top:665px"><span class="pill pc">1 · Do your part</span></div><div class="t hid" id="p2" style="top:790px"><span class="pill pt">2 · Trust Allah with the result</span></div></div>
<div class="sc" id="s4"><div class="t hid" id="tl" style="top:150px"><div class="ar" style="font-size:250px;line-height:1.55">تَو<span class="rd w" id="alif" style="transform-origin:50% 72%">ا</span>كُل</div></div><div class="t hid" id="tll" style="top:530px;font-size:92px"><span class="w l">taw</span><span class="w rd" id="aa">aa</span><span class="w r">kul</span></div>
 <div class="t hid" id="str" style="top:670px;font-size:64px">one stretched sound</div><div class="t hid" id="n1" style="top:665px"><span class="pill pc">✕ Do nothing</span></div><div class="t hid" id="n2" style="top:790px"><span class="pill pr">✕ Call it “trust”</span></div></div>
<div class="sc" id="s5"><div class="t hid" id="q0" style="top:215px;font-size:76px">A man asked<br><span class="g">the Prophet</span> <span style="font-family:AR">ﷺ</span></div><div class="t hid" id="q1" style="top:450px"><span class="pill pc" style="font-size:66px">Should I tie my camel?</span></div><div class="t hid" id="q2" style="top:590px"><span class="pill pt" style="font-size:62px">Or leave it, and trust Allah?</span></div></div>
<div class="sc" id="s6"><div class="t ar" style="top:170px;font-size:168px;line-height:1.6"><span class="w hid" id="a1">اِعْقِلْها</span> <span class="w g hid" id="a2">وَتَوَكَّلْ</span></div><div class="t" style="top:470px;font-size:120px"><span class="w hid" id="a1e">Tie it.</span> <span class="w g hid" id="a2e" style="font-size:150px">AND</span> <span class="w hid" id="a2t">trust.</span></div><div class="t hid" id="src2" style="top:650px;font-size:40px">The Prophet <span style="font-family:AR">ﷺ</span> · al-Tirmidhi 2517</div></div>
<div class="sc" id="s7"><div class="sc" id="ask"><div class="t hid" id="e1" style="top:190px;font-size:104px">Which one was<br><span class="g">your week?</span></div><div class="card hid" id="v1" style="left:60px;top:455px"><div class="ar">تَوَ<span style="color:{TEAL}">كُّ</span>ل</div><i>tawakkul</i></div><div class="card hid" id="v2" style="left:560px;top:455px"><div class="ar">تَو<span style="color:#B4322A">ا</span>كُل</div><i>tawaakul</i></div>
 <div class="t hid" id="or" style="top:590px;left:490px;right:490px;font-size:46px;height:100px;line-height:96px;border-radius:50%;background:{INK};text-shadow:none">or</div></div><div class="t hid" id="cm" style="top:835px"><span class="pill pt" style="font-size:68px">Comment below <span class="w" id="hand">👇</span></span></div><div class="t hid" id="snd" style="top:300px;font-size:84px">Send this to<br>the friend who<br><b class="g w" style="font-size:112px;margin-top:14px">never ties<br>the camel 🐪</b></div></div>
<div class="fx" id="flash" style="opacity:0;background:#fff3d6"></div>"""
if __name__ == "__main__":
    es, three = os.environ.get("ESBUILD", "esbuild"), sys.argv[1]
    subprocess.run([es, "scene.js", "--bundle", "--minify", f"--alias:three={three}", f"--outfile={OUT}/scene.min.js", "--log-level=warning"], cwd=HERE, check=True)
    gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read()
    open(os.path.join(OUT, "index.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{body}<script>{gs}</script><script>window.TM={json.dumps(TM)};window.MESHES={open(os.path.join(HERE, 'out', 'meshes.json')).read()}</script><script src="scene.min.js"></script><script>
const tl=gsap.timeline({{paused:true}});{"".join(js)}
const CUTS={json.dumps(CUTS)},gl=document.getElementById("gl");
window.frame=t=>{{tl.seek(t,false);update3d(t);let b=0,x=0;CUTS.forEach((c,i)=>{{const d=t-c;if(d>-.13&&d<.17){{const k=d<0?Math.pow(1+d/.13,2):Math.pow(1-d/.17,2);b=26*k;x=(i%2?1:-1)*(d<0?-1:1)*170*k;}}}});gl.style.filter=b?`blur(${{b}}px)`:"";gl.style.transform=b?`translateX(${{x}}px) scale(1.34)`:"";}};window.DUR={END};</script>""")
    # the sound: voices, effects, the fountain bed and a little wind, at -16 LUFS
    n = int(END * SR); vo, fx = np.zeros(n + SR * 3, np.float32), np.zeros(n + SR * 3, np.float32)
    for x, t0 in LINES: i = int(t0 * SR); vo[i:i + len(x)] += x
    for f, t0, v, d in snds:
        x = load(f); x = x[:int(d * SR)] if d else x; m = min(len(x), 2400); x = x.copy(); x[-m:] *= np.linspace(1, 0, m); i = int(t0 * SR); j = min(len(fx), i + len(x)); fx[i:j] += x[:j - i] * v * .62
    bed = np.resize(load(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3")), n) * .10 + np.resize(load(os.path.join(ROOT, "brag-quiz/sfx/soft/wind.wav")), n) * .07
    y = vo[:n] + fx[:n] + bed; f = int(.25 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, "audio.wav")], input=y.tobytes(), check=True)
    print("built", END, "s", {k: round(v, 2) for k, v in L.items()}, {k: v if isinstance(v, list) else round(v, 2) for k, v in TM.items()})
