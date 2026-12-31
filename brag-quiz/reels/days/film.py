#!/usr/bin/env python3
"""t6-days (#418; owner, 31 Dec 2026: "in the next 30 seconds you'll be able to say the days of the week and understand the root and how they're linked to the
numbers"): Sunday to Thursday are the numbers one to five, their shared letters in gold; Friday is ج م ع (to gather), Saturday س ب ت (to stop); then all seven said
together. The timer on screen is real: 30 seconds from the end of the hook to the last day. Scenes already rendered for h15-kahf and h16-subhan (as t5-questions);
Callum speaks, the Arabic is the app's own recordings.
  python3 film.py | --stills 1 8 … | --join out.mp4"""
AR = {"n1": "1tjge7s", "n2": "1g2lbho", "n3": "1tnbb2n", "n4": "14u6ydv", "n5": "1068vuu", "y1": "gnvkfb", "y2": "1hmfme6", "y3": "1u34ocd", "y4": "1h37zqn", "y5": "1fa9zje", "y6": "vvq44x", "y7": "170evqy"}   # the app's recordings
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
FPS, SR = 24, 48000; V = os.path.join(ROOT, "brag-quiz/voice/days"); CREAM, GOLD, INK, RED = "#FFF6E2", "#F4C04E", "#14232A", "#F0553C"; MID = 860
KAHF, SUBH = (os.path.join(ROOT, "brag-quiz/reels", r, "out/full") for r in ("kahf3d", "subhan3d"))
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 6).astype(np.float32).tobytes(), capture_output=True).stderr.decode())[-1])
def line(n):
    en = n.rstrip("r") not in AR; x, off = cut(n)
    if not en:                                                                         # the app's recordings are slow and clear; the last round is said at speaking pace
        z = 1.22 if n.endswith("r") else 1.15; return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={z}", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32), off, lambda s: s
    q = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")) < np.percentile(np.abs(x), 95) * 10 ** (-36 / 20); ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); K = int(.22 * SR); o, cuts, i = [], [], 0
    for a, b in zip(ed[::2], ed[1::2]):
        if a > 0 and b < len(x) and b - a > K + 1000: o.append(x[i:a + K // 2]); cuts.append((a + K // 2, b - K // 2)); i = b - K // 2
    y = np.concatenate(o + [x[i:]]); y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={TEMPO}", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32)
    return y, off, lambda s: (s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u)) / TEMPO
TEMPO = 1.10
def cut(n):                                                                           # trimmed against its own level, so no soft ending is cut
    k = n.rstrip("r"); x = load(os.path.join(ROOT, "audio", AR[k] + ".mp3") if k in AR else os.path.join(V, n + ".mp3")); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")); on = np.where(e > np.percentile(e, 90) * 10 ** (-38 / 20))[0]; a, b = max(0, on[0] - int(.03 * SR)), min(len(x), on[-1] + int(.10 * SR)); x = x[a:b]; f = int(.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return (x * 10 ** ((-17 - lufs(x)) / 20)).astype(np.float32), a / SR
# number, day in Arabic (the letters they share in gold), day in English, how it's said
DAY = [("وا<b>حِد</b>", "الأَ<b>حَد</b>", "Sunday", "al-aḥad"), ("ا<b>ثْن</b>انِ", "الاِ<b>ثْنَ</b>يْن", "Monday", "al-ithnayn"), ("<b>ثَلاثَ</b>ة", "ال<b>ثُّلاث</b>اء", "Tuesday", "ath-thulāthā’"),
       ("أَ<b>رْبَعَ</b>ة", "الأَ<b>رْبِع</b>اء", "Wednesday", "al-arbi‘ā’"), ("<b>خَمْسَ</b>ة", "ال<b>خَمِيس</b>", "Thursday", "al-khamees"), ("", "ال<b>جُمُعَ</b>ة", "Friday", "al-jumuʿah"), ("", "ال<b>سَّبْت</b>", "Saturday", "as-sabt")]
ORDER = [("h1", .06), ("a1", .22)] + [x for i in range(1, 6) for x in ((f"n{i}", .20), (f"y{i}", .10))] + [("q1", .28), ("y6", .28), ("f1", .10), ("y7", .28), ("s1", .10)] + [(f"y{i}r", .62 if i == 1 else .05) for i in range(1, 8)] + [("e1", .55)]
LINES, L, E, OFF, MAP, t = [], {}, {}, {}, {}, 0.0
for n, gap in ORDER: x, off, MAP[n] = line(n); t = np.ceil((t + gap) * FPS - 1e-6) / FPS; L[n] = round(t, 3); OFF[n] = off; LINES.append((x, t)); t += len(x) / SR; E[n] = round(t, 3)
END = np.ceil((t + 1.0) * FPS) / FPS; snap = lambda v: round(round(v * FPS) / FPS, 4)
def at(n, key, nth=0): return round(L[n] + MAP[n](max(0, [s for w, s, *_ in json.load(open(os.path.join(V, n + ".words.json"))) if re.sub(r"\W", "", w.lower()).startswith(key)][nth] - OFF[n])), 3)
T0 = snap(L["a1"] - .05); D = [L[f"n{i}"] - .14 for i in range(1, 6)]; F0 = L["y6"] - .18; S0 = L["y7"] - .18; R0 = L["y1r"] - .70; T1 = E["y7r"]; E0 = L["e1"] - .30
print("the timed part:", round(T1 - T0, 2), "s"); assert T1 - T0 <= 30.05, "longer than the 30 seconds promised"
SHOTS = [("hook", 0, SUBH, "orbit", 0), ("d1", D[0], SUBH, "dawn", 20), ("d2", D[1], KAHF, "hook", 5), ("d3", D[2], KAHF, "rain", 15), ("d4", D[3], KAHF, "green", 25), ("d5", D[4], KAHF, "deco", 0), ("fri", F0, KAHF, "young", 0), ("sat", S0, SUBH, "beauty", 0), ("all", R0, SUBH, "orbit", 110), ("ask", E0, SUBH, "dawn", 30)]
SHOTS = [(k, snap(a), *r) for k, a, *r in SHOTS]
js, snds, body = [], [], []; T = js.append
def snd(f, t, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t), v, d))
def IN(s, t, y=30, d=.34): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{max(0, t - .06):.3f});')
def POP(s, t): T(f'tl.fromTo("{s}",{{opacity:0,scale:.62}},{{opacity:1,scale:1,duration:.40,ease:"back.out(1.5)"}},{max(0, t - .05):.3f});')
def GONE(s, t): T(f'tl.to("{s}",{{opacity:0,y:-46,duration:.16,ease:"power2.in"}},{t - .16:.3f});')
def tx(i, y, z, h, c="hid", lh=1.08): return f'<div class="t {c}" id="{i}" style="top:{y}px;font-size:{z}px;line-height:{lh}">{h}</div>'
# 1. the hook, whole on frame 0; 30 lands on the voice, then becomes the timer
body.append('<div class="sc" id="hk">' + tx("h0", 520, 92, "In the next", "") + tx("h1", 590, 300, "30", "g") + tx("h2", 895, 104, "SECONDS", "") + tx("h3", 1025, 84, "you’ll know every <span class='g'>DAY</span><br>of the week in Arabic", "") + "</div>")
f1 = at("h1", "30") + .10
T(f'tl.fromTo("#h1",{{scale:1.18}},{{scale:1,duration:{f1:.3f},ease:"power3.in"}},0);tl.fromTo("#h1",{{scaleY:.84,scaleX:1.1}},{{scaleY:1,scaleX:1,duration:.45,ease:"elastic.out(1,.5)",immediateRender:false}},{f1:.3f});tl.fromTo("#flash",{{opacity:.35}},{{opacity:0,duration:.35,ease:"power2.out",immediateRender:false}},{f1:.3f});'); snd("crash.wav", f1 - .02, .7)
for i, w in (("h2", "sec"), ("h3", "know")): T(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.05,duration:.16,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{at("h1", w):.3f});')
GONE("#hk", T0 + .06)
# the timer: every number is a real second
body.append('<div class="hid" id="tm"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="86" class="bg"/><circle cx="100" cy="100" r="86" class="fg" pathLength="1000"/></svg><b>30</b></div>'); POP("#tm", T0)
T(f'tl.fromTo("#tm .fg",{{strokeDashoffset:0}},{{strokeDashoffset:1000,duration:30,ease:"steps(30)"}},{T0:.3f});')
for k in range(1, 31):
    if T0 + k < T1 + .02: T(f'tl.set("#tm b",{{textContent:"{30 - k}"}},{T0 + k:.3f});tl.fromTo("#tm b",{{scale:1.14}},{{scale:1,duration:.18,ease:"power2.out",immediateRender:false}},{T0 + k:.3f});'); snd("ref/click.wav", T0 + k, .16 if k < 27 else .3)
T(f'tl.to("#tm",{{opacity:0,scale:.7,duration:.2,ease:"power2.in"}},{E0 - .1:.3f});')
body.append('<div class="wk hid" id="wk">' + "".join(f"<i id='wk{i}'>{en[0]}</i>" for i, (_, _, en, _) in enumerate(DAY)) + "</div>"); IN("#wk", T0 + .2); T(f'tl.to("#wk",{{opacity:0,duration:.16,ease:"power2.in"}},{R0:.3f});')
body.append(tx("cc", 770, 104, "Just count to <span class='g'>FIVE</span>")); IN("#cc", L["a1"]); GONE("#cc", D[0] + .05)
lit = lambda i, t: T(f'tl.to("#wk{i}",{{backgroundColor:"{GOLD}",color:"{INK}",scale:1.12,duration:.2,ease:"back.out(1.5)"}},{t:.3f});')
# 2. one to five: the number, then the day made from it
for i, (nu, ar, en, tr) in enumerate(DAY[:5]):
    k = i + 1; e_ = (D + [L["q1"] - .12])[i + 1]; body.append(f'<div class="sc" id="x{i}">' + tx(f"x{i}n", 520, 128, f"<span class='num'>{k}</span> &nbsp;<span class='ar'>{nu}</span>", "nl hid", 1.5) + f'<svg class="hid" id="x{i}v" style="position:absolute;left:500px;top:712px" width="80" height="66" viewBox="0 0 80 66"><path d="M40 6V56M14 32L40 58L66 32" fill="none" stroke="{GOLD}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg>' + tx(f"x{i}a", 765, 190, ar, "ar hid", 1.55) + tx(f"x{i}e", 1055, 108, en) + tx(f"x{i}t", 1175, 50, tr, "src hid") + "</div>")
    IN(f"#x{i}n", L[f"n{k}"]); IN(f"#x{i}v", L[f"y{k}"] - .12, -30, .2); POP(f"#x{i}a", L[f"y{k}"]); IN(f"#x{i}e", L[f"n{k}"] + .1); IN(f"#x{i}t", L[f"y{k}"] + .2); lit(i, L[f"y{k}"]); snd("soft/whoosh.wav", D[i] - .12, .2); snd("soft/thump.wav", L[f"y{k}"], .25)
    T(f'tl.fromTo("#x{i}n b,#x{i}a b",{{color:"{CREAM}"}},{{color:"{GOLD}",duration:.2,ease:"power2.out",immediateRender:false}},{L[f"y{k}"] + .18:.3f});'); GONE(f"#x{i}", e_ + .04)
# 3. which two aren't numbers? (the rehook, and the reason to comment)
Q0 = L["q1"]; body.append('<div class="sc" id="qq">' + tx("q0", 640, 112, "But <span class='g'>TWO</span> days") + tx("q1", 760, 112, "have no number") + tx("q2", 940, 62, '<span class="pill">Comment which two 👇</span>') + "</div>"); IN("#q0", Q0); IN("#q1", at("q1", "have")); POP("#q2", at("q1", "guess")); GONE("#qq", F0 + .04)
T(f'tl.fromTo("#wk5,#wk6",{{scale:1}},{{scale:1.25,duration:.2,yoyo:true,repeat:3,ease:"power2.inOut",immediateRender:false}},{at("q1", "guess"):.3f});')
for i, a, root, mean, v, t0, t1, pill in ((5, "f1", "ج م ع", "to gather", "gather", F0, S0, "Send it to who you pray Jumu‘ah with ➤"), (6, "s1", "س ب ت", "to stop", "stop", S0, R0, "")):
    _, ar, en, tr = DAY[i]; body.append(f'<div class="sc" id="x{i}">' + tx(f"x{i}a", 540, 210, ar, "ar hid", 1.55) + tx(f"x{i}e", 855, 108, en) + tx(f"x{i}r", 970, 92, f"<span class='ar g'>{root}</span> &nbsp;= {mean}", "hid", 1.5) + (tx(f"x{i}p", 1120, 46, f'<span class="pill">{pill}</span>') if pill else "") + "</div>")
    POP(f"#x{i}a", L[f"y{i + 1}"]); T(f'tl.set("#x{i}a b",{{color:"{GOLD}"}},0);'); IN(f"#x{i}e", L[a]); IN(f"#x{i}r", at(a, {"f1": "the", "s1": "root"}[a])); lit(i, L[f"y{i + 1}"]); snd("soft/whoosh.wav", t0 - .12, .2); snd("soft/thump.wav", L[f"y{i + 1}"], .25); GONE(f"#x{i}", t1 + .04)
    if pill: IN(f"#x{i}p", at(a, v))
# 4. all seven, said together, inside the thirty seconds
body.append('<div class="board" id="b">' + "".join(f'<div class="row hid" id="b{i}"><span class="k">{i + 1 if i < 5 else ""}</span><span class="en">{en}</span><span class="aw">{ar}</span></div>' for i, (_, ar, en, _) in enumerate(DAY)) + "</div>"); T(f'tl.fromTo(".row",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.32,stagger:.05,ease:"power3.out"}},{R0 + .05:.3f});'); snd("soft/whoosh.wav", R0 - .12, .2)
for i in range(7): T(f'tl.fromTo("#b{i}",{{borderColor:"rgba(244,192,78,.18)",backgroundColor:"rgba(10,28,34,.74)"}},{{borderColor:"{GOLD}",backgroundColor:"rgba(66,52,16,.9)",duration:.12,ease:"power2.out",immediateRender:false}},{L[f"y{i + 1}r"]:.3f});')
body.append(tx("sy", 440, 74, "Say them <span class='g'>with me</span>").replace("top:440px", "top:452px")); IN("#sy", R0 + .1); GONE("#b,#sy", E0 + .04); snd("soft/impact.wav", T1 - .05, .35, 1.4)
# 5. the ask, everyone's answer different
body.append('<div class="sc" id="ee">' + tx("e0", 640, 104, "Which day were") + tx("e1", 750, 150, "YOU born on?", "g hid") + tx("e2", 950, 66, '<span class="pill">Comment it in Arabic 👇</span>') + "</div>"); IN("#e0", L["e1"]); POP("#e1", at("e1", "you")); IN("#e2", at("e1", "comment")); snd("soft/shimmer.wav", E0, .4, 1.6)
F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR,"Noto Sans","Noto Color Emoji",sans-serif;color:{CREAM}}}.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,8,14,.5) 100%),radial-gradient(ellipse 80% 26% at 50% 45%,rgba(4,12,20,.50),rgba(4,12,20,.28) 60%,transparent 100%),linear-gradient(rgba(4,12,20,.40),transparent 22%,transparent 80%,rgba(6,9,12,.45))}}
.t{{position:absolute;left:20px;right:20px;text-align:center;white-space:nowrap;text-shadow:0 5px 0 rgba(4,14,18,.5),0 8px 34px rgba(0,0,0,.75)}}.ar{{font-family:AR;direction:rtl}}.ar b{{color:{GOLD};font-weight:inherit}}.hid{{opacity:0}}.g{{color:{GOLD}}}.src{{font-family:"Noto Sans",FR,sans-serif;font-weight:700}}
.pill{{display:inline-block;padding:12px 38px 16px;border-radius:60px;background:rgba(8,28,34,.72);border:2px solid rgba(244,192,78,.6)}}
.nl{{direction:ltr}}.num{{display:inline-block;width:1.25em;height:1.25em;line-height:1.2em;border-radius:50%;background:{GOLD};color:{INK};font-size:.86em;text-shadow:none;vertical-align:.02em}}
#tm{{position:absolute;left:455px;top:262px;width:170px;height:170px}}#tm svg{{position:absolute;inset:0;transform:rotate(-90deg)}}#tm circle{{fill:rgba(8,28,34,.6);stroke-width:16}}#tm .bg{{stroke:rgba(255,246,226,.2)}}#tm .fg{{fill:none;stroke:{GOLD};stroke-dasharray:1000;stroke-linecap:butt}}#tm b{{position:absolute;inset:0;text-align:center;font-size:84px;line-height:164px}}
.wk{{position:absolute;top:452px;left:0;right:0;display:flex;justify-content:center;gap:12px}}.wk i{{font-style:normal;width:58px;height:58px;border-radius:18px;line-height:54px;font-size:32px;text-align:center;background:rgba(8,28,34,.72);border:2px solid rgba(244,192,78,.35)}}
.board{{position:absolute;left:90px;width:900px;top:560px;display:flex;flex-direction:column;gap:10px}}.row{{height:104px;border-radius:32px;background:rgba(10,28,34,.74);border:4px solid rgba(244,192,78,.18);display:flex;align-items:center;padding:0 40px;box-shadow:0 14px 40px rgba(0,0,0,.4)}}.row .k{{font-size:52px;width:64px;color:{GOLD}}}.row .en{{font-size:60px;flex:1}}.row .aw{{font:78px/1.3 AR;direction:rtl}}.row .aw b{{color:{GOLD};font-weight:inherit}}
#logo{{position:absolute;top:158px;left:0;right:0;display:flex;justify-content:center;gap:14px;align-items:center;direction:ltr}}#logo div{{position:relative;width:58px;height:58px;border-radius:16px;background:{CREAM};color:{INK};font:38px/50px AR;text-align:center}}#logo em{{position:absolute;right:9px;top:8px;width:9px;height:9px;border-radius:50%;background:#B4322A}}#logo b{{font:44px/58px AR;text-shadow:0 2px 12px rgba(0,0,0,.6)}}"""
html = f"""<div class="fx" id="vig"></div><div id="logo"><div>ر<em></em></div><b>رَفِيق</b></div>{''.join(body)}<div class="fx" id="flash" style="opacity:0;background:#fff3d6"></div>"""
GRADE = "scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0,noise=alls=5:allf=t"
def frame(f):                                                                          # the scene's own frames; at its end it runs back, so it never freezes
    k, a, d, s, o = [q for q in SHOTS if f / FPS >= q[1] - 1e-3][-1]; n = N[(d, s)]; m = o + f - round(a * FPS); m %= 2 * (n - 1); return os.path.join(d, f"{s}-{m if m < n else 2 * (n - 1) - m:04d}.png")
N = {(d, s): len([x for x in os.listdir(d) if re.fullmatch(s + r"-\d{4}\.png", x)]) for _, _, d, s, _ in SHOTS}
def words(a):
    from playwright.sync_api import sync_playwright
    d = os.path.join(OUT, "text"); os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.on("pageerror", lambda e: print("PAGE ERROR", e)); pg.goto("file://" + os.path.join(OUT, "text.html")); pg.evaluate("document.fonts.ready.then(()=>frame(0))"); pg.wait_for_timeout(400)
        for f in a: pg.evaluate(f"frame({f / FPS:.5f})"); pg.screenshot(path=os.path.join(d, f"t{f:05d}.png"), omit_background=True)
        if a[0] == 0: [print("TOO WIDE", w) for w in pg.evaluate("[...document.querySelectorAll('.t')].filter(e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width/(+gsap.getProperty(e,'scale')||1)>1010}).map(e=>e.textContent)")]
        b.close()
def sound():
    n = int(END * SR); y = np.zeros(n + 4 * SR, np.float32)
    for x, t0 in LINES: i = int(t0 * SR); y[i:i + len(x)] += x
    for f, t0, v, d in snds: x = load(f); x = x[:int(d * SR)] if d else x; m = min(len(x), 2400); x[-m:] *= np.linspace(1, 0, m); i = int(t0 * SR); j = min(len(y), i + len(x)); y[i:j] += x[:j - i] * v * .55
    bed = load(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3")); m = SR; core = bed[:len(bed) - m].copy(); core[:m] = core[:m] * np.sqrt(np.linspace(0, 1, m)) + bed[-m:] * np.sqrt(np.linspace(1, 0, m)); y = y[:n] + np.tile(core, n // len(core) + 1)[:n] * .1; f = int(.35 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, "audio.wav")], input=y.astype(np.float32).tobytes(), check=True)
def html_(): gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read(); open(os.path.join(OUT, "text.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{html}<script>{gs}</script><script>const tl=gsap.timeline({{paused:true}});{"".join(js)}window.frame=t=>{{tl.seek(t,false)}};</script>""")
if __name__ == "__main__":
    html_()
    if "--stills" in sys.argv:
        fs = [round(float(a) * FPS) for a in sys.argv[sys.argv.index("--stills") + 1:]]; words([0] + fs)
        for f in fs: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", frame(f), "-i", os.path.join(OUT, "text", f"t{f:05d}.png"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay", "-frames:v", "1", os.path.join(OUT, f"still-{f / FPS:05.1f}.png")], check=True)
    elif "--join" in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        sound(); n = round(END * FPS); Q = os.path.join(OUT, "seq"); subprocess.run(["rm", "-rf", Q]); os.makedirs(Q)
        for f in range(n): os.symlink(frame(f), os.path.join(Q, f"f{f:05d}.png"))
        with ProcessPoolExecutor(4) as ex: list(ex.map(words, [list(range(i, min(n, i + 60))) for i in range(0, n, 60)]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(Q, "f%05d.png"), "-framerate", str(FPS), "-i", os.path.join(OUT, "text", "t%05d.png"), "-i", os.path.join(OUT, "audio.wav"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-frames:v", str(n), "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[sys.argv.index("--join") + 1]], check=True); print("joined", n)
    else: sound(); print("built", END, [(k, a) for k, a, *_ in SHOTS], L)
