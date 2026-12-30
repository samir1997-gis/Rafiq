#!/usr/bin/env python3
"""t5-questions (#411; owner, 30 Dec 2026: "teaching them how to say who, what, where, when, why, and then examples of each one"): the five question words
on one board, each in a sentence, over scenes already rendered for h15-kahf and h16-subhan. One question stays open from the hook to the end: which of the
five starts the first question in the grave (مَنْ رَبُّكَ؟, Abū Dāwūd 4753). Callum speaks, Rafiq's voice says the Arabic. The words sit mid-screen (#407).
  python3 film.py               → out/text.html, out/audio.wav, out/shots.json
  python3 film.py --stills 1 8  → out/still-*.png (seconds)
  python3 film.py --join out.mp4"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
FPS, SR = 24, 48000; V = os.path.join(ROOT, "brag-quiz/voice/questions"); CREAM, GOLD, INK, RED = "#FFF6E2", "#F4C04E", "#14232A", "#F0553C"; MID = 860
KAHF, SUBH = (os.path.join(ROOT, "brag-quiz/reels", r, "out/full") for r in ("kahf3d", "subhan3d"))
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 6).astype(np.float32).tobytes(), capture_output=True).stderr.decode())[-1])
def line(n):
    en = bool(re.fullmatch(r"[a-z]\d", n)); x, off = cut(n)
    if not en: return x, off, lambda s: s
    q = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")) < np.percentile(np.abs(x), 95) * 10 ** (-36 / 20); ed = np.flatnonzero(np.diff(np.r_[0, q.astype(int), 0])); K = int(.22 * SR); o, cuts, i = [], [], 0
    for a, b in zip(ed[::2], ed[1::2]):
        if a > 0 and b < len(x) and b - a > K + 1000: o.append(x[i:a + K // 2]); cuts.append((a + K // 2, b - K // 2)); i = b - K // 2
    y = np.concatenate(o + [x[i:]]); y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={TEMPO}", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32)
    return y, off, lambda s: (s - sum((min(v, s * SR) - u) / SR for u, v in cuts if s * SR > u)) / TEMPO
TEMPO = 1.08
def cut(n):                                                                           # trimmed against its own level, so no soft ending is cut
    x = load(os.path.join(V, n + ".mp3")); e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")); on = np.where(e > np.percentile(e, 90) * 10 ** (-38 / 20))[0]; a, b = max(0, on[0] - int(.03 * SR)), min(len(x), on[-1] + int(.10 * SR)); x = x[a:b]; f = int(.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return (x * 10 ** ((-17 - lufs(x)) / 20)).astype(np.float32), a / SR
Q5 = [("who", "مَنْ", "man"), ("what", "ما", "ma"), ("where", "أَيْنَ", "ayna"), ("when", "مَتى", "mata"), ("why", "لِماذا", "limadha")]
TR = {"man": "man", "ma": "mā", "ayna": "ayna", "mata": "matā", "limadha": "limādhā"}
EX = [("Who is this?", '<b>مَنْ</b> هَذا؟', "man-hadha"), ("What is this?", '<b>ما</b> هَذا؟', "ma-hadha"), ("Where is the mosque?", '<b>أَيْنَ</b> الْمَسْجِدُ؟', "ayna-masjid"), ("When is the prayer?", '<b>مَتى</b> الصَّلاةُ؟', "mata-salah"), ("Why are you learning Arabic?", '<b>لِماذا</b> تَدْرُسُ الْعَرَبِيَّةَ؟', "limadha-tadrusu")]
ORDER = [("h1", .06)] + [x for i, (_, _, a) in enumerate(Q5) for x in ((f"w{i + 1}", .30), (a, .08))] + [("g1", .40)] + [x for i, (_, _, a) in enumerate(EX) for x in ((f"e{i + 1}", .38), (a, .10))] + [("r1", .55), ("man-rabbuka", 3.75), ("p1", .35), ("p2", .55)]
LINES, L, E, OFF, MAP, t = [], {}, {}, {}, {}, 0.0
for n, gap in ORDER: x, off, MAP[n] = line(n); t = np.ceil((t + gap) * FPS - 1e-6) / FPS; L[n] = round(t, 3); OFF[n] = off; LINES.append((x, t)); t += len(x) / SR; E[n] = round(t, 3)
END = np.ceil((t + 1.0) * FPS) / FPS; snap = lambda v: round(round(v * FPS) / FPS, 4)
def at(n, key, nth=0): return round(L[n] + MAP[n](max(0, [s for w, s, *_ in json.load(open(os.path.join(V, n + ".words.json"))) if re.sub(r"\W", "", w.lower()).startswith(key)][nth] - OFF[n])), 3)
B0 = L["w1"] - .22; X = [L[f"e{i + 1}"] - .22 for i in range(5)]; R0 = L["r1"] - .25; C0 = snap(E["r1"] + .30); P0 = L["man-rabbuka"] - .20; P2 = L["p2"] - .22
SHOTS = [("hook", 0, SUBH, "dark", 36), ("who", X[0], SUBH, "hook", 10), ("what", X[1], SUBH, "whale", 20), ("where", X[2], KAHF, "fight", 10), ("when", X[3], SUBH, "orbit", 60), ("why", X[4], SUBH, "beauty", 0), ("again", R0, SUBH, "dark", 200), ("ask", P0, SUBH, "lift", 0), ("firm", P2, SUBH, "dawn", 0)]
SHOTS = [(k, snap(a), *r) for k, a, *r in SHOTS]
js, snds, body = [], [], []; T = js.append
def snd(f, t, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t), v, d))
def IN(s, t, y=30, d=.34): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{max(0, t - .06):.3f});')
def POP(s, t): T(f'tl.fromTo("{s}",{{opacity:0,scale:.62}},{{opacity:1,scale:1,duration:.40,ease:"back.out(1.5)"}},{max(0, t - .05):.3f});')
def GONE(s, t): T(f'tl.to("{s}",{{opacity:0,y:-46,duration:.16,ease:"power2.in"}},{t - .16:.3f});')
def tx(i, y, z, h, c="hid", lh=1.08): return f'<div class="t {c}" id="{i}" style="top:{y}px;font-size:{z}px;line-height:{lh}">{h}</div>'
# 1. the hook, whole on frame 0; FIRST lands on the voice
body.append('<div class="sc" id="hk">' + tx("h0", 520, 92, "The", "") + tx("h1", 600, 250, "FIRST", "g") + tx("h2", 870, 92, "question in your grave", "") + tx("h3", 985, 92, "starts with <span class='g'>ONE</span> of<br>these <span class='g'>FIVE</span> words", "") + "</div>")
f1 = at("h1", "first") + .10; T(f'tl.fromTo("#h1",{{scale:1.22}},{{scale:1,duration:{f1:.3f},ease:"power3.in"}},0);tl.fromTo("#h1",{{scaleY:.86,scaleX:1.08}},{{scaleY:1,scaleX:1,duration:.45,ease:"elastic.out(1,.5)",immediateRender:false}},{f1:.3f});tl.fromTo("#flash",{{opacity:.35}},{{opacity:0,duration:.35,ease:"power2.out",immediateRender:false}},{f1:.3f});'); snd("soft/impact.wav", f1 - .03, .75, 1.8)
for i, w in (("h2", "question"), ("h3", "starts")): T(f'tl.fromTo("#{i}",{{scale:1}},{{scale:1.05,duration:.16,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{at("h1", w):.3f});')
GONE("#hk", B0 + .10)
# 2. the board: a word lights as it's said, and stays
def board(b): return f'<div class="board" id="{b}">' + "".join(f'<div class="row hid" id="{b}{i}"><span class="en">{en}</span><span class="tr">{TR[tr]}</span><span class="aw">{ar}</span></div>' for i, (en, ar, tr) in enumerate(Q5)) + "</div>"
body.append(board("b"))
for i, (en, ar, a) in enumerate(Q5):
    s = f"#b{i}"; IN(s, L[f"w{i + 1}"], 40); snd("ref/click.wav", L[f"w{i + 1}"] - .02, .5)
    T(f'tl.fromTo("{s} .aw,{s} .tr",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.34,ease:"back.out(1.5)"}},{L[a] - .05:.3f});tl.fromTo("{s}",{{borderColor:"rgba(244,192,78,.18)",backgroundColor:"rgba(10,28,34,.74)"}},{{borderColor:"{GOLD}",backgroundColor:"rgba(66,52,16,.86)",duration:.16,ease:"power2.out",immediateRender:false}},{L[a]:.3f});tl.to("{s}",{{borderColor:"rgba(244,192,78,.35)",backgroundColor:"rgba(10,28,34,.74)",duration:.35,ease:"power2.inOut"}},{E[a] + .15:.3f});')
body.append(tx("gs", 1255, 66, '<span class="pill">Comment your guess 👇</span>')); POP("#gs", at("g1", "comment")); snd("soft/thump.wav", at("g1", "comment"), .3)
T(f'tl.fromTo(".row[id^=b]",{{scale:1}},{{scale:1.035,duration:.16,yoyo:true,repeat:1,stagger:.07,ease:"power2.out",immediateRender:false}},{L["g1"] + .1:.3f});'); GONE("#b,#gs", X[0] + .04)
# 3. an example of each: the question word in gold
for i, (en, ar, a) in enumerate(EX):
    e_ = X[i + 1] if i < 4 else R0; z = (190, 190, 150, 168, 104)[i]
    note = tx(f"x{i}n", 1078, 54, "before a verb, say <span class='ar g' style='font-size:1.2em'>ماذا</span>") if i == 1 else tx(f"x{i}n", 1078, 56, '<span class="pill">Going for Umrah? Save this one 🕋</span>') if i == 2 else tx(f"x{i}n", 1078, 58, '<span class="pill">Tell us yours in the comments 👇</span>') if i == 4 else ""
    body.append(f'<div class="sc" id="x{i}">' + "<div class='dots'>" + "".join(f"<i class='{'on' if j <= i else ''}'></i>" for j in range(5)) + "</div>" + tx(f"x{i}a", 600, z, ar, "ar hid", 1.55) + tx(f"x{i}e", 935, 92 if i < 4 else 74, en) + note + "</div>")
    IN(f"#x{i}e", L[f"e{i + 1}"]); POP(f"#x{i}a", L[a]); T(f'tl.fromTo("#x{i} .dots",{{opacity:0}},{{opacity:1,duration:.2,ease:"power2.out"}},{X[i]:.3f});tl.fromTo("#x{i}a b",{{scale:1}},{{scale:1.14,duration:.18,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{L[a] + .12:.3f});'); snd("soft/whoosh.wav", X[i] - .12, .22); snd("soft/thump.wav", L[a], .22)
    if note: IN(f"#x{i}n", L[a] + .30)
    GONE(f"#x{i}", e_ + .04)
# 4. which one? 3-2-1, the wrong ones go dark
body.append(board("c") + '<div class="t hid" id="wh" style="top:410px;font-size:80px;line-height:1.08">So which one comes FIRST?</div><div class="cd hid" id="cd"><b>3</b></div>'); IN("#wh", L["r1"]); T(f'tl.fromTo(".row[id^=c]",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.34,stagger:.06,ease:"power3.out"}},{R0 + .1:.3f});'); POP("#cd", C0)
for k, out in enumerate(((1, 4), (3,), (2,))): u = C0 + k; T(f'tl.set("#cd b",{{textContent:"{3 - k}"}},{u:.3f});tl.fromTo("#cd b",{{scale:1.5}},{{scale:1,duration:.22,ease:"power3.out",immediateRender:false}},{u:.3f});'); snd("ref/click.wav", u, 1.0); [T(f'tl.to("#c{j}",{{opacity:.16,scale:.95,duration:.3,ease:"power2.inOut"}},{u + .5:.3f});') for j in out]
T(f'tl.to("#cd",{{opacity:0,scale:.6,duration:.18,ease:"power2.in"}},{C0 + 2.95:.3f});tl.to("#c0",{{borderColor:"{GOLD}",backgroundColor:"rgba(66,52,16,.9)",scale:1.05,duration:.2,ease:"back.out(1.5)"}},{C0 + 2.95:.3f});'); snd("soft/thump.wav", C0 + 2.95, .5); GONE("#c,#wh", P0 + .04)
# 5. the first question
body.append('<div class="sc" id="pp">' + tx("p0", 590, 250, "<b>مَنْ</b> رَبُّكَ؟", "ar hid", 1.5) + tx("p1", 975, 112, "Who is your Lord?") + tx("ps", 1110, 44, "The first question in the grave · Abu Dawud 4753", "src hid") + "</div>"); POP("#p0", L["man-rabbuka"]); IN("#p1", L["p1"]); IN("#ps", L["p1"] + .35); snd("soft/impact.wav", L["man-rabbuka"] - .05, .35, 1.6); GONE("#pp", P2 + .06)
body.append('<div class="sc" id="pf">' + tx("f0", 690, 104, "May Allah keep us") + tx("f1", 810, 230, "FIRM", "g hid") + tx("f2", 1070, 84, "when we’re asked") + tx("f3", 1200, 50, '<span class="pill">Say ameen, and send it to family ➤</span>') + "</div>"); IN("#f0", L["p2"]); POP("#f1", at("p2", "firm")); IN("#f2", at("p2", "when")); IN("#f3", at("p2", "when") + .35); snd("soft/shimmer.wav", P2, .4, 1.6)
F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR,"Noto Sans","Noto Color Emoji",sans-serif;color:{CREAM}}}.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,8,14,.5) 100%),radial-gradient(ellipse 80% 26% at 50% 45%,rgba(4,12,20,.50),rgba(4,12,20,.28) 60%,transparent 100%),linear-gradient(rgba(4,12,20,.40),transparent 22%,transparent 80%,rgba(6,9,12,.45))}}
.t{{position:absolute;left:20px;right:20px;text-align:center;white-space:nowrap;text-shadow:0 5px 0 rgba(4,14,18,.5),0 8px 34px rgba(0,0,0,.75)}}.ar{{font-family:AR;direction:rtl}}.ar b{{color:{GOLD};display:inline-block;font-weight:inherit}}.hid{{opacity:0}}.g{{color:{GOLD}}}.src{{font-family:"Noto Sans",FR,sans-serif;font-weight:700}}
.pill{{display:inline-block;padding:12px 38px 16px;border-radius:60px;background:rgba(8,28,34,.72);border:2px solid rgba(244,192,78,.6)}}
.board{{position:absolute;left:90px;width:900px;top:520px;display:flex;flex-direction:column;gap:16px}}.row{{height:124px;border-radius:34px;background:rgba(10,28,34,.74);border:4px solid rgba(244,192,78,.18);display:flex;align-items:center;padding:0 44px;box-shadow:0 14px 40px rgba(0,0,0,.4)}}.row .en{{font-size:70px;width:270px}}.row .tr{{font:700 46px "Noto Sans",sans-serif;opacity:.75;flex:1;text-align:center;color:#CFE3E0}}.row .aw{{font:92px/1.3 AR;direction:rtl;color:{GOLD};width:290px;text-align:right}}
.dots{{position:absolute;top:530px;left:0;right:0;display:flex;justify-content:center;gap:16px}}.dots i{{width:52px;height:10px;border-radius:6px;background:rgba(255,246,226,.3)}}.dots i.on{{background:{GOLD}}}.cd{{position:absolute;left:460px;top:1265px;width:160px;height:160px;border-radius:50%;border:10px solid {GOLD};background:rgba(8,28,34,.8);text-align:center}}.cd b{{font-size:100px;line-height:136px;display:block}}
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
