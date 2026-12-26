#!/usr/bin/env python3
"""h15-kahf (#408): the voices, the words over the picture and the sound. Callum tells it; al-Kahf 18:10 is recited whole by ʿAbd ar-Raḥmān as-Sudais
(everyayah.com), uncut and with nothing under it. The words sit round the middle of the screen (owner, 26 Dec 2026, #407).
Two versions: HOOK=a "The Prophet ﷺ left us TEN ayat… Which ten?", HOOK=b (the owner's) "Are you prepared to FIGHT the Dajjal?".
  HOOK=a python3 film_text.py            → out/times-a.json, text-a.html, audio-a.wav
  HOOK=a python3 film_text.py --join out.mp4 [--draft]   lays the words over film.py's frames"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); FPS, SR = 24, 48000
V = os.path.join(ROOT, "brag-quiz/voice/kahf3d"); CREAM, GOLD, INK, RED = "#FFF6E2", "#F4C04E", "#14232A", "#F0553C"
MID = 850                                                                             # the middle of every block of words, of 1920
def load(f, *af): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *(["-af", ",".join(af)] if af else []), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 5).astype(np.float32).tobytes(), capture_output=True).stderr.decode())[-1])
# line: gap before it, file, tempo (recitation is never sped up), longest pause kept inside it
VER = os.environ.get("HOOK", "a"); assert VER in "ab"
ORDER = [*([("h1", .03, "h1", 1.32, .06)] if VER == "a" else [("f1", .03, "f1", 1.18, .06), ("f2", .14, "f2", 1.36, .06)]), ("s1", .20, "s1", 1.26, .08), ("s2", .20, "s2", 1.32, .08), ("s3", .24, "s3", 1.32, .08), ("p1", .20, "p1", 1.24, .10), ("s4", .20, "s4", 1.30, .10), ("r1", .28, "r1", 1.26, .10), ("q1", .34, "q18010", 1, 9), ("k1", .32, "k1", 1.24, .10),
         ("w", .16, "w2", 1, 9), ("k3", .16, "k1", 1.20, .10), ("k2", .22, "k2", 1.30, .08), ("e1", .24, "e1", 1.28, .08)]
CUT = {"k1": (0, 1.95), "k3": (3.60, 99)}                                             # Callum's "Al-KAHF" goes: Rafiq's voice says the Arabic
DROP = {}
LOUD = {"h1": (("ten", 0, 4),), "f1": (("fight", 0, 4),), "f2": (("away", 0, 2.5),), "s1": (("rain", 0, 2.5),), "s4": (("dust", 0, 2.5),)}
QW = {"q1": [.0, .42, .76, 1.46, 1.78, 2.42, 3.38, 4.20, 5.06, 5.34, 6.18, 7.26, 8.00, 8.64, 9.02, 9.86], "w": [.0]}
def tight(x, keep):
    q = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")) < 10 ** (-33 / 20); o, cuts, i, n = [], [], 0, len(x); ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0]))
    for a, b in zip(ed[::2], ed[1::2]):
        if a > 0 and b < n and b - a > (keep + .04) * SR: h = int(keep * SR / 2); o.append(x[i:a + h]); cuts.append((a + h, b - h)); i = b - h
    o.append(x[i:]); f = 96
    for y in o[:-1]: y[-f:] *= np.linspace(1, 0, f)
    for y in o[1:]: y[:f] *= np.linspace(0, 1, f)
    return np.concatenate(o), cuts
LINES, L, W, E, t = [], {}, {}, {}, 0.0
for n, gap, src, tempo, keep in ORDER:
    f = os.path.join(V, src); x = load(f + ".mp3", *([f"atempo={tempo}"] if tempo != 1 else [])); WD = [(str(i), s, s + .3) for i, s in enumerate(QW[n])] if n in QW else json.load(open(f + ".words.json"))
    if n in CUT: c0, c1 = CUT[n]; x = x[int(c0 / tempo * SR):int(c1 / tempo * SR)]; WD = [(w, s - c0, e - c0) for w, s, e in WD if c0 <= s < c1]
    if n in DROP: k, a, k2, b = DROP[n]; at_ = lambda w, i: [s for q, s, e in WD if re.sub(r"\W", "", q.lower()) == w][i]; k0, k1 = max(0, at_(k, a) - .06), at_(k2, b) - .06; x = np.r_[x[:int(k0 / tempo * SR)], x[int(k1 / tempo * SR):]]; WD = [(w, s - (k1 - k0) * (s >= k1), e - (k1 - k0) * (s >= k1)) for w, s, e in WD if not k0 <= s < k1]
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.where(e > 10 ** (-38 / 20))[0]; a, b = max(0, on[0] - int(.02 * SR)), min(len(x), on[-1] + int(.08 * SR)); x, cuts = tight(x[a:b].copy(), keep); f = int(.012 * SR) if n[0] != "q" else int(.004 * SR); rm = lambda s: max(0, s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u))
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** (((-16.5 if n[0] == "q" else -17) - lufs(x)) / 20); 
    for w, i, db in LOUD.get(n, ()): u, v = [(max(0, rm(max(0, s / tempo - a / SR)) - .05), rm(en / tempo - a / SR) + .10) for q, s, en in WD if re.sub(r"\W", "", q.lower()).startswith(w)][i]; g_ = np.interp(np.arange(len(x)) / SR, [u, u + .06, v - .06, v], [0, db, db, 0]); x *= 10 ** (g_ / 20)
    x = x.astype(np.float32); t = np.ceil((t + gap) * FPS - 1e-6) / FPS; L[n] = round(t, 3); W[n] = [(w, float(rm(max(0, s / tempo - a / SR))), float(rm(en / tempo - a / SR))) for w, s, en in WD]; LINES.append((n, x, t)); t += len(x) / SR; E[n] = round(t, 3)
END = np.ceil((t + .8) * FPS) / FPS; snap = lambda v: round(round(v * FPS) / FPS, 4)
def at(k, key, nth=0): h = [s for w, s, e in W[k] if re.sub(r"[^a-z'0-9]", "", w.lower()).startswith(key)]; assert h, (k, key, W[k]); return round(L[k] + h[nth], 3)
SHOTS = [*([("hook", 0)] if VER == "a" else [("fight", 0), ("left", at("f2", "and") - .10)]), ("rain", L["s1"] - .12), ("green", L["s2"] - .12), ("gold", at("s2", "treasure") - .14), ("lord", at("s2", "and", 1) - .12), ("ask", L["s3"] - .14), ("mind", L["p1"] - .12), ("deco", L["s4"] - .12), ("dust", at("s4", "and") - .12), ("young", L["r1"] - .16), ("dua", L["q1"] - .18), ("kahf", L["k1"] - .14), ("ten", L["k2"] - .12), ("end", L["e1"] - .12)]
SHOTS = [[k, snap(v)] for k, v in SHOTS]; ST = dict(map(tuple, SHOTS)); AT = dict(**(dict(ten=at("h1", "ten"), which=at("h1", "which")) if VER == "a" else dict(fight=at("f1", "fight"), away=at("f2", "away") - .15, tenb=at("f2", "ten") - .10)), rain=at("s1", "rain") - .05, grow=at("s2", "grow") - .10, palm=at("s2", "green") - .25, lord=at("s2", "lord") - .10, first=at("s3", "first") - .05, mind=at("p1", "mind"), dust=at("s4", "dust") - .10, cave=at("k3", "cave") - .05, count=at("k2", "first") - .05)
json.dump({"shots": SHOTS, "end": END, "at": AT}, open(os.path.join(OUT, f"times-{VER}.json"), "w"))
# ---- the words: scene, from, to, rows of (html, size, class, when, how)
SAW = '<span class="aw" style="font-size:1.05em;vertical-align:-.04em">ﷺ</span>'
Q10 = ["إِذْ", "أَوَى", "ٱلْفِتْيَةُ", "إِلَى", "ٱلْكَهْفِ", "فَقَالُوا۟", "رَبَّنَآ", "ءَاتِنَا", "مِن", "لَّدُنكَ", "رَحْمَةً", "وَهَيِّئْ", "لَنَا", "مِنْ", "أَمْرِنَا", "رَشَدًا"]; q = lambda a, b, z: (Q10[a:b], z, "q", [str(i) for i in range(a, b)], "q1"); SRC = lambda w, t: (w, 42, "src", t, "")
HOOKS = {"a": lambda: [("0", 0, at("h1", "which") - .05, [(f"The Prophet {SAW} left us", 82, "", None, ""), ("TEN AYAT", 206, "g", at("h1", "ten"), "slam"), ("against the Dajjal", 104, "", at("h1", "against"), "pulse")]),
 ("1", at("h1", "which") - .05, ST["rain"], [("WHICH", 190, "", at("h1", "which"), "pop"), ("TEN?", 270, "g", at("h1", "ten", 1), "pop")])],
 "b": lambda: [("0", 0, L["f2"] - .06, [("Are you prepared", 104, "", None, ""), ("to FIGHT", 230, "rd", at("f1", "fight"), "slam"), ("the Dajjal?", 130, "", at("f1", "dajjal"), "pulse")]),
 ("0b", L["f2"] - .06, at("f2", "and") - .06, [(f"The Prophet {SAW} said:", 88, "", L["f2"], ""), ("stay AWAY", 178, "g", at("f2", "stay"), "slam"), ("from him", 116, "", at("f2", "from"), ""), SRC("Abu Dawud 4319", at("f2", "stay"))]),
 ("1", at("f2", "and") - .06, ST["rain"], [("And he left us", 100, "", at("f2", "and"), ""), ("TEN AYAT", 206, "g", at("f2", "ten"), "pop")])]}
SC = [*HOOKS[VER](),
 ("2", ST["rain"], at("s1", "and") - .06, [("The Dajjal will", 100, "", L["s1"], ""), ("tell the sky to", 100, "", at("s1", "tell"), ""), ("RAIN", 260, "g", at("s1", "rain"), "slam")]),
 ("3", at("s1", "and") - .06, ST["green"], [("…and it WILL", 160, "", at("s1", "and"), "pop"), SRC("Sahih Muslim 2937", at("s1", "and"))]),
 ("4", ST["green"], at("s2", "and") - .06, [("He’ll tell the earth", 100, "", L["s2"], ""), ("to GROW", 200, "g", at("s2", "grow"), "pop")]),
 ("5", at("s2", "and") - .06, ST["gold"], [("and it turns", 100, "", at("s2", "and"), ""), ("GREEN", 240, "gr", at("s2", "green"), "slam")]),
 ("6", ST["gold"], ST["lord"], [("TREASURE", 200, "g", at("s2", "treasure"), "pop"), ("will FOLLOW him", 116, "", at("s2", "follow"), ""), SRC("Sahih Muslim 2937", at("s2", "treasure"))]),
 ("7", ST["lord"], ST["ask"], [("And he’ll say…", 104, "", at("s2", "and", 1), ""), ("“I’m your LORD”", 128, "rd", at("s2", "lord") - .25, "slam")]),
 ("8", ST["ask"], at("s3", "scholars") - .06, [("So how do", 100, "", L["s3"], ""), ("TEN AYAT", 190, "g", at("s3", "ten"), "pop"), ("protect you?", 120, "", at("s3", "protect"), "")]),
 ("9", at("s3", "scholars") - .06, ST["mind"], [("Scholars say: they", 92, "", at("s3", "scholars"), ""), ("show you the TRUTH", 100, "", at("s3", "show"), ""), ("FIRST", 220, "g", at("s3", "first"), "pop"), SRC("al-Nawawi on Sahih Muslim 809", at("s3", "scholars"))]),
 ("9b", ST["mind"], at("p1", "make") - .06, [("Who came to", 104, "", L["p1"], ""), ("your MIND", 200, "g", at("p1", "mind") - .15, "pop"), ("just now?", 120, "", at("p1", "just"), "")]),
 ("9c", at("p1", "make") - .06, ST["deco"], [("Make sure", 104, "", at("p1", "make"), ""), ("THEY KNOW", 166, "g", at("p1", "they"), "pop"), ("these ten too", 112, "", at("p1", "these"), ""), ('<span class="w" id="send">Send it to them <span id="plane">➤</span></span>', 60, "", at("p1", "ten"), "")]),
 ("10", ST["deco"], at("s4", "test") - .30, [("All of this?", 116, "", L["s4"], ""), ("Just DECORATION", 124, "g", at("s4", "just"), "pop"), SRC("Al-Kahf 18:7", at("s4", "just"))]),
 ("11", at("s4", "test") - .30, ST["dust"], [("A TEST", 240, "g", at("s4", "test") - .10, "pop"), SRC("Al-Kahf 18:7", at("s4", "test") - .10)]),
 ("12", ST["dust"], ST["young"], [("And one day, Allah", 100, "", at("s4", "and"), ""), ("turns it all to", 100, "", at("s4", "turns"), ""), ("DUST", 270, "rd", at("s4", "dust"), "slam"), SRC("Al-Kahf 18:8", at("s4", "dust"))]),
 ("13", ST["young"], at("r1", "it") - .06, [("But", 110, "", L["r1"], ""), ("WHICH TEN?", 164, "g", at("r1", "which"), "slam")]),
 ("14", at("r1", "it") - .06, ST["dua"], [("It starts with", 92, "", at("r1", "it"), ""), ("a few YOUNG MEN", 114, "g", at("r1", "young") - .3, "pop"), ("running to save", 92, "", at("r1", "running"), ""), ("their FAITH", 130, "", at("r1", "faith") - .2, "")]),
 ("15", ST["dua"], at("q1", "6") - .06, [q(0, 6, 92), SRC("Al-Kahf 18:10", L["q1"]), ("The young men took shelter", 76, "", at("q1", "1"), ""), ("in the cave, and said:", 84, "", at("q1", "5"), "")]),
 ("16", at("q1", "6") - .06, at("q1", "11") - .06, [q(6, 11, 112), SRC("Al-Kahf 18:10", 0), ("“Our Lord, give us", 100, "", at("q1", "6"), ""), ("MERCY from You", 116, "g", at("q1", "9"), "")]),
 ("17", at("q1", "11") - .06, ST["kahf"], [q(11, 16, 112), SRC("Al-Kahf 18:10", 0), ("and guide us rightly", 100, "", at("q1", "11"), ""), ("in our affair.”", 100, "", at("q1", "13"), "")]),
 ("18", ST["kahf"], L["w"] - .10, [("Did you hear", 116, "", L["k1"], ""), ("THE ANSWER?", 142, "g", at("k1", "answer") - .15, "pop")]),
 ("19", L["w"] - .10, ST["ten"], [("ٱلْكَهْف", 270, "ar g", L["w"] - .04, "slam"), ("al-kahf", 100, "", L["w"] + .1, ""), ("THE CAVE", 180, "", at("k3", "cave") - .12, "pop")]),
 ("20", ST["ten"], at("k2", "of") - .06, [("Memorise the", 100, "", L["k2"], ""), ('FIRST <span id="num">1</span>', 220, "g", at("k2", "first"), "pop"), ("ayat", 130, "", at("k2", "ten") + .1, "")]),
 ("21", at("k2", "of") - .06, ST["end"], [("of Surat al-KAHF", 124, "g", at("k2", "of"), "pop"), ("and you’ll be protected", 88, "", at("k2", "and"), ""), SRC("Sahih Muslim 809", at("k2", "of"))]),
 ("22", ST["end"], END + 1, [("How many do you", 104, "", L["e1"], ""), ("know ALREADY?", 126, "g", at("e1", "know"), "pop"), ('Comment 0 to 10 <span class="w" id="hand">👇</span>', 100, "", at("e1", "comment"), "")])]
js, snds, body = [], [], []; T = js.append
def snd(f, t, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t), v, d))
def IN(s, t, y=30, d=.36): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{max(0, t - .06):.3f});')
def POP(s, t): T(f'tl.fromTo("{s}",{{opacity:0,scale:.62}},{{opacity:1,scale:1,duration:.40,ease:"back.out(1.6)"}},{max(0, t - .05):.3f});')
def SLAM(s, t, first=False):
    if first: T(f'tl.fromTo("{s}",{{scale:1.10}},{{scale:1,duration:.16,ease:"power3.in"}},{t - .12:.3f});tl.fromTo("{s}",{{scaleY:.84,scaleX:1.10}},{{scaleY:1,scaleX:1,duration:.5,ease:"elastic.out(1,.45)",immediateRender:false}},{t + .04:.3f});')
    else: T(f'tl.fromTo("{s}",{{opacity:0,scale:1.9}},{{opacity:1,scale:1,duration:.18,ease:"power3.in"}},{t - .08:.3f});tl.fromTo("{s}",{{scaleY:.88,scaleX:1.07}},{{scaleY:1,scaleX:1,duration:.45,ease:"elastic.out(1,.5)",immediateRender:false}},{t + .10:.3f});')
    T(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.30,duration:.04,ease:"power2.out",immediateRender:false}},{t + .08:.3f});tl.to("#flash",{{opacity:0,duration:.35,ease:"power2.out"}},{t + .12:.3f});'); snd("soft/impact.wav", t + .06, .50, 1.5)
for k, a, b, rows in SC:
    LH = lambda c: 1.98 if "q" in c.split() else 1.42 if "ar" in c else 1.08; GAP = lambda c: 0 if "ar" in c or "q" in c.split() else 26 if c == "src" else 8; y = MID - sum(z * LH(c) + GAP(c) for w, z, c, tt, how in rows) / 2; h = ""; first = k == "0"
    for q, (w, z, c, tt, how) in enumerate(rows):
        i = f"r{k}_{q}"; src = c == "src"; lh = LH(c); hid = "" if first else " hid"
        if isinstance(w, list):
            h += f'<div class="t {c}" style="top:{y:.0f}px;font-size:{z}px;line-height:{lh}">' + " ".join(f'<span class="w hid" id="{i}_{j}">{x}</span>' for j, x in enumerate(w)) + "</div>"
            for j, u in enumerate(tt):
                v = at(how, u); IN(f"#{i}_{j}", v, 22, .30); T(f'tl.fromTo("#{i}_{j}",{{color:"{CREAM}"}},{{color:"{GOLD}",duration:.14,ease:"power2.out",immediateRender:false}},{v:.3f});')
                if j + 1 < len(tt): T(f'tl.to("#{i}_{j}",{{color:"{CREAM}",duration:.22,ease:"power2.inOut"}},{at(how, tt[j + 1]):.3f});')
        else:
            h += f'<div class="t {c}{hid}" id="{i}" style="top:{y + (12 if src else 0):.0f}px;font-size:{z}px;line-height:{lh}">{w}</div>'
            if how == "slam": SLAM("#" + i, tt, first)
            elif how == "pop": POP("#" + i, tt); k not in ("15", "16", "17") and snd("soft/thump.wav", tt, .28)
            elif how == "pulse": T(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.06,duration:.16,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{tt:.3f});')
            elif src and not tt: T(f'tl.set("#{i}",{{opacity:1}},{a:.3f});')
            elif not first: IN("#" + i, tt)
        y += z * lh + GAP(c)
    body.append(f'<div class="sc" id="s{k}">{h}</div>')
    if k != "22": T(f'tl.to("#s{k}",{{opacity:0,y:-46,duration:.14,ease:"power2.in"}},{b - .14:.3f});')
body.append('<div class="t hid" id="guess" style="top:470px;font-size:68px;line-height:1.2">Comment your guess <span class="w" id="gh">👇</span></div>')      # the reason to comment, over the whole rehook
g0 = at("r1", "ten") + .25; IN("#guess", g0); T(f'tl.fromTo("#gh",{{y:0}},{{y:14,duration:.28,ease:"power1.inOut",yoyo:true,repeat:7,immediateRender:false}},{g0 + .35:.3f});tl.to("#guess",{{opacity:0,y:-46,duration:.14,ease:"power2.in"}},{ST["dua"] - .14:.3f});')
T(f'tl.fromTo("#plane",{{x:0}},{{x:18,duration:.30,ease:"power1.inOut",yoyo:true,repeat:3,immediateRender:false}},{at("p1", "ten") + .3:.3f});')
T(f'tl.fromTo("#hand",{{y:0}},{{y:16,duration:.28,ease:"power1.inOut",yoyo:true,repeat:3,immediateRender:false}},{at("e1", "comment") + .3:.3f});')
# ---- the sound of the pictures; none of it under the recitation
for k, v in SHOTS[1:]:
    if k not in ("dua",): snd("soft/whoosh.wav", v - .14, .30)
T('const num=document.getElementById("num");' + "".join(f'tl.set(num,{{textContent:"{i + 1}"}},{AT["count"] + .16 * i:.3f});' for i in range(10)))
for i in range(10): snd("ref/click.wav", AT["count"] + .16 * i, .5)
if VER == "a":
    for i in range(5): snd("soft/tick-lo.wav", AT["which"] + .10 + .09 * i, .45)
else:
    snd("soft/rumble.wav", 0, .7); snd("soft/crack.wav", 0, .4); snd("soft/crack.wav", AT["fight"], .6)
    for i in range(10): snd("ref/click.wav", AT["tenb"] + .07 * i, .3)
snd("soft/rumble.wav", AT["rain"] - .05, .7); snd("soft/crack.wav", AT["rain"], .35); snd("soft/shimmer.wav", AT["palm"], .4, 1.6); snd("soft/shimmer.wav", ST["gold"] + .1, .5, 1.6); snd("soft/rumble.wav", AT["lord"], .7); snd("soft/drone.wav", ST["ask"], .30, max(.5, ST["deco"] - ST["ask"])); snd("soft/crack.wav", AT["dust"], .5); snd("soft/rumble.wav", AT["dust"], .8); snd("soft/duster.wav", AT["dust"] + .1, .5); snd("soft/shimmer.wav", AT["cave"], .45, 1.6)
RN = (AT["rain"], AT["palm"] + .5)                                                    # the rain, heard while it falls
F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}@font-face{{font-family:QU;src:url("{F('brag-quiz/fonts/amiri-quran-arabic-400-normal.woff2')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR,"Noto Sans",sans-serif;color:{CREAM}}}.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,8,14,.5) 100%),radial-gradient(ellipse 78% 24% at 50% 44%,rgba(4,12,20,.46),rgba(4,12,20,.26) 60%,transparent 100%),linear-gradient(rgba(4,12,20,.40),transparent 22%,transparent 80%,rgba(6,9,12,.45))}}
.t{{position:absolute;left:30px;right:30px;text-align:center;white-space:nowrap;text-shadow:0 5px 0 rgba(4,14,18,.5),0 8px 34px rgba(0,0,0,.75)}}.ar{{font-family:AR;direction:rtl}}.q{{font-family:QU;direction:rtl}}.w{{display:inline-block}}.hid{{opacity:0}}.g{{color:{GOLD}}}.rd{{color:{RED}}}.gr{{color:#7FD36B}}.src{{opacity:.9;font-family:"Noto Sans",FR,sans-serif;font-weight:700}}.src.hid{{opacity:0}}
.aw{{font-family:AR;font-size:.56em;vertical-align:.12em}}.card{{display:inline-block;padding:0 38px 12px;margin:0 6px;border-radius:40px;background:linear-gradient(160deg,#fffaec,#f0e1be);color:{INK};text-shadow:none;box-shadow:0 18px 44px rgba(0,0,0,.45);line-height:1.5}}.card b{{color:#C07A12}}
#logo{{position:absolute;top:158px;left:0;right:0;display:flex;justify-content:center;gap:14px;align-items:center;direction:ltr}}#logo div{{position:relative;width:58px;height:58px;border-radius:16px;background:{CREAM};color:{INK};font:38px/50px AR;text-align:center}}#logo em{{position:absolute;right:9px;top:8px;width:9px;height:9px;border-radius:50%;background:#B4322A}}#logo b{{font:44px/58px AR;text-shadow:0 2px 12px rgba(0,0,0,.6)}}"""
html = f"""<div class="fx" id="vig"></div><div id="logo"><div>ر<em></em></div><b>رَفِيق</b></div>{''.join(body)}<div class="fx" id="flash" style="opacity:0;background:#fff3d6"></div>"""
GRADE = "scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0,noise=alls=5:allf=t"
def words(a):
    from playwright.sync_api import sync_playwright
    d = os.path.join(OUT, "text-" + VER); os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.on("pageerror", lambda e: print("PAGE ERROR", e)); pg.goto("file://" + os.path.join(OUT, f"text-{VER}.html")); pg.evaluate("document.fonts.ready.then(()=>frame(0))"); pg.wait_for_timeout(400)
        for t in pg.evaluate("[...document.querySelectorAll('.t')].filter(e=>e.scrollWidth>1020||[...e.childNodes].length&&(()=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width>1040*1.62})()).map(e=>e.textContent)") if a[0] == 0 else []: print("TOO WIDE", t)
        for f in range(*a): pg.evaluate(f"frame({f / FPS:.5f})"); pg.screenshot(path=os.path.join(d, f"t{f:05d}.png"), omit_background=True)
        b.close()
def sound():
    n = int(END * SR); vo, fx, quiet = np.zeros(n + 3 * SR, np.float32), np.zeros(n + 3 * SR, np.float32), np.ones(n + 3 * SR, np.float32)
    for k, x, t0 in LINES:
        i = int(t0 * SR); vo[i:i + len(x)] += x
        if k[0] == "q": quiet[max(0, i - int(.05 * SR)):i + len(x)] = 0
    m = int(.12 * SR); quiet = np.convolve(quiet, np.ones(m) / m, "same").astype(np.float32)
    for f, t0, v, d in snds: x = load(f); x = x[:int(d * SR)] if d else x; m = min(len(x), 2400); x[-m:] *= np.linspace(1, 0, m); i = int(t0 * SR); j = min(len(fx), i + len(x)); fx[i:j] += x[:j - i] * v * .55
    rn = np.random.default_rng(1).normal(0, 1, n).astype(np.float32); rn = (rn - np.convolve(rn, np.ones(24) / 24, "same")) * np.interp(np.arange(n) / SR, [RN[0], RN[0] + .25, RN[1] - .5, RN[1]], [0, .016, .016, 0]).astype(np.float32); bed = rn.astype(np.float32) + np.resize(load(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3")), n) * .05 + np.resize(load(os.path.join(ROOT, "brag-quiz/sfx/soft/wind.wav")), n) * .11; y = vo[:n] + fx[:n] * quiet[:n] + bed * quiet[:n]; f = int(.3 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, f"audio-{VER}.wav")], input=y.astype(np.float32).tobytes(), check=True)
if __name__ == "__main__" and "--join" in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    D = "--draft" in sys.argv; n = round(END * FPS); Q = os.path.join(OUT, "seq-" + VER); subprocess.run(["rm", "-rf", Q]); os.makedirs(Q)
    for f in range(n):                                                                 # the shots' frames, laid end to end
        k, s0 = [q for q in SHOTS if f / FPS >= q[1] - 1e-3][-1]; m = f - round(s0 * FPS); p = os.path.join(OUT, "draft" if D else "full", f"{k}-{m - m % 2 if D else m:04d}.png"); assert os.path.exists(p), p; os.symlink(p, os.path.join(Q, f"f{f:05d}.png"))
    with ProcessPoolExecutor(4) as ex: list(ex.map(words, [(i, min(n, i + 60)) for i in range(0, n, 60)]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(Q, "f%05d.png"), "-framerate", str(FPS), "-i", os.path.join(OUT, "text-" + VER, "t%05d.png"), "-i", os.path.join(OUT, f"audio-{VER}.wav"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-frames:v", str(n), "-c:v", "libx264", "-crf", "13" if not D else "20", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[sys.argv.index("--join") + 1]], check=True); print("joined", n)
elif __name__ == "__main__":
    gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read(); open(os.path.join(OUT, f"text-{VER}.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{html}<script>{gs}</script><script>const tl=gsap.timeline({{paused:true}});{"".join(js)}window.frame=t=>{{tl.seek(t,false)}};</script>"""); sound(); print("built", END, SHOTS, AT)
