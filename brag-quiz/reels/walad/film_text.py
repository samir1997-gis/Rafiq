#!/usr/bin/env python3
"""h14-walad (#406): the voices, the words over the picture and the sound. Callum tells it; Maryam 19:30 and al-Ikhlāṣ 112:3 are recited by Māhir al-Muʿayqilī
(everyayah.com), uncut and with no effects under them; وَلَد is the app's own recording.
  python3 film_text.py            → out/times.json, text.html, audio.wav
  python3 film_text.py --join out.mp4 [--draft]   lays the words over film.py's frames"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); FPS, SR = 24, 48000
V = os.path.join(ROOT, "brag-quiz/voice/walad"); CREAM, GOLD, INK, RED = "#FFF6E2", "#F4C04E", "#14232A", "#F0553C"
TOP = 236                                                                             # the words start below the bar Instagram lays over the top
def load(f, *af): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *(["-af", ",".join(af)] if af else []), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 5).tobytes(), capture_output=True).stderr.decode())[-1])
# line: gap before it, file, tempo (recitation is never sped up), longest pause kept inside it
ORDER = [("h1", .03, "h1b", 1.30, .10), ("h2", .10, "h2b", 1.33, .09), ("s1", .22, "s1b", 1.32, .12), ("s2", .20, "s2", 1.33, .09), ("s3", .24, "s3", 1.16, .24), ("s4", .26, "s4", 1.28, .12), ("q1", .28, "q19030", 1, 9), ("w0", .26, "w0b", 1.26, .05), ("wd", .30, "walad", 1, 9),
         ("a1", .75, "a1", 1.32, .12), ("m1", .34, "m1b", 1.24, .08), ("m3", .22, "m3b", 1.32, .05), ("q2", .20, "q112003", 1, 9), ("m2", .22, "m2b", 1.12, .05), ("e1", .60, "e1b", 1.28, .13), ("e2", .26, "e2b", 1.24, .10)]
DROP = {"s2": ("she", 1, "she", 2)}                                                   # "She doesn't say a word" goes, from the 2nd "she" up to the 3rd
LOUD = {"h1": (("love", 0, 4.5),), "s3": (("speak", 0, 2.5),), "a1": (("down", 0, 3),)}                 # the shouted word, and two that land hard (dB)
QW = {"q1": [.02, .28, 1.04, 1.66, 2.12, 3.20, 3.96, 4.94], "q2": [.05, .16, .70, 1.10], "wd": [.05]}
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
    if n in DROP: k, a, k2, b = DROP[n]; at_ = lambda w, i: [s for q, s, e in WD if re.sub(r"\W", "", q.lower()) == w][i]; k0, k1 = max(0, at_(k, a) - .06), at_(k2, b) - .06; x = np.r_[x[:int(k0 / tempo * SR)], x[int(k1 / tempo * SR):]]; WD = [(w, s - (k1 - k0) * (s >= k1), e - (k1 - k0) * (s >= k1)) for w, s, e in WD if not k0 <= s < k1]
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.where(e > 10 ** (-38 / 20))[0]; a, b = max(0, on[0] - int(.02 * SR)), min(len(x), on[-1] + int(.08 * SR)); x, cuts = tight(x[a:b].copy(), keep); f = int(.012 * SR) if n[0] != "q" else int(.004 * SR); rm = lambda s: max(0, s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u))
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= 10 ** (((-16.5 if n[0] == "q" else -17) - lufs(x)) / 20); 
    for w, i, db in LOUD.get(n, ()): u, v = [(max(0, rm(max(0, s / tempo - a / SR)) - .05), rm(en / tempo - a / SR) + .10) for q, s, en in WD if re.sub(r"\W", "", q.lower()).startswith(w)][i]; g_ = np.interp(np.arange(len(x)) / SR, [u, u + .06, v - .06, v], [0, db, db, 0]); x *= 10 ** (g_ / 20)
    x = x.astype(np.float32); t += gap; L[n] = round(t, 3); W[n] = [(w, float(rm(max(0, s / tempo - a / SR))), float(rm(en / tempo - a / SR))) for w, s, en in WD]; LINES.append((n, x, t)); t += len(x) / SR; E[n] = round(t, 3)
END = np.ceil((t + .8) * FPS) / FPS; snap = lambda v: round(round(v * FPS) / FPS, 4)
def at(k, key, nth=0): h = [s for w, s, e in W[k] if re.sub(r"[^a-z'0-9]", "", w.lower()).startswith(key)]; assert h, (k, key, W[k]); return round(L[k] + h[nth], 3)
SHOTS = [("hook", 0), ("heavy", L["h2"] - .08), ("palm", L["s1"] - .14), ("be", at("s1", "allah") - .10), ("carry", L["s2"] - .12), ("crowd", at("s2", "her") - .10), ("speaks", L["s3"] - .10), ("first", L["s4"] - .12), ("servant", L["q1"] - .16), ("ask", L["w0"] - .12), ("walad", L["wd"] - .20), ("sky", L["a1"] - .12), ("split", at("a1", "the", 1) - .10), ("fall", at("a1", "the", 2) - .10), ("xmas", L["m1"] - .14), ("prayer", L["m3"] - .12), ("never", L["q2"] - .08), ("end", L["e1"] - .14)]
SHOTS = [[k, snap(v)] for k, v in SHOTS]; ST = dict(map(tuple, SHOTS)); AT = dict(mountains=at("h2", "mountains") - .10, collapse=at("h2", "collapse") - .05, be=at("s1", "be"), speaks=at("s3", "speaks") - .05, walad=L["wd"], tears=at("a1", "tears") - .30, splits=at("a1", "splits") - .30, crashing=at("a1", "come") - .10, hold=E["a1"] - .10)
json.dump({"shots": SHOTS, "end": END, "at": AT}, open(os.path.join(OUT, "times.json"), "w"))
# ---- the words: scene, from, to, rows of (html, size, class, when, how)
SAW = '<span class="aw">عليه السلام</span>'; g = lambda w: f'<span class="g">{w}</span>'; rd = lambda w: f'<span class="rd">{w}</span>'
SC = [("0", 0, at("h1", "so") - .05, [("Muslims", 112, "", None, ""), ("LOVE", 270, "g", at("h1", "love"), "slam"), (f"Jesus {SAW}", 118, "", at("h1", "jesus"), "pulse")]),
 ("1", at("h1", "so") - .05, ST["heavy"], [("So why don’t we", 100, "", at("h1", "so"), ""), ("celebrate his", 100, "", at("h1", "celebrate"), ""), ("BIRTHDAY?", 170, "g", at("h1", "birthday"), "pop")]),
 ("2", ST["heavy"], at("h2", "so") - .06, [("The answer is", 100, "", L["h2"], ""), ("ONE", 230, "g", at("h2", "one"), "pop"), ("Arabic word", 112, "", at("h2", "arabic"), "")]),
 ("3", at("h2", "so") - .06, at("h2", "the", 1) - .06, [("So HEAVY", 150, "g", at("h2", "so"), "pop"), ("that when people", 84, "", at("h2", "when"), ""), ("say it about Allah…", 92, "", at("h2", "say"), "")]),
 ("4", at("h2", "the", 1) - .06, ST["palm"], [("the mountains", 104, "", at("h2", "mountains"), ""), ("ALMOST", 130, "g", at("h2", "almost"), "pop"), ("COLLAPSE", 178, "rd", at("h2", "collapse"), "slam")]),
 ("6", ST["palm"], at("s1", "her") - .06, [("Maryam is alone", 108, "", at("s1", "mariam"), ""), ("about to give birth", 88, "", at("s1", "about"), "")]),
 ("7", at("s1", "her") - .06, ST["be"], [("Her baby has", 100, "", at("s1", "her"), ""), ("NO FATHER", 165, "g", at("s1", "no"), "pop")]),
 ("8", ST["be"], ST["carry"], [("Allah had simply said", 88, "", at("s1", "allah"), ""), ("كُن", 230, "ar g", AT["be"] - .12, "pop"), ("“Be.”", 130, "", AT["be"], "pop"), ("Al Imran 3:47", 42, "src", AT["be"], "")]),
 ("9", ST["carry"], ST["crowd"], [("She carries him", 104, "", L["s2"], ""), ("home", 130, "g", at("s2", "home"), "")]),
 ("10", ST["crowd"], at("s2", "she", 1) - .06, [("and her people", 96, "", at("s2", "her"), ""), ("ACCUSE her", 156, "rd", at("s2", "accuse"), "pop")]),
 ("11", at("s2", "she", 1) - .06, ST["speaks"], [("She just points", 104, "", at("s2", "she", 1), ""), ("at the baby", 124, "g", at("s2", "at"), "")]),
 ("12", ST["speaks"], ST["first"], [("And the baby…", 108, "", L["s3"], ""), ("SPEAKS", 210, "g", at("s3", "speaks"), "slam")]),
 ("13", ST["first"], ST["servant"], [("The first thing", 116, "", L["s4"], ""), ("he tells them?", 124, "g", at("s4", "he"), "")]),
 ("14", ST["servant"], at("q1", "4") - .06, [(["قَالَ", "إِنِّى", "عَبْدُ", "ٱللَّهِ"], 148, "q", ["0", "1", "2", "3"], "q1"), ("Maryam 19:30", 42, "src", L["q1"], ""), ("“I am the SERVANT", 104, "g", at("q1", "2"), ""), ("of Allah.", 104, "g", at("q1", "3"), "")]),
 ("15", at("q1", "4") - .06, at("q1", "6") - .06, [(["ءَاتَىٰنِىَ", "ٱلْكِتَٰبَ"], 148, "q", ["4", "5"], "q1"), ("Maryam 19:30", 42, "src", 0, ""), ("He gave me", 104, "", at("q1", "4"), ""), ("the Scripture", 104, "", at("q1", "5"), "")]),
 ("16", at("q1", "6") - .06, ST["ask"], [(["وَجَعَلَنِى", "نَبِيًّۭا".replace("\u064b\u06ed", "\u08f0")], 148, "q", ["6", "7"], "q1"), ("Maryam 19:30", 42, "src", 0, ""), ("and made me", 104, "", at("q1", "6"), ""), ("a prophet.”", 104, "", at("q1", "7"), "")]),
 ("17", ST["ask"], ST["walad"], [("So what’s that", 100, "", L["w0"], ""), ("HEAVY WORD?", 138, "g", at("w0", "heavy"), "pop")]),
 ("18", ST["walad"], ST["sky"], [("وَلَد", 330, "ar g", L["wd"] - .04, "slam"), ("walad", 96, "", L["wd"] + .1, ""), ("a child, a SON", 104, "", L["wd"] + .30, "")]),
 ("19", ST["sky"], at("a1", "the", 0) - .06, [("وَقَالُوا۟ ٱتَّخَذَ ٱلرَّحْمَٰنُ " + g("وَلَدًا"), 104, "q", L["a1"], ""), ("Maryam 19:88", 42, "src", L["a1"], ""), ("When people say", 100, "", L["a1"], ""), ("Allah has a SON…", 112, "", at("a1", "allah"), "")]),
 ("20", at("a1", "the", 0) - .06, ST["split"], [("تَكَادُ ٱلسَّمَٰوَٰتُ يَتَفَطَّرْنَ مِنْهُ", 90, "q", at("a1", "the", 0), ""), ("Maryam 19:90", 42, "src", at("a1", "the", 0), ""), ("the sky almost", 104, "", at("a1", "sky"), ""), ("TEARS", 180, "g", at("a1", "tears"), "slam")]),
 ("21", ST["split"], ST["fall"], [("وَتَنشَقُّ ٱلْأَرْضُ", 116, "q", at("a1", "the", 1), ""), ("Maryam 19:90", 42, "src", at("a1", "the", 1), ""), ("the earth almost", 104, "", at("a1", "earth"), ""), ("SPLITS", 190, "g", at("a1", "splits"), "slam")]),
 ("22", ST["fall"], ST["xmas"], [("وَتَخِرُّ ٱلْجِبَالُ هَدًّا", 108, "q", at("a1", "the", 2), ""), ("Maryam 19:90", 42, "src", at("a1", "the", 2), ""), ("the mountains almost", 90, "", at("a1", "mountains"), ""), ("come crashing", 100, "", at("a1", "come"), ""), ("DOWN", 190, "rd", at("a1", "down"), "slam")]),
 ("23", ST["xmas"], ST["prayer"], [("To Christians,", 104, "", L["m1"], ""), ("Christmas marks", 104, "", at("m1", "christmas"), ""), ("the birth of", 104, "", at("m1", "birth"), ""), ("God’s SON", 170, "g", at("m1", "god"), "pop")]),
 ("25", ST["prayer"], L["q2"] - .06, [("You already know", 104, "", L["m3"], ""), ("Allah’s answer", 116, "g", at("m3", "allah"), ""), ("by heart", 104, "", at("m3", "by"), "")]),
 ("26", L["q2"] - .06, L["m2"] - .06, [(["لَمْ", "يَلِدْ", "وَلَمْ", "يُولَدْ"], 128, "q", ["0", "1", "2", "3"], "q2"), ("Al-Ikhlas 112:3", 42, "src", L["q2"], ""), ("“He has no child", 104, "", at("q2", "1"), ""), ("and was never born.”", 96, "", at("q2", "3"), "")]),
 ("26b", L["m2"] - .06, ST["end"], [("The SAME root!", 120, "", L["m2"], ""), ('<span class="card"><b>وَلَد</b></span> <span class="card">يَ<b>لِدْ</b></span> <span class="card">يُ<b>ولَدْ</b></span>', 122, "ar", L["m2"] + .10, "pop"), ("و ل د", 150, "ar g", at("m2", "ro"), "pop")]),
 ("27", ST["end"], at("e1", "not") - .06, [("So we don’t", 108, "", L["e1"], ""), ("celebrate it.", 124, "g", at("e1", "celebrate"), "")]),
 ("28", at("e1", "not") - .06, at("e1", "but") - .06, [("Not because we", 96, "", at("e1", "not"), ""), ("love Jesus", 110, "", at("e1", "love"), ""), ("LESS", 190, "rd", at("e1", "less"), "pop")]),
 ("29", at("e1", "but") - .06, L["e2"] - .08, [("but because we", 96, "", at("e1", "but"), ""), ("BELIEVE", 170, "g", at("e1", "believe"), "pop"), ("what he said", 112, "", at("e1", "what"), ""), ("عليه السلام", 84, "ar", at("e1", "peace"), "")]),
 ("30", L["e2"] - .08, END + 1, [("What was the FIRST", 100, "", L["e2"], ""), ("thing he told them?", 104, "g", at("e2", "thing"), ""), ('Comment below <span class="w" id="hand">👇</span>', 88, "", at("e2", "comment"), "")])]
js, snds, body = [], [], []; T = js.append
def snd(f, t, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t), v, d))
def IN(s, t, y=30, d=.36): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{max(0, t - .06):.3f});')
def POP(s, t): T(f'tl.fromTo("{s}",{{opacity:0,scale:.62}},{{opacity:1,scale:1,duration:.40,ease:"back.out(1.6)"}},{max(0, t - .05):.3f});')
def SLAM(s, t, first=False):
    if first: T(f'tl.fromTo("{s}",{{scale:1.10}},{{scale:1,duration:.16,ease:"power3.in"}},{t - .12:.3f});tl.fromTo("{s}",{{scaleY:.84,scaleX:1.10}},{{scaleY:1,scaleX:1,duration:.5,ease:"elastic.out(1,.45)",immediateRender:false}},{t + .04:.3f});')
    else: T(f'tl.fromTo("{s}",{{opacity:0,scale:1.9}},{{opacity:1,scale:1,duration:.18,ease:"power3.in"}},{t - .08:.3f});tl.fromTo("{s}",{{scaleY:.88,scaleX:1.07}},{{scaleY:1,scaleX:1,duration:.45,ease:"elastic.out(1,.5)",immediateRender:false}},{t + .10:.3f});')
    T(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:.30,duration:.04,ease:"power2.out",immediateRender:false}},{t + .08:.3f});tl.to("#flash",{{opacity:0,duration:.35,ease:"power2.out"}},{t + .12:.3f});'); snd("soft/impact.wav", t + .06, .50, 1.5)
for k, a, b, rows in SC:
    y = TOP; h = ""; first = k == "0"
    for q, (w, z, c, tt, how) in enumerate(rows):
        i = f"r{k}_{q}"; src = c == "src"; lh = 1.98 if "q" in c.split() else 1.42 if "ar" in c else 1.08; hid = "" if first else " hid"
        if isinstance(w, list):
            h += f'<div class="t {c}" style="top:{y:.0f}px;font-size:{z}px;line-height:{lh}">' + " ".join(f'<span class="w hid" id="{i}_{j}">{x}</span>' for j, x in enumerate(w)) + "</div>"
            for j, u in enumerate(tt):
                v = at(how, u); IN(f"#{i}_{j}", v, 22, .30); T(f'tl.fromTo("#{i}_{j}",{{color:"{CREAM}"}},{{color:"{GOLD}",duration:.14,ease:"power2.out",immediateRender:false}},{v:.3f});')
                if j + 1 < len(tt): T(f'tl.to("#{i}_{j}",{{color:"{CREAM}",duration:.22,ease:"power2.inOut"}},{at(how, tt[j + 1]):.3f});')
        else:
            h += f'<div class="t {c}{hid}" id="{i}" style="top:{y + (12 if src else 0):.0f}px;font-size:{z}px;line-height:{lh}">{w}</div>'
            if how == "slam": SLAM("#" + i, tt, first)
            elif how == "pop": POP("#" + i, tt); k not in ("14", "15", "16", "26") and snd("soft/thump.wav", tt, .28)
            elif how == "pulse": T(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.06,duration:.16,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{tt:.3f});')
            elif src and not tt: T(f'tl.set("#{i}",{{opacity:1}},{a:.3f});')
            elif not first: IN("#" + i, tt)
        y += z * lh + (0 if "ar" in c else 34 if "q" in c.split() else 26 if src else 8)
    body.append(f'<div class="sc" id="s{k}">{h}</div>')
    if k != "30": T(f'tl.to("#s{k}",{{opacity:0,y:-46,duration:.14,ease:"power2.in"}},{b - .14:.3f});')
T(f'tl.fromTo("#hand",{{y:0}},{{y:16,duration:.28,ease:"power1.inOut",yoyo:true,repeat:3,immediateRender:false}},{at("e2", "comment") + .3:.3f});')
# ---- the sound of the pictures; none of it under the recitation
for k, v in SHOTS[1:]:
    if k not in ("servant", "never", "be"): snd("soft/whoosh.wav", v - .14, .30)
snd("soft/rumble.wav", AT["mountains"], .55); snd("soft/crack.wav", AT["mountains"] + .1, .45); snd("soft/crack.wav", AT["collapse"], .6); snd("soft/shimmer.wav", AT["be"], .45, 1.6); snd("soft/shimmer.wav", AT["speaks"], .5, 1.6); snd("soft/drone.wav", ST["ask"], .35, max(.5, ST["sky"] - ST["ask"])); snd("soft/rip.wav", AT["tears"], .6); snd("soft/crack.wav", AT["tears"] + .1, .5); snd("soft/crack.wav", AT["splits"], .7); snd("soft/rumble.wav", AT["splits"], .6); snd("boom.wav", AT["crashing"] + .1, .45); snd("soft/rumble.wav", AT["crashing"], .8); snd("soft/shimmer.wav", L["m2"] + .1, .35, 1.2)
F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}@font-face{{font-family:QU;src:url("{F('brag-quiz/fonts/amiri-quran-arabic-400-normal.woff2')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR,"Noto Sans",sans-serif;color:{CREAM}}}.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,8,14,.5) 100%),linear-gradient(rgba(4,12,20,.66),rgba(4,12,20,.30) 34%,transparent 52%,transparent 78%,rgba(6,9,12,.45))}}
.t{{position:absolute;left:30px;right:30px;text-align:center;white-space:nowrap;text-shadow:0 5px 0 rgba(4,14,18,.5),0 8px 34px rgba(0,0,0,.75)}}.ar{{font-family:AR;direction:rtl}}.q{{font-family:QU;direction:rtl}}.w{{display:inline-block}}.hid{{opacity:0}}.g{{color:{GOLD}}}.rd{{color:{RED}}}.src{{opacity:.9;font-family:"Noto Sans",FR,sans-serif;font-weight:700}}.src.hid{{opacity:0}}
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
    bed = np.resize(load(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3")), n) * .05 + np.resize(load(os.path.join(ROOT, "brag-quiz/sfx/soft/wind.wav")), n) * .11; y = vo[:n] + fx[:n] * quiet[:n] + bed * quiet[:n]; f = int(.3 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, "audio.wav")], input=y.astype(np.float32).tobytes(), check=True)
if __name__ == "__main__" and "--join" in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    D = "--draft" in sys.argv; n = round(END * FPS); miss = [f for f in range(0, n, 2 if D else 1) if not os.path.exists(os.path.join(OUT, "draft" if D else "", f"f{f:05d}.png"))]; assert not miss, f"{len(miss)} frames missing, first {miss[0]}"
    with ProcessPoolExecutor(4) as ex: list(ex.map(words, [(i, min(n, i + 60)) for i in range(0, n, 60)]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-framerate", str(FPS / 2), "-pattern_type", "glob", "-i", os.path.join(OUT, "draft", "f*.png")] if D else ["-framerate", str(FPS), "-i", os.path.join(OUT, "f%05d.png")]), "-framerate", str(FPS), "-i", os.path.join(OUT, "text", "t%05d.png"), "-i", os.path.join(OUT, "audio.wav"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-frames:v", str(n), "-c:v", "libx264", "-crf", "13" if not D else "20", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[sys.argv.index("--join") + 1]], check=True); print("joined", n)
elif __name__ == "__main__":
    gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read(); open(os.path.join(OUT, "text.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{html}<script>{gs}</script><script>const tl=gsap.timeline({{paused:true}});{"".join(js)}window.frame=t=>{{tl.seek(t,false)}};</script>"""); sound(); print("built", END, SHOTS, AT)
