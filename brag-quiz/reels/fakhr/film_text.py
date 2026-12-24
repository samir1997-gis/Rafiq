#!/usr/bin/env python3
"""h13-fakhr (#404): the voice (Ibn ʿUthaymīn, Sharḥ Riyāḍ al-Ṣāliḥīn, tape 02a part 5 from 1:24.5, alathar.net coid=213173), its words and the sound.
  python3 film_text.py            → out/times.json, text.html, audio.wav
  python3 film_text.py --join out.mp4 [--draft]   lays the words over film.py's frames"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True); FPS, SR = 24, 48000
CREAM, GOLD, INK, RED = "#FFF6E2", "#F4C04E", "#14232A", "#E5482F"; START, END, TOP = .55, 22.0, 242                      # START: where the reel begins in uthaymeen-raw.wav; TOP: the words start below the bar Instagram lays over the top
# shot, Arabic size, (Arabic word, second it is said)…, English rows of (words, size, colour, the Arabic word each row comes with)
LINES = [("wealth", 156, [("لا", .09), ("تَفْتَخِرْ", .93), ("بِمالِكَ", 1.39)], [("Don’t be proud of", 100, "", 0), ("your WEALTH", 146, "g", 2)]),
 ("beauty", 158, [("وَلا", 2.43), ("بِجَمالِكَ", 3.05)], [("or your", 104, "", 0), ("BEAUTY", 168, "g", 1)]),
 ("body", 158, [("وَلا", 3.91), ("بِبَدَنِكَ", 4.79)], [("or your", 104, "", 0), ("BODY", 168, "g", 1)]),
 ("children", 158, [("وَلا", 5.55), ("بِأَوْلادِكَ", 6.31)], [("or your", 104, "", 0), ("CHILDREN", 168, "g", 1)]),
 ("palace", 158, [("وَلا", 7.29), ("بِقُصورِكَ", 7.95)], [("or your", 104, "", 0), ("PALACES", 168, "g", 1)]),
 ("car", 158, [("وَلا", 8.85), ("بِسَيّاراتِكَ", 9.45)], [("or your", 104, "", 0), ("CARS", 168, "g", 1)]),
 ("world", 94, [("وَلا", 10.37), ("بِشَيْءٍ", 10.63), ("مِنْ", 11.07), ("هٰذِهِ", 11.17), ("الدُّنْيا", 11.43), ("أَبَداً", 11.85)], [("or ANYTHING in this world", 78, "", 1), ("EVER.", 200, "r", 5)]),
 ("but", 98, [("إِنَّما", 13.43), ("إِذا", 14.05), ("وَفَّقَكَ", 15.19), ("اللهُ", 15.79), ("لِلتَّقْوى", 16.09)], [("But if", 84, "", 0), ("Allah grants you", 88, "", 2), ("TAQWA", 160, "g", 4), ("being mindful of Allah", 50, "", 4.5)]),
 ("dawn", 108, [("فَهٰذا", 17.47), ("مِنْ", 18.41), ("فَضْلِ", 18.61), ("اللهِ", 18.93), ("عَلَيْكَ", 19.13)], [("then that is from", 104, "", 0), ("Allah’s favour on you.", 92, "g", 2)]),
 ("praise", 150, [("فَاحْمَدِ", 19.73), ("اللهَ", 20.13), ("عَلَيْهِ", 20.33)], [("So praise Him for it.", 104, "", 0)])]
snap = lambda t: round(round(t * FPS) / FPS, 4)
SHOTS = [[k, 0 if i == 0 else snap(w[0][1] - .06)] for i, (k, _, w, _) in enumerate(LINES) if k != "praise"]; AT = {k: {i: x for i, (_, x) in enumerate(w)} for k, _, w, _ in LINES}
json.dump({"shots": SHOTS, "end": END, "taqwa": AT["but"][4], "ever": AT["world"][5]}, open(os.path.join(OUT, "times.json"), "w"))
js, snds, body = [], [], []; T = js.append
def snd(f, t, v, d=None): snds.append((os.path.join(ROOT, "brag-quiz/sfx", f), max(0, t), v, d))
def IN(s, t, y=30, d=.42): T(f'tl.fromTo("{s}",{{opacity:0,y:{y},filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{max(0, t):.3f});')
def POP(s, t): T(f'tl.fromTo("{s}",{{opacity:0,scale:.62}},{{opacity:1,scale:1,duration:.42,ease:"back.out(1.5)"}},{max(0, t):.3f});')
for i, (k, size, ws, rows) in enumerate(LINES):
    first = i == 0; ar = " ".join(f'<span class="w{"" if first else " hid"}" id="a{i}{j}">{w}</span>' for j, (w, _) in enumerate(ws)); y = TOP + size * 1.54; h = ""
    for q, (w, z, c, _) in enumerate(rows): h += f'<div class="t {c}{"" if first else " hid"}" id="e{i}{q}" style="top:{y:.0f}px;font-size:{z}px">{w}</div>'; y += z * 1.10 + 6
    body.append(f'<div class="sc" id="s{i}"><div class="t ar" style="top:{TOP}px;font-size:{size}px">{ar}</div>{h}</div>')
    for j, (_, t) in enumerate(ws):
        if not first: IN(f"#a{i}{j}", t - .05, 24)
        T(f'tl.fromTo("#a{i}{j}",{{color:"{CREAM}"}},{{color:"{GOLD}",duration:.14,ease:"power2.out",immediateRender:false}},{t:.3f});')
        if j + 1 < len(ws): T(f'tl.to("#a{i}{j}",{{color:"{CREAM}",duration:.2,ease:"power2.inOut"}},{max(t + .15, ws[j + 1][1]):.3f});')
    for q, (_, z, c, j) in enumerate(rows):
        t = AT[k][int(j)] + (.55 if j % 1 else 0)
        if first: T(f'tl.fromTo("#e{i}{q}",{{scale:1}},{{scale:1.07,duration:.16,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{t:.3f});')
        elif c: POP(f"#e{i}{q}", t - .04)
        else: IN(f"#e{i}{q}", t - .04)
    if i + 1 < len(LINES): out = LINES[i + 1][2][0][1] - .06; out = min(out, ws[-1][1] + 1.35) if k == "world" else out; T(f'tl.to("#s{i}",{{opacity:0,y:-46,duration:.16,ease:"power2.in"}},{out - .16:.3f});')
# sound: one soft whoosh per scene, sand falling as each thing goes, a low thump on "ever", a shimmer on taqwa
E_ = [x for _, x in SHOTS] + [END]; GO = dict(wealth=1.10, beauty=.50, body=.66, children=.72, palace=.52, car=.50); DUST = []
for i, (k, t) in enumerate(SHOTS):
    if i: snd("soft/whoosh.wav", t - .14, .30)
    if k in GO: DUST.append((t + GO[k], .9, .5))
DUST.append((AT["world"][5] - .15, 2.0, 1.0)); snd("soft/impact.wav", AT["world"][5], .55, 1.8); snd("soft/rumble.wav", AT["world"][5], .35, 1.5); snd("soft/shimmer.wav", AT["but"][4], .50, 2.2); snd("soft/impact.wav", AT["but"][4], .22, 1.4); snd("soft/shimmer.wav", AT["dawn"][0], .35, 2.4)
F = lambda p: "file://" + os.path.join(ROOT, p)
css = f"""@font-face{{font-family:FR;src:url("{F('brag-quiz/fonts/fredoka-latin-700-normal.woff2')}")}}@font-face{{font-family:AR;src:url("{F('brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf')}")}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:FR;color:{CREAM}}}.sc,.fx{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#vig{{background:radial-gradient(ellipse 85% 70% at 50% 52%,transparent 55%,rgba(3,10,14,.5) 100%),linear-gradient(rgba(5,16,22,.62),transparent 44%,transparent 74%,rgba(8,12,12,.5))}}
.t{{position:absolute;left:30px;right:30px;text-align:center;line-height:1.08;white-space:nowrap;text-shadow:0 5px 0 rgba(4,14,18,.5),0 10px 40px rgba(0,0,0,.7)}}.ar{{font-family:AR;direction:rtl;line-height:1.55}}.w{{display:inline-block}}.hid{{opacity:0}}.g{{color:{GOLD}}}.r{{color:{RED}}}
#logo{{position:absolute;top:158px;left:0;right:0;display:flex;justify-content:center;gap:14px;align-items:center;direction:ltr}}#logo div{{position:relative;width:58px;height:58px;border-radius:16px;background:{CREAM};color:{INK};font:38px/50px AR;text-align:center}}#logo em{{position:absolute;right:9px;top:8px;width:9px;height:9px;border-radius:50%;background:#B4322A}}#logo b{{font:44px/58px AR;text-shadow:0 2px 12px rgba(0,0,0,.6)}}
#src{{top:1540px;font-size:46px}}#src span{{font-family:AR}}"""
html = f"""<div class="fx" id="vig"></div><div id="logo"><div>ر<em></em></div><b>رَفِيق</b></div>{''.join(body)}<div class="t" id="src">Shaykh Ibn Uthaymeen <span>رحمه الله</span></div>"""
GRADE = "scale=1080:1920:flags=lanczos,unsharp=5:5:.45:3:3:0,noise=alls=5:allf=t"
def words(a):
    from playwright.sync_api import sync_playwright
    d = os.path.join(OUT, "text"); os.makedirs(d, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"]); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.on("pageerror", lambda e: print("PAGE ERROR", e)); pg.goto("file://" + os.path.join(OUT, "text.html")); pg.evaluate("document.fonts.ready.then(()=>frame(0))"); pg.wait_for_timeout(400)
        for t in pg.evaluate("[...document.querySelectorAll('.t')].filter(e=>{const r=document.createRange();r.selectNodeContents(e);const b=r.getBoundingClientRect();return b.left<24||b.right>1056}).map(e=>e.textContent)") if a[0] == 0 else []: print("TOO WIDE", t)
        for f in range(*a): pg.evaluate(f"frame({f / FPS:.5f})"); pg.screenshot(path=os.path.join(d, f"t{f:05d}.png"), omit_background=True)
        b.close()
def load(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def lufs(x): return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=np.concatenate([x] * 3).tobytes(), capture_output=True).stderr.decode())[-1])
def sound():
    n = int(END * SR); v = load(os.path.join(ROOT, "brag-quiz/voice/fakhr/uthaymeen-raw.wav"), "highpass=f=85,afftdn=nr=10:nf=-38,equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.1:g=3")[int(START * SR):]; last = int(21.25 * SR); v = v[:last]; v[:480] *= np.linspace(0, 1, 480); v[-7200:] *= np.linspace(1, 0, 7200); v *= 10 ** ((-17 - lufs(v)) / 20); vo, fx = np.zeros(n + 3 * SR, np.float32), np.zeros(n + 3 * SR, np.float32); vo[:len(v)] = v
    r = np.random.default_rng(1)
    for t, d, g in DUST:                                                              # sand: thin noise in small grains
        m = int((d + .8) * SR); x = r.normal(0, 1, m); X = np.fft.rfft(x); q = np.fft.rfftfreq(m, 1 / SR); X *= (q / 3500) / (1 + (q / 3500) ** 2) ** 1.2; x = np.fft.irfft(X, m); x /= np.abs(x).max(); gr = np.interp(np.arange(m), np.arange(0, m + 400, 400), r.random(len(range(0, m + 400, 400))) ** 2); u = np.arange(m) / m; i = int(t * SR); fx[i:i + m] += (x * (.35 + gr) * np.sin(np.pi * u ** .6) ** 1.5 * .16 * g)[:len(fx) - i].astype(np.float32)
    for f, t0, vv, d in snds: x = load(f); x = x[:int(d * SR)] if d else x; m = min(len(x), 2400); x[-m:] *= np.linspace(1, 0, m); i = int(t0 * SR); j = min(len(fx), i + len(x)); fx[i:j] += x[:j - i] * vv * .5
    bed = np.resize(load(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3")), n) * .07 + np.resize(load(os.path.join(ROOT, "brag-quiz/sfx/soft/wind.wav")), n) * .09; y = vo[:n] + fx[:n] + bed; f = int(.3 * SR); y[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={-15.7 - lufs(y):.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60", "-ar", str(SR), "-ac", "2", os.path.join(OUT, "audio.wav")], input=y.astype(np.float32).tobytes(), check=True)
if __name__ == "__main__" and "--join" in sys.argv:
    from concurrent.futures import ProcessPoolExecutor
    D = "--draft" in sys.argv; n = round(END * FPS); miss = [f for f in range(0, n, 2 if D else 1) if not os.path.exists(os.path.join(OUT, "draft" if D else "", f"f{f:05d}.png"))]; assert not miss, f"{len(miss)} frames missing, first {miss[0]}"
    with ProcessPoolExecutor(4) as ex: list(ex.map(words, [(i, min(n, i + 44)) for i in range(0, n, 44)]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-framerate", str(FPS / 2), "-pattern_type", "glob", "-i", os.path.join(OUT, "draft", "f*.png")] if D else ["-framerate", str(FPS), "-i", os.path.join(OUT, "f%05d.png")]), "-framerate", str(FPS), "-i", os.path.join(OUT, "text", "t%05d.png"), "-i", os.path.join(OUT, "audio.wav"), "-filter_complex", f"[0]{GRADE}[a];[a][1]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-frames:v", str(n), "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[sys.argv.index("--join") + 1]], check=True); print("joined", n)
elif __name__ == "__main__":
    gs = open(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js")).read(); open(os.path.join(OUT, "text.html"), "w").write(f"""<!doctype html><meta charset=utf-8><style>{css}</style>{html}<script>{gs}</script><script>const tl=gsap.timeline({{paused:true}});{"".join(js)}window.frame=t=>{{tl.seek(t,false)}};</script>"""); sound(); print("built", END, SHOTS)
