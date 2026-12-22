#!/usr/bin/env python3
"""The fourth cut (#403), after the trial reel (51% left at 3 s, 27% at 8 s, flat to 31 s, then gone on "Send this to…"): the camel question starts
at 4 s, the ending is short and runs back into frame 0. film.py renders the pictures; this writes their times, the words over them and the sound.
  python3 film_text.py            → out/film/times.json, text.html, audio.wav
  python3 film_text.py --join out.mp4 [--stills t…]   lays the words over out/film/f*.png"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out", "film"); os.makedirs(OUT, exist_ok=True); FPS = 24
VOICE = lambda n: os.path.join(ROOT, "brag-quiz/voice/tawakkul-v4", n)
SR = 48000; CREAM, GOLD, INK, TEAL, RED = "#FFF6E2", "#F4C04E", "#14232A", "#2E7263", "#E5482F"
def load(f, tempo=1.0):
    af = ["-af", f"atempo={tempo}"] if tempo != 1 else []
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x):
    r = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 4).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
# line: (gap before it, tempo)
TIED = os.environ.get("ENDING") == "tied"                                                # the other ending: "was your camel tied, or loose?"
ORDER = [("h1", .03, 1.20), ("h2", .04, 1.26), ("q", .12, 1.28), ("wr", .14, 1.26), ("no", .30, 1.16), ("a", .30, 1.04), ("tie", .30, 1.10), ("w1", .40, 1), ("c1", .10, 1.18), ("gp", .22, 1.18), ("w2", .45, 1), ("c2", .10, 1.14), ("e", 1.75, 1.16 if TIED else 1.10)]; DROP = {}   # words left out of a line: from the first up to the second
VOICES = {"h1": "../tawakkul-v2/a-h1n", "a": "../tawakkul/a", "w1": "../tawakkul/w1", "w2": "../tawakkul/w2", "h2": "h3", "q": "q2", "no": "no2", "c1": "c3", "c2": "c4", **({} if TIED else {"e": "e2"})}; PAUSE = {"no": .28, "e": .30, "c2": .22, "c1": .12, "tie": .16}   # the pauses kept inside a line
def tight(x, keep=.055):                                                    # pauses inside a line cut down to `keep`; returns the sound and where each cut fell
    q = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")) < 10 ** ((-33) / 20); out, cuts, i, n = [], [], 0, len(x)
    ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0]))
    for a, b in zip(ed[::2], ed[1::2]):
        if a > 0 and b < n and b - a > (keep + .04) * SR: h = int(keep * SR / 2); out.append(x[i:a + h]); cuts.append((a + h, b - h)); i = b - h
    out.append(x[i:]); f = 96
    for o in out[:-1]: o[-f:] *= np.linspace(1, 0, f)
    for o in out[1:]: o[:f] *= np.linspace(0, 1, f)
    return np.concatenate(out), cuts
LINES, L, W, t = [], {}, {}, 0.0
for i, (n, gap, tempo) in enumerate(ORDER):
    src = VOICES.get(n, n); x = load(VOICE(src) + ".mp3", tempo); WD = json.load(open(VOICE(src) + ".words.json"))
    if n in DROP: k0, k1 = (next(s for w, s, e in WD if key == re.sub(r"[^a-z]", "", w.lower())) - .06 for key in DROP[n]); x = np.r_[x[:int(k0 / tempo * SR)], x[int(k1 / tempo * SR):]]; WD = [(w, s - (k1 - k0) * (s >= k1), e - (k1 - k0) * (s >= k1)) for w, s, e in WD if not k0 <= s < k1]
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.where(e > 10 ** (-42 / 20))[0]; a, b = max(0, on[0] - int(.02 * SR)), min(len(x), on[-1] + int(.07 * SR))
    x, cuts = tight(x[a:b].copy(), PAUSE.get(n, .055)); f = int(.012 * SR); rm = lambda s: max(0, s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u)); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** ((-17 - lufs(x)) / 20)      # every line, Callum's or Rafiq's, at one level
    t += gap; k = n if n not in L else n + "_2"; L[k] = round(float(t), 3); W[k] = [(w, float(rm(max(0, s / tempo - a / SR))), float(rm(en / tempo - a / SR))) for w, s, en in WD]
    LINES.append((x, t)); t += len(x) / SR
END = round((t + (.30 if TIED else 1.0)) * FPS) / FPS                                                       # it stops soon after the last word: the last picture is the first one again
def at(k, key, nth=0):
    h = [s for w, s, e in W[k] if key in re.sub(r"[^a-z']", "", w.lower())]; assert h, (k, key, W[k]); return round(L[k] + h[nth], 3)
T_TRUST = L["a"] + W["a"][1][1]; NEV, NO = .06, at("no", "no")
TM = dict(keep=L["h2"] - .06, lose=at("h2", "only") - .06, ask=L["q"] - .08, ask2=at("q", "man") - .10, wander=L["wr"] - .08, no=NO - .04, tie=L["a"] - .08, tight=at("tie", "tie") + .14, sun=at("tie", "and") - .04, plant=L["w1"] - .08, gap=L["gp"] - .10, idle=L["w2"] - .08, end=L["e"] - .10)
SHOTS = ["hook", "keep", "lose", "ask", "ask2", "wander", "no", "tie", "sun", "plant", "gap", "idle", "end"]; TM = {k: round(round(v * FPS) / FPS, 4) for k, v in TM.items()}; TM["hook"] = 0; CUTS = [TM[k] for k in SHOTS[1:]]
json.dump({"shots": [[k, TM[k]] for k in SHOTS], "end": END, "tight": TM["tight"]}, open(os.path.join(OUT, "times.json"), "w"))
js, snds = [], []; T = js.append
def snd(f, t0, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t0), v, d))
def IN(s, t, y=46, d=.5, blur=14): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur({blur}px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{t:.3f});')
def POP(s, t, k=.55, d=.45): T(f'tl.fromTo("{s}",{{opacity:0,scale:{k}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(1.5)"}},{t:.3f});')
def SIDE(s, t, x): T(f'tl.fromTo("{s}",{{opacity:0,x:{x},filter:"blur(12px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.5,ease:"back.out(1.3)"}},{t:.3f});'); snd("ref/tap.wav", t, .30)
def OUTS(s, t, y=-60, d=.24): T(f'tl.to("{s}",{{opacity:0,y:{y},duration:{d},ease:"power2.in"}},{t:.3f});')
def PULSE(s, t, k=1.14): T(f'tl.fromTo("{s}",{{scale:1}},{{scale:{k},duration:.16,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{t:.3f});')
def DRAW(s, t, d=.5): T(f'tl.fromTo("{s}",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{d},ease:"power2.inOut"}},{t:.3f});')
for k in SHOTS[1:]:
    if k not in ("no", "sun"): snd("soft/whoosh.wav", TM[k] - .16, .40)
# 1 the hook. The whole line is on frame 0; NEVER slams
T(f'tl.fromTo("#never",{{scale:1.07}},{{scale:1,duration:.20,ease:"power3.in"}},{NEV - .06:.3f});'); T(f'tl.fromTo("#never",{{scaleY:.82,scaleX:1.1}},{{scaleY:1,scaleX:1,duration:.5,ease:"elastic.out(1,.45)",immediateRender:false}},{NEV + .14:.3f});')
snd("crash.wav", NEV + .02, .55, 1.5); snd("soft/impact.wav", NEV + .06, .5, 1.6)
T(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.75,duration:.04,ease:"power2.out"}},{NEV + .10:.3f});tl.to("#flash",{{opacity:0,duration:.35,ease:"power2.out"}},{NEV + .15:.3f});')
for i in range(3): T(f'tl.fromTo("#ring{i}",{{opacity:.9,scale:.15}},{{opacity:0,scale:{1.5 + i * .45},duration:{.7 + i * .15},ease:"power3.out",immediateRender:false}},{NEV + .12 + i * .06:.3f});')
rng = np.random.default_rng(5)
for i in range(26):
    a, r = rng.uniform(0, 6.28), rng.uniform(260, 640); T(f'tl.fromTo("#sp{i}",{{opacity:1,x:0,y:0,scale:1}},{{opacity:0,x:{r * np.cos(a):.0f},y:{r * .7 * np.sin(a):.0f},scale:.2,duration:{rng.uniform(.5, .95):.2f},ease:"power3.out",immediateRender:false}},{NEV + .12:.3f});')
for i, key in enumerate(("confuse", "taw", "with", "this", "word")):
    h = at("h1", key); T(f'tl.fromTo("#hk{i}",{{y:0,scale:1}},{{y:-10,scale:1.1,duration:.14,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{h:.3f});tl.to("#hk{i}",{{opacity:1,duration:.12,ease:"power2.out"}},{h:.3f});')
    if key in ("not", "this"): T(f'tl.fromTo("#hk{i}",{{color:"{CREAM}"}},{{color:"{GOLD}",duration:.12,ease:"power2.out",immediateRender:false}},{h:.3f});'); snd("soft/thump.wav", h, .5); DRAW("#circ", h + .08, .45); snd("soft/scratch.wav", h + .1, .35)
OUTS("#s1", TM["keep"] - .16, -70, .16)

# 2 one keeps, one loses: the same post twice
IN("#k1", TM["keep"], 24, .22); IN("#k3", at("h2", "trust") - .04, 20, .25); snd("soft/creak.wav", TM["keep"], .4, .5); OUTS("#sk", TM["lose"] - .12, -40, .12)
POP("#l1", TM["lose"] + .04, .6, .3); snd("soft/impact.wav", at("h2", "one") + .22, .26, 1.4); OUTS("#sl", TM["ask"] - .16, -50, .16)
# 3 his question, first the words, then who asked it
SIDE("#q1", at("q", "do") - .03, -460); SIDE("#q2", at("q", "leave") - .10, 460); OUTS("#sq", TM["ask2"] - .16, -50, .16); IN("#q3", TM["ask2"] + .04, 26); IN("#q4", at("q", "prophet") - .08, 26); OUTS("#sask2", TM["wander"] - .18, -60, .18)
# 4 the wrong answer … NO
IN("#w1t", L["wr"], 26); IN("#w2t", at("wr", "let") - .08, 26); r = at("wr", "right"); POP("#w3t", r - .05, .5); snd("soft/thump.wav", at("wr", "go") + .10, .55); snd("ref/tap.wav", r, .4); OUTS("#wrA", TM["no"] - .12, -40, .12)
T(f'tl.fromTo("#no",{{opacity:0,scale:2.0}},{{opacity:1,scale:1,duration:.18,ease:"power3.in"}},{NO - .10:.3f});'); snd("crash.wav", NO + .02, .42, 1.2); snd("soft/impact.wav", NO + .04, .5, 1.4); T(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.4,duration:.04,ease:"power2.out",immediateRender:false}},{NO + .06:.3f});tl.to("#flash",{{opacity:0,duration:.3,ease:"power2.out"}},{NO + .11:.3f});'); OUTS("#sn", TM["tie"] - .14, -50, .14)
# 5 his ﷺ answer
POP("#a1", L["a"] - .04, .6); snd("soft/thump.wav", L["a"], .5); POP("#a2", T_TRUST - .04, .6); snd("soft/shimmer.wav", T_TRUST, .3, 1.2); IN("#a1e", at("tie", "tie") - .05, 24); snd("soft/creak.wav", TM["tight"] - .22, .3, .6); snd("soft/impact.wav", TM["tight"] + .12, .20, 1.2)
T(f'tl.fromTo("#a2e",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.32,ease:"back.out(1.5)"}},{at("tie", "and") - .02:.3f});'); snd("soft/shimmer.wav", TM["sun"], .7, 2.4); snd("soft/impact.wav", TM["sun"] + .10, .2, 1.6); IN("#a2t", at("tie", "trust") - .04, 18); IN("#src2", T_TRUST + .2, 16); T(f'tl.fromTo("#sunf",{{opacity:0}},{{opacity:.55,duration:.08,ease:"power2.out"}},{TM["sun"] - .04:.3f});tl.to("#sunf",{{opacity:0,duration:.8,ease:"power2.out"}},{TM["sun"] + .05:.3f});'); OUTS("#s6", TM["plant"] - .18, -60, .18)
# 6 tawakkul
POP("#tw", L["w1"] - .04, .5); snd("soft/shimmer.wav", L["w1"], .30, 1.3); IN("#twl", L["w1"] + .12, 24); PULSE("#kk", L["w1"] + .42, 1.35); snd("soft/tick.wav", L["w1"] + .42, .5)
for i, k in enumerate(("revise", "apply")): POP(f"#p{i}", at("c1", k) - .05, .6, .35); snd("soft/tick.wav", at("c1", k), .45)
SIDE("#p3", at("c1", "leave") - .10, 460); snd("soft/shimmer.wav", at("c1", "result"), .4, 1.4); OUTS("#s3", TM["gap"] - .18, -60, .18)
# 7 the second rehook
IN("#g1", L["gp"], 26); IN("#g2", at("gp", "when") - .04, 26); PULSE("#g2 .rd", at("gp", "drop"), 1.12); snd("soft/thump.wav", at("gp", "drop"), .5); IN("#g3", at("gp", "call", 1) - .10, 26); POP("#g4", at("gp", "trust") - .02, .5); snd("soft/rumble.wav", at("gp", "trust"), .35, max(.5, TM["idle"] - at("gp", "trust"))); OUTS("#s9", TM["idle"] - .16, -50, .16)
# 8 tawākul
POP("#tl", L["w2"] - .04, .5); IN("#tll", L["w2"] + .12, 24); snd("soft/impact.wav", L["w2"], .5, 1.4); st = at("c2", "two"); IN("#str", at("c2", "two") - .03, 20, .3); snd("ref/swoosh-low.wav", st, .4)
T(f'tl.fromTo("#aa",{{scaleX:1}},{{scaleX:2.7,duration:.45,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#aa",{{scaleX:1.35,duration:.35,ease:"back.out(1.5)"}},{st + .6:.3f});tl.fromTo("#tll .r",{{x:0}},{{x:104,duration:.45,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#tll .r",{{x:22,duration:.35,ease:"back.out(1.5)"}},{st + .6:.3f});tl.fromTo("#tll .l",{{x:0}},{{x:-104,duration:.45,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#tll .l",{{x:-22,duration:.35,ease:"back.out(1.5)"}},{st + .6:.3f});tl.fromTo("#alif",{{scaleY:1}},{{scaleY:1.28,duration:.35,ease:"power2.inOut",yoyo:true,repeat:1,immediateRender:false}},{st:.3f});')
OUTS("#str", at("c2", "and") - .16, -24, .16); IN("#gone", at("c2", "camel") - .10, 24); CMP = L["e"] - 1.72; OUTS("#s4", CMP - .10, -60, .16); SIDE("#c1", CMP, -460); SIDE("#c2", CMP + .10, 460); OUTS("#cmp", TM["end"] - .16, -60, .16)
# 9 the ask, short, over the first picture of the film
if TIED: IN("#e1", L["e"], 24, .3); POP("#v1", at("e", "tied") - .04, .6, .35); snd("ref/tap.wav", at("e", "tied"), .4); POP("#v2", at("e", "loose") - .04, .6, .35); snd("ref/tap.wav", at("e", "loose"), .4); c = at("e", "one"); POP("#cm", c - .05, .7); snd("soft/tick-lo.wav", c, .5); T(f'tl.fromTo("#hand",{{y:0}},{{y:18,duration:.3,ease:"power1.inOut",yoyo:true,repeat:3,immediateRender:false}},{c + .1:.3f});')
else:
    IN("#e1", L["e"], 24, .3); IN("#e2", at("e", "still") - .06, 24, .3); w0 = at("e", "still") + .15
    for i in range(3): POP(f"#x{i}", w0 + i * .30, .6, .35); snd("ref/tap.wav", w0 + i * .30, .22)
    POP("#cm", w0 + 1.05, .7)

F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR;color:{CREAM}}}#gl,.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#gl{{transform-origin:50% 50%}}#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,10,14,.55) 100%),linear-gradient(rgba(5,16,22,.62),transparent 44%,transparent 70%,rgba(8,12,12,.55))}}
.t{{position:absolute;left:40px;right:40px;text-align:center;line-height:1.08;text-shadow:0 5px 0 rgba(4,14,18,.55),0 10px 40px rgba(0,0,0,.65)}}.ar{{font-family:AR;direction:rtl;line-height:1.5}}.w{{display:inline-block}}.hid{{opacity:0}}
.g{{color:{GOLD}}}.rd{{color:{RED}}}.pill{{margin:0 6px;display:inline-flex;align-items:center;gap:22px;padding:20px 44px 22px;border-radius:999px;font-size:60px;text-shadow:none;box-shadow:0 18px 40px rgba(0,0,0,.45)}}.pt{{background:{TEAL};color:{CREAM}}}.pc{{background:{CREAM};color:{INK}}}.pr{{background:#8f2a1d;color:{CREAM}}}
.card{{position:absolute;width:460px;height:330px;border-radius:44px;background:linear-gradient(160deg,rgba(255,250,236,.98),rgba(240,225,190,.98));color:{INK};text-align:center;box-shadow:0 26px 60px rgba(0,0,0,.5),inset 0 -10px 0 rgba(168,132,44,.35)}}.card .ar{{font-size:140px;line-height:1.45;height:205px}}.card i{{font-style:normal;font-size:52px;display:block;margin-top:8px}}
.ring{{position:absolute;left:190px;top:40px;width:700px;height:700px;border-radius:50%;border:12px solid {GOLD};opacity:0}}.sp{{position:absolute;left:534px;top:390px;width:16px;height:16px;border-radius:50%;background:#ffe2a0;box-shadow:0 0 22px 6px #ffb347;opacity:0}}
#logo{{position:absolute;top:84px;left:0;right:0;display:flex;justify-content:center;gap:14px;align-items:center;direction:ltr}}#logo div{{position:relative;width:58px;height:58px;border-radius:16px;background:{CREAM};color:{INK};font:38px/50px AR;text-align:center}}#logo em{{position:absolute;right:9px;top:8px;width:9px;height:9px;border-radius:50%;background:#B4322A}}#logo b{{font:44px/58px AR;text-shadow:0 2px 12px rgba(0,0,0,.6)}}"""
h = lambda i, w: f'<span class="w" id="hk{i}" style="opacity:.86">{w}</span>'
BIG = lambda w, z, y: f'<div class="t rd" id="never" style="top:{y}px;font-size:{z}px;line-height:1;text-shadow:0 10px 0 #5e140a,0 24px 60px rgba(0,0,0,.7)">{w}</div>'
CIRC = lambda d: f'<svg class="fx" viewBox="0 0 1080 1920"><path id="circ" pathLength="1" d="{d}" fill="none" stroke="{GOLD}" stroke-width="9" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
PILL = lambda i, c, w, y, z=64: f'<div class="t hid" id="{i}" style="top:{y}px"><span class="pill {c}" style="font-size:{z}px">{w}</span></div>'
SAW = '<span style="font-family:AR">ﷺ</span>'
ASK = f"""<div class="t hid" id="e1" style="top:215px;font-size:100px">This week,<br>was your camel</div><div class="t" style="top:465px"><span class="pill pt hid" id="v1" style="font-size:92px">Tied</span> <span class="pill pr hid" id="v2" style="font-size:92px">Loose</span></div><div class="t hid" id="cm" style="top:665px;font-size:72px">Comment one word <span class="w" id="hand">👇</span></div>""" if TIED else f"""<div class="t hid" id="e1" style="top:200px;font-size:92px">What have you<br>asked Allah for…</div><div class="t g hid" id="e2" style="top:415px;font-size:84px">but STILL haven’t started?</div><div class="t" style="top:545px"><span class="pill pt hid" id="x0">Exam?</span><span class="pill pt hid" id="x1">Job?</span><span class="pill pt hid" id="x2">Marriage?</span></div><div class="t hid" id="cm" style="top:705px;font-size:64px">Tell me in one word 👇</div>"""
CARD = lambda i, a, w, m, y: f'<div class="hid" id="{i}" style="position:absolute;left:70px;top:{y}px;width:940px;height:280px;border-radius:44px;background:linear-gradient(160deg,#fffaec,#f0e1be);color:{INK};box-shadow:0 26px 60px rgba(0,0,0,.5);display:flex;align-items:center;justify-content:space-around;text-align:center"><div><div class="ar" style="font-size:112px;line-height:1.4;height:158px">{a}</div><div style="font-size:50px">{w}</div></div><div style="font-size:58px;line-height:1.15">{m}</div></div>'
body = f"""<div class="fx" id="vig"></div><div class="fx" id="sunf" style="opacity:0;background:radial-gradient(circle at 60% 55%,#fff1c9,#ffb14a 45%,transparent 80%)"></div>
<div id="logo"><div>ر<em></em></div><b>رَفِيق</b></div>
<div class="sc" id="s1">{''.join(f'<div class="ring" id="ring{i}"></div>' for i in range(3))}{''.join(f'<div class="sp" id="sp{i}"></div>' for i in range(26))}
{BIG("NEVER", 290, 225)}<div class="t" style="top:545px;font-size:112px">{h(0,"confuse")}<br>{h(1,"tawakkul")}</div><div class="t" style="top:805px;font-size:96px">{h(2,"with")} {h(3,"THIS")} {h(4,"word")}</div>{CIRC("M 425 855 C 432 795 620 785 641 850 C 654 918 441 928 416 866 C 407 825 492 795 588 802")}</div>
<div class="sc" id="sk"><div class="t" style="top:235px;font-size:120px"><span class="w hid" id="k1">BOTH look like</span><br><span class="w hid" id="k3">trusting Allah</span></div></div>
<div class="sc" id="sl"><div class="t" style="top:235px;font-size:120px"><span class="w g hid" id="l1" style="font-size:150px">Only ONE is</span></div></div>
<div class="sc" id="sq">{PILL("q1", "pc", "Do I tie my camel?", 250, 78)}{PILL("q2", "pt", "Or leave it, and trust Allah?", 425, 66)}</div>
<div class="sc" id="sask2"><div class="t hid" id="q3" style="top:215px;font-size:88px">A man asked</div><div class="t hid g" id="q4" style="top:318px;font-size:112px">the Prophet {SAW}</div></div>
<div class="sc" id="sn"><div id="wrA" class="sc"><div class="t hid" id="w1t" style="top:225px;font-size:84px">If you really trust Allah</div><div class="t hid" id="w2t" style="top:330px;font-size:116px">you <span class="g">let go</span></div><div class="t hid" id="w3t" style="top:480px;font-size:130px">right?</div></div><div class="t rd hid" id="no" style="top:215px;font-size:400px;line-height:1;text-shadow:0 12px 0 #5e140a,0 24px 60px rgba(0,0,0,.7)">NO!</div></div>
<div class="sc" id="s6"><div class="t ar" style="top:170px;font-size:168px;line-height:1.6"><span class="w hid" id="a1">اِعْقِلْها</span> <span class="w g hid" id="a2">وَتَوَكَّلْ</span></div><div class="t" style="top:470px;font-size:120px"><span class="w hid" id="a1e">Tie it.</span> <span class="w g hid" id="a2e" style="font-size:150px">AND</span> <span class="w hid" id="a2t">trust.</span></div><div class="t hid" id="src2" style="top:650px;font-size:40px">The Prophet {SAW} · al-Tirmidhi 2517</div></div>
<div class="sc" id="s3"><div class="t ar hid" id="tw" style="top:150px;font-size:250px;line-height:1.55">تَوَ<span class="g">كُّ</span>ل</div><div class="t hid" id="twl" style="top:530px;font-size:92px">tawa<span class="g w" id="kk">kk</span>ul</div>
 <div class="t" style="top:660px"><span class="pill pc hid" id="p0" style="font-size:50px;padding:16px 26px 18px">Revise for the exam</span> <span class="pill pc hid" id="p1" style="font-size:50px;padding:16px 26px 18px">Apply for the job</span></div>{PILL("p3", "pt", "THEN leave the result to Allah", 790, 58)}</div>
<div class="sc" id="s9"><div class="t hid" id="g1" style="top:225px;font-size:84px">What do you call it</div><div class="t hid" id="g2" style="top:325px;font-size:80px;white-space:nowrap">when you <span class="rd w">DROP</span> the rope</div><div class="t" style="top:440px;font-size:92px"><span class="w hid" id="g3">and call it</span> <span class="w g hid" id="g4">“trust”?</span></div></div>
<div class="sc" id="s4"><div class="t hid" id="tl" style="top:150px"><div class="ar" style="font-size:250px;line-height:1.55">تَو<span class="rd w" id="alif" style="transform-origin:50% 72%">ا</span>كُل</div></div><div class="t hid" id="tll" style="top:530px;font-size:92px"><span class="w l">taw</span><span class="w rd" id="aa">aa</span><span class="w r">kul</span></div><div class="t hid" id="str" style="top:665px;font-size:64px">two small sounds change</div><div class="t hid" id="gone" style="top:655px;font-size:84px">and the camel’s <span class="rd">gone</span></div></div>
<div class="sc" id="cmp">{CARD("c1", "تَوَ<span style='color:#2E7263'>كُّ</span>ل", "tawakkul", "Do your part,<br>then trust Allah", 190)}{CARD("c2", "تَو<span style='color:#B4322A'>ا</span>كُل", "tawaakul", "Do nothing,<br>call it trust", 505)}</div>
<div class="sc" id="s7">{ASK}</div>
<div class="fx" id="flash" style="opacity:0;background:#fff3d6"></div>"""
def page(p):
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None, args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.on("pageerror", lambda e: print("PAGE ERROR", e)); pg.goto("file://" + os.path.join(OUT, "text.html")); pg.evaluate("document.fonts.ready.then(()=>frame(0))"); pg.wait_for_timeout(400); return b, pg
GRADE = "scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0,noise=alls=5:allf=t"           # up to full size, a touch sharper, a little film grain
def words(a):
    from playwright.sync_api import sync_playwright
    d = os.path.join(OUT, "text"); os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b, pg = page(p)
        for f in range(*a): pg.evaluate(f"frame({f / FPS:.5f})"); pg.screenshot(path=os.path.join(d, f"t{f:05d}.png"), omit_background=True)
        b.close()
if __name__ == "__main__" and "--join" in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    D = "--draft" in sys.argv; n = round(END * FPS); q = [(i, min(n, i + 60)) for i in range(0, n, 60)]
    with ProcessPoolExecutor(4) as ex: list(ex.map(words, q))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-framerate", str(FPS / 2), "-pattern_type", "glob", "-i", os.path.join(OUT, "draft", "f*.png")] if D else ["-framerate", str(FPS), "-i", os.path.join(OUT, "f%05d.png")]), "-framerate", str(FPS), "-i", os.path.join(OUT, "text", "t%05d.png"), "-i", os.path.join(OUT, "audio.wav"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-frames:v", str(n), "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[sys.argv.index("--join") + 1]], check=True); print("joined", n)
elif __name__ == "__main__":
    gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read()
    open(os.path.join(OUT, "text.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{body}<script>{gs}</script><script>const tl=gsap.timeline({{paused:true}});{"".join(js)}window.frame=t=>{{tl.seek(t,false)}};window.DUR={END};</script>""")
    # the sound: voices, effects, the fountain bed and a little wind, at -16 LUFS
    n = int(END * SR); vo, fx = np.zeros(n + SR * 3, np.float32), np.zeros(n + SR * 3, np.float32)
    for x, t0 in LINES: i = int(t0 * SR); vo[i:i + len(x)] += x
    for f, t0, v, d in snds:
        x = load(f); x = x[:int(d * SR)] if d else x; m = min(len(x), 2400); x = x.copy(); x[-m:] *= np.linspace(1, 0, m); i = int(t0 * SR); j = min(len(fx), i + len(x)); fx[i:j] += x[:j - i] * v * .62
    bed = np.resize(load(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3")), n) * .10 + np.resize(load(os.path.join(ROOT, "brag-quiz/sfx/soft/wind.wav")), n) * .07
    y = vo[:n] + fx[:n] + bed; f = int(.25 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, "audio.wav")], input=y.tobytes(), check=True)
    print("built", END, "s", {k: round(v, 2) for k, v in L.items()}, {k: v if isinstance(v, list) else round(v, 2) for k, v in TM.items()})
