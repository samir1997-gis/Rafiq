#!/usr/bin/env python3
"""h16-subhan (#410): the voices, the words over the picture and the sound. The owner's whispering voice tells it; the ends of al-Anbiyāʾ 21:33 and 21:87 are
recited by Maher al-Muaiqly (everyayah.com), each from one of his own pauses, with nothing under it. The words sit round the middle of the screen (#407).
  python3 film_text.py            → out/times.json, text.html, audio.wav
  python3 film_text.py --join out.mp4 [--draft]   lays the words over film.py's frames"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); FPS, SR = 24, 48000
V = os.path.join(ROOT, "brag-quiz/voice/subhan"); CREAM, GOLD, INK, RED = "#FFF6E2", "#F4C04E", "#14232A", "#F0553C"
MID = 850                                                                             # the middle of every block of words, of 1920
def load(f, *af): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *(["-af", ",".join(af)] if af else []), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 5).astype(np.float32).tobytes(), capture_output=True).stderr.decode())[-1])
# line: gap before it, file, tempo (recitation is never sped up), longest pause kept inside it
T_ = 1.22                                                                              # a little quicker than he spoke it; a whisper needs its breaths (owner, 26 Dec 2026)
ORDER = [("h1", 0.05, "h1f", T_, 0.28), ("s1p", 0.51, "s1pf", T_, 0.22), ("s1q", 0.42, "s1q", T_, 0.19), ("ws", 0.22, "wsabahaf", 1, 9), ("s1b", 0.3, "s1r", T_, 0.28), ("s2", 0.51, "s2", T_, 0.19), ("q1", 0.38, "q21033", 1, 9), ("s3", 0.38, "s3", T_, 0.19), ("s4", 0.55, "s4", T_, 0.28), ("s5", 0.55, "s5", T_, 0.28),
         ("r1p", 0.64, "r1p", T_, 0.22), ("r1q", 0.38, "r1qf", T_, 0.22), ("r1r", 0.42, "r1rf", T_, 0.28), ("r1s", 0.47, "r1s", T_, 0.19), ("q2", 0.47, "q21087", 1, 9), ("wk", 0.47, "wsubhanaka", 1, 9), ("a1", 0.3, "a1", T_, 0.19), ("a2", 0.55, "a2f", T_, 0.28), ("e1", 0.55, "e1", T_, 0.31), ("e2", 0.42, "e2f", T_, 0.28), ("e3", 0.51, "e3f", T_, 0.34)]
CUT = {}
DROP, LOUD = {}, {}
QW = {"q1": [.05, .60, 1.16, 1.74], "q2": [.05, .56, .78, 1.56, 1.86, 2.90, 3.58, 4.46, 5.96, 7.40, 8.60, 9.78, 10.06], "ws": [.0], "wk": [.0]}
def loud(x): return np.percentile(np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")), 90)
def tight(x, keep):                                                                    # shortens only true silence: a whisper fades far below the voice, so the limit follows the line itself
    q = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")) < loud(x) * 10 ** (-40 / 20); o, cuts, i, n = [], [], 0, len(x); ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0]))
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
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.where(e > loud(x) * 10 ** (-42 / 20))[0]; a, b = max(0, on[0] - int(.04 * SR)), min(len(x), on[-1] + int(.16 * SR)); x, cuts = tight(x[a:b].copy(), keep); f = int(.03 * SR) if n[0] != "q" else int(.004 * SR); rm = lambda s: max(0, s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u))
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** (((-16.5 if n[0] == "q" else -17) - lufs(x)) / 20); 
    for w, i, db in LOUD.get(n, ()): u, v = [(max(0, rm(max(0, s / tempo - a / SR)) - .05), rm(en / tempo - a / SR) + .10) for q, s, en in WD if re.sub(r"\W", "", q.lower()).startswith(w)][i]; g_ = np.interp(np.arange(len(x)) / SR, [u, u + .06, v - .06, v], [0, db, db, 0]); x *= 10 ** (g_ / 20)
    x = x.astype(np.float32); t = np.ceil((t + gap) * FPS - 1e-6) / FPS; L[n] = round(t, 3); W[n] = [(w, float(rm(max(0, s / tempo - a / SR))), float(rm(en / tempo - a / SR))) for w, s, en in WD]; LINES.append((n, x, t)); t += len(x) / SR; E[n] = round(t, 3)
A2N = 0 if [w for w, *_ in W["a2"]][0].lower() != "and" else 1
END = np.ceil((t + .8) * FPS) / FPS; snap = lambda v: round(round(v * FPS) / FPS, 4)
def at(k, key, nth=0): h = [s for w, s, e in W[k] if re.sub(r"[^a-z'0-9]", "", w.lower()).startswith(key)]; assert h, (k, key, W[k]); return round(L[k] + h[nth], 3)
SHOTS = [("hook", 0), ("glory", L["s1p"] - .20), ("swim", L["s1b"] - .15), ("orbit", L["s2"] - .25), ("swimmer", L["s4"] - .28), ("above", L["s5"] - .28), ("whale", L["r1p"] - .35), ("dark", L["r1r"] - .20), ("lift", L["wk"] - .25), ("dawn", L["a2"] - .28), ("beauty", L["e1"] - .28), ("drown", at("e1", "now") - .14), ("end", L["e3"] - .26)]
SHOTS = [[k, snap(v)] for k, v in SHOTS]; ST = dict(map(tuple, SHOTS)); AT = {}
json.dump({"shots": SHOTS, "end": END, "at": AT}, open(os.path.join(OUT, "times.json"), "w"))
# ---- the words: scene, from, to, rows of (html, size, class, when, how)
Q1 = ["كُلٌّ", "فِى", "فَلَكٍ", "يَسْبَحُونَ"]; Q2 = ["فَنَادَىٰ", "فِى", "ٱلظُّلُمَـٰتِ", "أَن", "لَّآ", "إِلَـٰهَ", "إِلَّآ", "أَنتَ", "سُبْحَـٰنَكَ", "إِنِّى", "كُنتُ", "مِنَ", "ٱلظَّـٰلِمِينَ"]; q = lambda Q, k, a, b, z: (Q[a:b], z, "q", [str(i) for i in range(a, b)], k); SRC = lambda w, t: (w, 42, "src", t, "")
SC = [("0", 0, at("h1", "and") - .06, [("I’ve said", 96, "", None, ""), ("سُبْحَانَ ٱللَّه", 210, "ar g", at("h1", "sub"), "pulse"), ("my whole life…", 96, "", at("h1", "my"), "pulse")]),
 ("1", at("h1", "and") - .06, ST["glory"], [("and I only just learned", 80, "", at("h1", "and"), ""), ("what’s HIDDEN", 142, "g", at("h1", "hidden") - .25, "pop"), ("inside it", 110, "", at("h1", "inside"), "")]),
 ("2", ST["glory"], L["s1q"] - .10, [("We translate it as", 90, "", L["s1p"], ""), ("“glory be to Allah”", 104, "", at("s1p", "glory"), "")]),
 ("3", L["s1q"] - .10, ST["swim"], [("But its ROOT", 116, "", L["s1q"], ""), ("س  ب  ح", 230, "ar g", at("s1q", "root"), "pop"), ("سَبَحَ", 150, "ar", L["ws"], "")]),
 ("4", ST["swim"], ST["orbit"], [("is the Arabic for", 92, "", L["s1b"], ""), ("SWIMMING", 190, "g", at("s1b", "swimming"), "pop"), ("floating", 120, "", at("s1b", "floating"), "")]),
 ("5", ST["orbit"], L["q1"] - .10, [("Allah uses it for", 92, "", L["s2"], ""), ("the SUN", 170, "g", at("s2", "sun") - .15, "pop"), ("and the MOON", 130, "", at("s2", "and"), "")]),
 ("6", L["q1"] - .10, ST["swimmer"], [q(Q1, "q1", 0, 4, 120), SRC("Al-Anbiya 21:33", L["q1"]), ("Each one, floating", 92, "", L["s3"], ""), ("in its ORBIT", 130, "g", at("s3", "in"), "pop")]),
 ("7", ST["swimmer"], at("s4", "but") - .06, [("Picture a swimmer", 100, "", L["s4"], ""), ("water all AROUND him", 86, "", at("s4", "water"), "")]),
 ("8", at("s4", "but") - .06, ST["above"], [("but he stays", 104, "", at("s4", "but"), ""), ("ABOVE it", 210, "g", at("s4", "above"), "pop")]),
 ("9", ST["above"], at("s5", "you’re" if False else "you're") - .06, [("So when you say", 96, "", L["s5"], ""), ("سُبْحَانَ ٱللَّه", 200, "ar g", at("s5", "sub"), "pop")]),
 ("10", at("s5", "you're") - .06, at("s5", "above", 1) - .06, [("you’re saying: Allah is", 82, "", at("s5", "you're"), ""), ("ABOVE", 250, "g", at("s5", "above"), "pop"), ("it all", 130, "", at("s5", "it"), "")]),
 ("11", at("s5", "above", 1) - .06, ST["whale"], [("Above every FLAW", 112, "", at("s5", "above", 1), ""), ("every PROBLEM", 134, "g", at("s5", "every", 1), "pop")]),
 ("12", ST["whale"], L["r1q"] - .10, [("Then there’s YUNUS", 104, "", L["r1p"], ""), ('<span style="font-size:1.05em">عليه السلام</span>', 84, "ar", at("r1p", "peace"), "")]),
 ("13", L["r1q"] - .10, ST["dark"], [("Inside the", 104, "", L["r1q"], ""), ("WHALE", 240, "g", at("r1q", "whale"), "pop")]),
 ("14", ST["dark"], L["r1s"] - .10, [("Darkness", 150, "", L["r1r"], ""), ("upon DARKNESS", 124, "", at("r1r", "upon"), "")]),
 ("15", L["r1s"] - .10, L["q2"] - .06, [("And what does", 100, "", L["r1s"], ""), ("he SAY?", 210, "g", at("r1s", "say") - .15, "pop")]),
 ("16", L["q2"] - .06, at("q2", "3") - .06, [q(Q2, "q2", 0, 3, 124), SRC("Al-Anbiya 21:87", L["q2"]), ("He called out in the darkness:", 66, "", L["q2"], "")]),
 ("17", at("q2", "3") - .06, at("q2", "9") - .06, [q(Q2, "q2", 3, 9, 92), SRC("Al-Anbiya 21:87", 0), ("“There is no god but You.", 78, "", at("q2", "4"), ""), ("Glory be to You!", 104, "g", at("q2", "8"), "")]),
 ("18", at("q2", "9") - .06, ST["lift"], [q(Q2, "q2", 9, 13, 112), SRC("Al-Anbiya 21:87", 0), ("I was one of the wrongdoers.”", 70, "", at("q2", "9"), "")]),
 ("19", ST["lift"], ST["dawn"], [("سُبْحَانَكَ", 230, "ar g", L["wk"], "pop"), ("You are ABOVE this", 104, "", L["a1"], "")]),
 ("20", ST["dawn"], at("a2", "and", A2N) - .06, [("So Allah", 130, "", L["a2"], ""), ("ANSWERED him", 134, "g", at("a2", "answered"), "pop"), SRC("Al-Anbiya 21:88", at("a2", "answered"))]),
 ("21", at("a2", "and", A2N) - .06, ST["beauty"], [("And that is how", 92, "", at("a2", "and", A2N), ""), ("We SAVE", 200, "g", at("a2", "we"), "pop"), ("the believers", 112, "", at("a2", "the", -1), ""), SRC("Al-Anbiya 21:88", at("a2", "and", A2N))]),
 ("22", ST["beauty"], ST["drown"], [("I used to say it when I saw", 74, "", L["e1"], ""), ("something BEAUTIFUL", 94, "g", at("e1", "something"), "pop")]),
 ("23", ST["drown"], L["e2"] - .08, [("Now I say it", 104, "", at("e1", "now"), ""), ("when I’m", 100, "", at("e1", "when", 1), ""), ("DROWNING", 186, "rd", at("e1", "drowning"), "pop")]),
 ("24", L["e2"] - .08, at("e2", "when", 1) - .06, [("When the PROBLEM", 104, "", L["e2"], ""), ("feels BIGGER", 146, "rd", at("e2", "feels"), "pop"), ("than me", 116, "", at("e2", "than"), "")]),
 ("25", at("e2", "when", 1) - .06, ST["end"], [("When I can’t see", 104, "", at("e2", "when", 1), ""), ("a way out", 150, "", at("e2", "a", 0), "")]),
 ("26", ST["end"], END + 1, [("He’s ABOVE it", 128, "", L["e3"], ""), ("سُبْحَانَ ٱللَّه", 240, "ar g", at("e3", "sub"), "pop")])]
NOTHUMP = ("17", "18")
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
            elif how == "pop": POP("#" + i, tt); k not in NOTHUMP and snd("soft/thump.wav", tt, .14)
            elif how == "pulse": T(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.06,duration:.16,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{tt:.3f});')
            elif src and not tt: T(f'tl.set("#{i}",{{opacity:1}},{a:.3f});')
            elif not first: IN("#" + i, tt)
        y += z * lh + GAP(c)
    body.append(f'<div class="sc" id="s{k}">{h}</div>')
    if k != "26": T(f'tl.to("#s{k}",{{opacity:0,y:-46,duration:.14,ease:"power2.in"}},{b - .14:.3f});')
body.append('<div class="t hid" id="send" style="top:1015px;font-size:60px;line-height:1.2"><span class="pill">Someone you know is carrying one <span class="w" id="plane">➤</span></span></div>')      # the reason to share, in the middle, while the worries sink (owner, 26 Dec 2026)
g0 = at("s5", "every", 1) + .35; IN("#send", g0); T(f'tl.fromTo("#plane",{{x:0}},{{x:18,duration:.30,ease:"power1.inOut",yoyo:true,repeat:5,immediateRender:false}},{g0 + .3:.3f});tl.to("#send",{{opacity:0,y:-30,duration:.16,ease:"power2.in"}},{ST["whale"] - .16:.3f});')
for i, (w, x, k) in enumerate((("worry", 120, 0), ("fear", 640, .22), ("weakness", 330, .45), ("debt", 760, .7), ("mistakes", 90, .95), ("loss", 560, 1.2))): body.append(f'<div class="sink hid" id="k{i}" style="left:{x}px;top:1130px">{w}</div>'); a_ = at("s5", "above", 1) + k; T(f'tl.fromTo("#k{i}",{{opacity:0}},{{opacity:.8,duration:.3,ease:"power2.out"}},{a_:.3f});tl.fromTo("#k{i}",{{y:0,rotation:{-6 + 3 * i}}},{{y:{520 + 40 * (i % 3)},rotation:{8 - 4 * i},duration:2.6,ease:"power1.in"}},{a_:.3f});tl.to("#k{i}",{{opacity:0,duration:.3,ease:"power2.in"}},{ST["whale"] - .3:.3f});')
# ---- the sound of the pictures; none of it under the recitation
for k, v in SHOTS[1:]:
    if k not in ("dark", "lift"): snd("soft/whoosh.wav", v - .14, .16)
snd("soft/shimmer.wav", ST["orbit"] + .1, .35, 1.6); snd("soft/drone.wav", ST["whale"], .45, max(.5, L["q2"] - ST["whale"] - .1)); snd("soft/rumble.wav", ST["whale"] + .3, .5); snd("soft/shimmer.wav", ST["dawn"], .4, 1.6); snd("soft/rumble.wav", ST["drown"], .8); snd("soft/rumble.wav", at("e2", "bigger") - .3, .9); snd("soft/shimmer.wav", ST["end"], .35, 1.6)
F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}@font-face{{font-family:QU;src:url("{F('brag-quiz/fonts/amiri-quran-arabic-400-normal.woff2')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR,"Noto Sans",sans-serif;color:{CREAM}}}.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,8,14,.5) 100%),radial-gradient(ellipse 78% 24% at 50% 44%,rgba(4,12,20,.46),rgba(4,12,20,.26) 60%,transparent 100%),linear-gradient(rgba(4,12,20,.40),transparent 22%,transparent 80%,rgba(6,9,12,.45))}}
.t{{position:absolute;left:30px;right:30px;text-align:center;white-space:nowrap;text-shadow:0 5px 0 rgba(4,14,18,.5),0 8px 34px rgba(0,0,0,.75)}}.ar{{font-family:AR;direction:rtl}}.q{{font-family:QU;direction:rtl}}.w{{display:inline-block}}.hid{{opacity:0}}.g{{color:{GOLD}}}.rd{{color:{RED}}}.gr{{color:#7FD36B}}.src{{opacity:.9;font-family:"Noto Sans",FR,sans-serif;font-weight:700}}.src.hid{{opacity:0}}
.pill{{display:inline-block;padding:10px 34px 14px;border-radius:60px;background:rgba(8,28,34,.62);border:2px solid rgba(244,192,78,.55)}}.sink{{position:absolute;font-size:62px;color:#DCEFF0;text-shadow:0 4px 20px rgba(0,0,0,.6)}}
.aw{{font-family:AR;font-size:.56em;vertical-align:.12em}}.card{{display:inline-block;padding:0 38px 12px;margin:0 6px;border-radius:40px;background:linear-gradient(160deg,#fffaec,#f0e1be);color:{INK};text-shadow:none;box-shadow:0 18px 44px rgba(0,0,0,.45);line-height:1.5}}.card b{{color:#C07A12}}
#logo{{position:absolute;top:158px;left:0;right:0;display:flex;justify-content:center;gap:14px;align-items:center;direction:ltr}}#logo div{{position:relative;width:58px;height:58px;border-radius:16px;background:{CREAM};color:{INK};font:38px/50px AR;text-align:center}}#logo em{{position:absolute;right:9px;top:8px;width:9px;height:9px;border-radius:50%;background:#B4322A}}#logo b{{font:44px/58px AR;text-shadow:0 2px 12px rgba(0,0,0,.6)}}"""
html = f"""<div class="fx" id="vig"></div><div id="logo"><div>ر<em></em></div><b>رَفِيق</b></div>{''.join(body)}<div class="fx" id="flash" style="opacity:0;background:#fff3d6"></div>"""
GRADE = "scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0,noise=alls=5:allf=t"
def words(a):
    from playwright.sync_api import sync_playwright
    d = os.path.join(OUT, "text"); os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.on("pageerror", lambda e: print("PAGE ERROR", e)); pg.goto("file://" + os.path.join(OUT, "text.html")); pg.evaluate("document.fonts.ready.then(()=>frame(0))"); pg.wait_for_timeout(400)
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
    tt = np.arange(n) / SR; g = np.random.default_rng(1).normal(0, 1, n).astype(np.float32); lo = np.convolve(g, np.ones(90) / 90, "same") * 6; hi = np.convolve(g, np.ones(14) / 14, "same") * 1.6; sw = .5 + .5 * np.sin(2 * np.pi * tt / 5.2 - 1.2); sea, deep_ = np.zeros(n), np.zeros(n)      # waves on the shore; a low rumble under the water
    for (k, a), b in zip(SHOTS, [x[1] for x in SHOTS[1:]] + [END]): w_ = np.interp(tt, [a - .15, a + .15, b - .15, b + .15], [0, 1, 1, 0]); sea += w_ * (k in ("hook", "glory", "swim", "dawn", "beauty", "end")) + 1.7 * w_ * (k == "drown"); deep_ += w_ * (k in ("swimmer", "above", "whale", "dark", "lift"))
    bed = ((lo * (.35 + .65 * sw) + hi * sw ** 2) * .020 * sea + np.convolve(lo, np.ones(260) / 260, "same") * .16 * deep_).astype(np.float32); y = vo[:n] + fx[:n] * quiet[:n] + bed * quiet[:n]; f = int(.3 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, "audio.wav")], input=y.astype(np.float32).tobytes(), check=True)
if __name__ == "__main__" and "--join" in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    D = "--draft" in sys.argv; n = round(END * FPS); Q = os.path.join(OUT, "seq"); subprocess.run(["rm", "-rf", Q]); os.makedirs(Q)
    for f in range(n):                                                                 # the shots' frames, laid end to end
        k, s0 = [q for q in SHOTS if f / FPS >= q[1] - 1e-3][-1]; m = f - round(s0 * FPS); p = os.path.join(OUT, "draft" if D else "full", f"{k}-{m - m % 2 if D else m:04d}.png"); assert os.path.exists(p), p; os.symlink(p, os.path.join(Q, f"f{f:05d}.png"))
    with ProcessPoolExecutor(4) as ex: list(ex.map(words, [(i, min(n, i + 60)) for i in range(0, n, 60)]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(Q, "f%05d.png"), "-framerate", str(FPS), "-i", os.path.join(OUT, "text", "t%05d.png"), "-i", os.path.join(OUT, "audio.wav"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-frames:v", str(n), "-c:v", "libx264", "-crf", "13" if not D else "20", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[sys.argv.index("--join") + 1]], check=True); print("joined", n)
elif __name__ == "__main__":
    gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read(); open(os.path.join(OUT, "text.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{html}<script>{gs}</script><script>const tl=gsap.timeline({{paused:true}});{"".join(js)}window.frame=t=>{{tl.seek(t,false)}};</script>"""); sound(); print("built", END, SHOTS, AT)
