#!/usr/bin/env python3
"""k1-kahf: the first ten ayat of al-Kahf and the Dajjāl (owner, 15 Dec 2026; the script and its sources: SCRIPT.md, owner's "Go").
Callum explains (brag-quiz/voice/kahf-lines.json); the Qur'an is only al-Husary's recitation (reciter 12, as in the app): 18:7 and
the dua of 18:10, each word lit as he recites it (api.quran.com segments, brag-quiz/voice/kahf-recite/). A calm night in our dark
teal and gold, Cinzel for titles, Noto Naskh for the Arabic, every move on its word, eased (MOTION-STYLE.md):
  1 hook: the night, a lamp; 10 counts up, ten ayah markers light
  2 سُورَةُ الْكَهْف · Muslim 809 · "recite its opening over him": Muslim 2937
  3 "Scholars explain…": three doors, 1 2 3
  4 One, the truth about Allah: al-Bukhārī 7131; 18:5's last words, "they speak not except a lie"
  5 Two, the world: a garden, rain, coins; 18:7 recited word by word; "an adornment… to test them"; "dust": it crumbles to sand
  6 Three, what to do: the cave, the youths walk in; the dua of 18:10 recited word by word; its meaning
  7 your turn: رَشَدًا, mercy / guidance / the cave? 3-2-1; GUIDANCE
  8 the ask: Friday, the ten markers, comment "done". Then the dark end card.
No shouting (a serious subject). Figures are faceless (owner, 27 Oct).

  python3 brag-quiz/reels/kahf/build.py   then  cd brag-quiz/reels/kahf/out/v && npx -y hyperframes@0.8.153 render -o ../raw.mp4
"""
import json, os, re, shutil, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
V6 = os.path.join(ROOT, "brag-output-v6/composition/assets"); VO = os.path.join(ROOT, "brag-quiz/voice/kahf")
INK, CREAM, GOLD, TEAL, DEEP, RED = "#17262B", "#F6EBD3", "#F2C46B", "#2E7263", "#0b2a2f", "#B4322A"
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
mp3 = lambda n: os.path.join(VO, n + ".mp3")
words = lambda n: json.load(open(os.path.join(VO, n + ".words.json")))
# SHORT=1 (owner, 15 Dec: "a shorter video… don't cut out the key bits"): no 18:7 recitation (Callum still gives its meaning and the
# verse shows), no رَشَدًا quiz, tighter gaps. The hook, both hadith, "scholars explain", the three doors, the dua of 18:10 and the ask stay.
SHORT = os.environ.get("SHORT") == "1"
ORDER = [("h1", 0.3), ("b1", 0.45), ("b2", 0.5), ("d1", 0.6), ("d2", 0.5), ("r7", 0.35), ("d2b", 0.4), ("d3", 0.6), ("r10", 0.35),
         ("d3b", 0.4), ("t1", 0.6), ("b4", 3.7), ("end", 0.7)]                                      # b4 waits for the 3-2-1
if SHORT: ORDER = [(n, round(g * 0.7, 2)) for n, g in ORDER if n not in ("r7", "t1", "b4")]
RECITED = ("r7", "r10")
def spoken(n):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp3(n), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
    e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same")) + 1e-9)
    return np.where(e > -45)[0][-1] / 16000 + 0.05
L, t = {}, 0.0
for n, g in ORDER: t += g; L[n] = round(t, 2); t += spoken(n)
END = round(t + 1.0, 2)
def at(n, key, last=False):
    hits = [s for w, s, e in words(n) if key in re.sub(r"[^a-z0-9]", "", w.lower())]
    assert hits, (n, key)
    return round(L[n] + (hits[-1] if last else hits[0]), 2)
# al-Husary's words: (text, start s in the clip), from api.quran.com segments (r10 starts 12.3 s into 18:10, at rabbanā)
SEG = json.load(open(os.path.join(ROOT, "brag-quiz/voice/kahf-recite/segments.json")))
clean = lambda w: re.sub("[\u06e2\u06ed\u06df\u06da\u06d6-\u06dc]", "", w).strip()
R7 = [(clean(w), s[2] / 1000) for w, s in zip("إِنَّا جَعَلْنَا مَا عَلَى ٱلْأَرْضِ زِينَةًۭ لَّهَا لِنَبْلُوَهُمْ أَيُّهُمْ أَحْسَنُ عَمَلًۭا".split(), SEG["18:7"])]
R10 = [(clean(w), max(0.05, s[2] / 1000 - 12.3)) for w, s in zip("رَبَّنَآ ءَاتِنَا مِن لَّدُنكَ رَحْمَةًۭ وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًۭا".split(), SEG["18:10"][6:])]
R10[0] = (R10[0][0], 0.3)                                   # the published start of rabbanā includes the pause before it

def build():
    out = os.path.join(HERE, "out", "v-short" if SHORT else "v"); a = os.path.join(out, "assets")
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(a)
    shutil.copy(os.path.join(V6, "fonts", "karla-latin-700-normal.woff2"), a)
    shutil.copy(os.path.join(ROOT, "brag-quiz/fonts", "cinzel-latin-700-normal.woff2"), a)
    shutil.copy(os.path.join(ROOT, "brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf"), a)
    shutil.copy(os.path.join(V6, "lib/gsap.min.js"), a)
    for f in ("shimmer.wav", "tick-lo.wav", "thump.wav", "whoosh.wav", "flip.wav", "wind.wav", "drone.wav"): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/soft", f), a)
    for f in ("click.wav", "swoosh.wav", "tap.wav"): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/ref", f), a)
    lv = lambda f: float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    target = lv(mp3("b2"))                                                   # the recitation at Callum's level (the standard)
    for n in L:
        if n in RECITED: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3(n), "-af", f"volume={target - lv(mp3(n)):.1f}dB,alimiter=limit=0.95", os.path.join(a, n + ".mp3")], check=True)
        else: shutil.copy(mp3(n), a)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", os.path.join(a, "drone.wav"), "-af",
                    f"atrim=0:{END},afade=t=in:d=0.8,afade=t=out:st={END - 0.5}:d=0.5", "-c:a", "libmp3lame", "-q:a", "3", os.path.join(a, "bed.mp3")], check=True)
    au = []
    def snd(name, t0, vol, d=None, track=None):
        d = d or dur(os.path.join(a, name))
        au.append(f'<audio id="s{len(au)}" src="assets/{name}" data-start="{max(0, t0):.3f}" data-duration="{d:.3f}" data-volume="{vol:.3f}" data-track-index="{track or 3 + len(au)}"></audio>')
    for n, t0 in L.items(): snd(f"{n}.mp3", t0, 1.0, track=1)
    snd("bed.mp3", 0, 0.06, END, track=2)                                   # a low hum, quieter under the recitation
    js = []; T = js.append
    IN = lambda sel, t, y=40, d=0.5: T(f'tl.fromTo("{sel}", {{opacity:0, y:{y}}}, {{opacity:1, y:0, duration:{d}, ease:"power3.out"}}, {t:.2f});')
    POP = lambda sel, t, s=0.6: T(f'tl.fromTo("{sel}", {{opacity:0, scale:{s}}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.4)"}}, {t:.2f});')
    OUT = lambda sel, t, y=-40: T(f'tl.to("{sel}", {{opacity:0, y:{y}, duration:0.3, ease:"power2.in"}}, {t:.2f});')
    def scene(sel, t0, t1):
        if t0 > 0: T(f'tl.fromTo("{sel}", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.5, ease:"power3.out"}}, {t0:.2f});')
        if t1: T(f'tl.to("{sel}", {{opacity:0, y:-60, duration:0.4, ease:"power2.in"}}, {t1:.2f});'); snd("whoosh.wav", t1 - 0.05, 0.22)
    def count(sel, a0, b0, t, d):
        T(f'(() => {{ const o = {{v:{a0}}}, el = document.querySelector("{sel}"); tl.to(o, {{v:{b0}, duration:{d}, ease:"power2.out", onUpdate:() => el.textContent = Math.round(o.v)}}, {t:.2f}); }})();')
        for k in range(b0 - a0): snd("click.wav", t + d * (1 - (1 - (k + 1) / (b0 - a0)) ** 2) * 0.95, 0.15)
    def light(prefix, ws, t0):                                               # each recited word turns gold as it's said
        for i, (w, s) in enumerate(ws): T(f'tl.to("#{prefix}{i}", {{color:"{GOLD}", duration:0.25, ease:"power2.out"}}, {t0 + s:.2f});')

    # the night lives the whole time: the stars twinkle, the lamp glows
    T(f'tl.fromTo(".tw", {{opacity:0.25}}, {{opacity:1, duration:1.6, yoyo:true, repeat:{int(END / 1.6)}, stagger:{{each:0.3, from:"random"}}, ease:"sine.inOut"}}, 0);')
    T(f'tl.fromTo("#stars", {{x:0}}, {{x:-90, duration:{END:.2f}, ease:"sine.inOut"}}, 0);')

    # 1 · the hook: the lamp, ten markers, 10 counts up
    T(f'tl.fromTo("#glow", {{opacity:0.4, scale:0.9}}, {{opacity:0.9, scale:1.05, duration:1.2, yoyo:true, repeat:{int(END / 1.2)}, ease:"sine.inOut", transformOrigin:"50% 50%"}}, 0);')
    te = at("h1", "ten")
    IN("#ten", te - 0.15, 20); count("#tenn", 0, 10, te, 1.0)
    T(f'tl.fromTo(".mk", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.3, stagger:0.1, ease:"back.out(1.6)"}}, {te:.2f});')
    POP("#which", at("h1", "which") - 0.05, 0.8); snd("tick-lo.wav", at("h1", "which"), 0.35)
    S2 = L["b1"] - 0.2; scene("#s1", 0, S2 - 0.05)
    # 2 · سُورَةُ الْكَهْف · Muslim 809 · Muslim 2937
    scene("#s2", S2, L["b2"] - 0.4)
    POP("#sk", L["b1"] + 0.2, 0.7); snd("shimmer.wav", L["b1"] + 0.2, 0.3, 1.2)
    IN("#m809", at("b1", "kahf") + 0.2, 30); snd("tap.wav", at("b1", "kahf") + 0.2, 0.3)
    IN("#m2937", at("b1", "recite") - 0.1, 30); snd("tap.wav", at("b1", "recite"), 0.3)
    # 3 · "Scholars explain…": three doors
    S3 = L["b2"] - 0.1; scene("#s3", S3, L["d1"] - 0.45)
    IN("#schol", at("b2", "scholars") - 0.1, 20)
    for i in range(3): POP(f"#door{i}", at("b2", "everything") + i * 0.18, 0.7); snd("thump.wav", at("b2", "everything") + i * 0.18, 0.25)
    POP("#ans", at("b2", "answered") - 0.05, 0.8); snd("tick-lo.wav", at("b2", "answered"), 0.35)
    # 4 · One: the truth about Allah
    S4 = L["d1"] - 0.1; scene("#s4", S4, L["d2"] - 0.45)
    POP("#n1", L["d1"], 0.7); snd("tick-lo.wav", L["d1"], 0.4)
    IN("#t1t", at("d1", "truth") - 0.1, 20)
    IN("#bk", at("d1", "claim") - 0.1, 30); snd("tap.wav", at("d1", "claim"), 0.3)
    IN("#a5", at("d1", "four") - 0.1, 40); snd("flip.wav", at("d1", "four"), 0.3)
    T(f'tl.to("#a5 .hl", {{color:"{GOLD}", duration:0.35, ease:"power2.out"}}, {at("d1", "lie") - 0.2:.2f});'); snd("shimmer.wav", at("d1", "lie"), 0.3, 1.0)
    IN("#a5e", at("d1", "lie"), 20)
    # 5 · Two: the world; 18:7 recited; dust
    S5 = L["d2"] - 0.1; scene("#s5", S5, L["d3"] - 0.45)
    POP("#n2", L["d2"], 0.7); snd("tick-lo.wav", L["d2"], 0.4)
    IN("#t2t", at("d2", "world") - 0.1, 20)
    T(f'tl.fromTo(".rain", {{opacity:0, y:-80}}, {{opacity:0.8, y:60, duration:0.9, stagger:0.05, ease:"power1.in"}}, {at("d2", "rain") - 0.1:.2f});')
    T(f'tl.fromTo(".crop", {{scaleY:0}}, {{scaleY:1, duration:0.45, stagger:0.07, ease:"back.out(1.4)", transformOrigin:"50% 100%"}}, {at("d2", "crops") - 0.05:.2f});'); snd("tap.wav", at("d2", "crops"), 0.3)
    T(f'tl.fromTo(".coin", {{opacity:0, y:-120}}, {{opacity:1, y:0, duration:0.4, stagger:0.08, ease:"bounce.out"}}, {at("d2", "treasure") - 0.05:.2f});')
    for k in range(4): snd("tick-lo.wav", at("d2", "treasure") + 0.25 + k * 0.08, 0.2)
    a7 = L["r7"] if "r7" in L else at("d2b", "made") - 0.2                      # short cut: the verse shows as Callum gives its meaning
    T(f'tl.to("#t2t", {{opacity:0, y:-30, duration:0.3, ease:"power2.in"}}, {a7 - 0.3:.2f});')
    IN("#a7", a7 - 0.2, 40)
    if "r7" in L: light("w7", R7, L["r7"])
    else: T(f'tl.to("#a7 span", {{color:"{GOLD}", duration:0.5, stagger:0.08, ease:"power2.out"}}, {a7:.2f});')
    IN("#a7e", at("d2b", "adornment") - 0.2, 20)
    du = at("d2b", "dust")
    T(f'tl.to("#garden", {{opacity:0, y:40, filter:"blur(6px)", duration:0.8, ease:"power2.in"}}, {du - 0.1:.2f});')
    T(f'tl.fromTo("#dust i", {{opacity:0.9, x:0, y:0}}, {{opacity:0, x:(i) => (i % 2 ? 1 : -1) * (60 + i * 22), y:(i) => -60 - (i * 37) % 160, duration:1.2, ease:"power2.out"}}, {du:.2f});')
    snd("wind.wav", du - 0.2, 0.35, 1.6)
    # 6 · Three: what to do; the cave; the dua of 18:10
    S6 = L["d3"] - 0.1; scene("#s6", S6, (L["t1"] if "t1" in L else L["end"]) - 0.45)
    POP("#n3", L["d3"], 0.7); snd("tick-lo.wav", L["d3"], 0.4)
    IN("#t3t", at("d3", "what") - 0.1, 20)
    IN("#cave", at("d3", "young") - 0.5, 40); snd("thump.wav", at("d3", "young") - 0.3, 0.25)   # the cave first, then the youths walk in
    T(f'tl.fromTo(".yth", {{opacity:0, x:-260}}, {{opacity:1, x:0, duration:1.4, stagger:0.25, ease:"power2.out"}}, {at("d3", "young") - 0.2:.2f});')
    T(f'tl.to(".yth", {{opacity:0, scale:0.6, duration:0.8, ease:"power2.in", transformOrigin:"50% 100%"}}, {at("d3", "dua") - 0.4:.2f});')
    T(f'tl.fromTo("#caveglow", {{opacity:0}}, {{opacity:0.8, duration:0.8, ease:"power2.out"}}, {at("d3", "dua") - 0.2:.2f});'); snd("shimmer.wav", at("d3", "dua"), 0.3, 1.2)
    T(f'tl.to("#t3t", {{opacity:0, y:-30, duration:0.3, ease:"power2.in"}}, {L["r10"] - 0.3:.2f});')
    IN("#a10", L["r10"] - 0.2, 40); light("w10", R10, L["r10"])
    IN("#a10e", L["d3b"] - 0.05, 20)
    # 7 · your turn: رَشَدًا · mercy / guidance / the cave? 3-2-1 · GUIDANCE   (not in the short cut)
    if "t1" in L:
        S7 = L["t1"] - 0.1; scene("#s7", S7, L["end"] - 0.45)
        IN("#yt", L["t1"], 20)
        POP("#rw", at("t1", "rashada") - 0.05, 0.7); snd("tick-lo.wav", at("t1", "rashada"), 0.4)
        for i, key in enumerate(("mercy", "guidance", "cave")):
            tk = at("t1", key); POP(f"#op{i}", tk - 0.05, 0.8); snd("tap.wav", tk, 0.3)
        c0 = round(L["t1"] + spoken("t1") + 0.3, 2)
        for k, nm in enumerate(("3", "2", "1")):
            T(f'tl.set("#cd", {{textContent:"{nm}", opacity:1}}, {c0 + k:.2f});'); T(f'tl.fromTo("#cd", {{scale:1.4}}, {{scale:1, duration:0.35, ease:"power3.out"}}, {c0 + k:.2f});')
            snd("click.wav", c0 + k, 0.45)
        T(f'tl.to("#cd", {{opacity:0, duration:0.2, ease:"power2.in"}}, {L["b4"] - 0.1:.2f});')
        gd = L["b4"]
        T(f'tl.to("#op1", {{backgroundColor:"{GOLD}", scale:1.08, duration:0.3, ease:"back.out(1.4)"}}, {gd:.2f});')
        T(f'tl.to(["#op0", "#op2"], {{opacity:0.3, duration:0.3, ease:"power2.in"}}, {gd:.2f});'); snd("shimmer.wav", gd, 0.4, 1.2)
        IN("#way", at("b4", "right") - 0.1, 20)
    # 8 · the ask: Friday, the ten markers, comment "done"
    S8 = L["end"] - 0.1; scene("#s8", S8, None)
    POP("#fri", at("end", "friday") - 0.1, 0.7); snd("flip.wav", at("end", "friday"), 0.35)
    mm = at("end", "memorise")
    T(f'tl.fromTo(".mk2", {{opacity:0.2}}, {{opacity:1, color:"{GOLD}", duration:0.2, stagger:0.12, ease:"power2.out"}}, {mm:.2f});')
    for k in range(10): snd("tap.wav", mm + k * 0.12, 0.15)
    POP("#done", at("end", "comment") - 0.05, 0.7); snd("tick-lo.wav", at("end", "comment"), 0.45)
    T(f'tl.fromTo("#arr", {{opacity:0, y:0}}, {{opacity:1, y:18, duration:0.4, yoyo:true, repeat:3, ease:"sine.inOut"}}, {at("end", "comment") + 0.3:.2f});')

    # captions: Callum's line, word by word, at the bottom (none over the recitation: the verse itself is lit instead)
    caps = ""; k = 0
    for n in L:
        if n in RECITED: continue
        ws = words(n); chunk = []
        for i, (w, s, e) in enumerate(ws):
            chunk.append((w, s))
            if w[-1] in ",.:?!" or len(chunk) >= 6 or i + 1 == len(ws):
                nxt = L[n] + ws[i + 1][1] if i + 1 < len(ws) else L[n] + e + 0.4
                caps += f'<div class="cap" id="cp{k}">' + " ".join(f'<span id="cp{k}w{j}">{x}</span>' for j, (x, _) in enumerate(chunk)) + "</div>"
                T(f'tl.set("#cp{k}", {{opacity:1}}, {L[n] + chunk[0][1] - 0.02:.2f});')
                for j, (x, s0) in enumerate(chunk): T(f'tl.fromTo("#cp{k}w{j}", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.2, ease:"power3.out"}}, {L[n] + s0:.2f});')
                T(f'tl.to("#cp{k}", {{opacity:0, duration:0.15, ease:"power2.in"}}, {nxt - 0.18:.2f});'); k += 1; chunk = []

    rng = np.random.default_rng(7)
    stars = "".join(f'<circle class="tw" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff6dc"/>' for x, y, r in
                    zip(rng.uniform(0, 1200, 90), rng.uniform(0, 1150, 90), rng.uniform(1, 3.2, 90)))
    fig = lambda x, y, s, c, cls="": (f'<g class="{cls}"><g transform="translate({x},{y}) scale({s})"><path d="M-44 0 C -40 -80 -32 -126 0 -140 C 32 -126 40 -80 44 0 Z" fill="{c}"/>'
                                      f'<circle cx="0" cy="-160" r="26" fill="{c}"/></g></g>')
    marker = lambda cls, i: f'<span class="{cls}">{i}</span>'       # numbered gold rings (the ۝ glyph overlapped itself)
    ayah = lambda id, ws, pre: f'<div class="ay" id="{id}">' + " ".join(f'<span id="{pre}{i}">{w}</span>' for i, (w, s) in enumerate(ws)) + "</div>"
    card = lambda id, top, inner: f'<div class="card" id="{id}" style="top:{top}px">{inner}</div>'
    opts = "".join(f'<div class="op" id="op{i}"><span>{w}</span></div>' for i, w in enumerate(("mercy", "guidance", "the cave")))
    crops = "".join(f'<path class="crop" d="M{x} 1180 C {x - 18} 1120 {x - 6} 1080 {x} 1040 C {x + 6} 1080 {x + 18} 1120 {x} 1180 Z" fill="#3f8f62"/>' for x in range(250, 860, 60))
    rain = "".join(f'<path class="rain" d="M{x} {y} l -8 30" stroke="#9fd3e0" stroke-width="4" stroke-linecap="round"/>' for x, y in zip(rng.uniform(220, 880, 26), rng.uniform(820, 980, 26)))
    coins = "".join(f'<g class="coin"><circle cx="{x}" cy="{y}" r="22" fill="{GOLD}" stroke="#a37a2c" stroke-width="5"/></g>' for x, y in ((420, 1205), (470, 1215), (520, 1200), (600, 1212), (650, 1204), (700, 1214)))
    dust = "".join('<i style="position:absolute;left:530px;top:1120px;width:26px;height:26px;border-radius:50%;background:#c9a46e;opacity:0"></i>' for _ in range(14))
    css = f"""
@font-face {{ font-family:"CZ"; src:url("assets/cinzel-latin-700-normal.woff2"); }}
@font-face {{ font-family:"AM"; src:url("assets/NotoNaskhArabic-Bold.ttf"); }}
@font-face {{ font-family:"KA"; src:url("assets/karla-latin-700-normal.woff2"); }}
* {{ margin:0; box-sizing:border-box; }} html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:linear-gradient(#04141a 0%, #0b2a2f 45%, #12464b 78%, #1b5a5c 100%); font-family:KA; color:{CREAM}; }}
#cam {{ position:absolute; inset:0; }}
svg.full {{ position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:visible; }}
.sc {{ position:absolute; inset:0; opacity:0; }} #s1 {{ opacity:1; }}
.t {{ position:absolute; left:0; right:0; text-align:center; opacity:0; }}
.cz {{ font-family:CZ; letter-spacing:.06em; color:{GOLD}; text-shadow:0 4px 0 #07343a, 0 10px 30px rgba(0,0,0,.6); }}
.am {{ font-family:AM; direction:rtl; color:{CREAM}; text-shadow:0 6px 24px rgba(0,0,0,.6); line-height:1.5; }}
.pill {{ display:inline-block; padding:8px 30px; border-radius:999px; background:rgba(4,20,26,.8); border:2px solid rgba(242,196,107,.6); color:{CREAM}; }}
.cap {{ position:absolute; left:70px; right:70px; top:1590px; text-align:center; font-size:50px; line-height:1.2; color:#fff; text-shadow:0 3px 0 rgba(0,0,0,.55), 0 0 18px rgba(0,0,0,.5); opacity:0; }}
.cap span {{ display:inline-block; opacity:0; }}
.card {{ position:absolute; left:110px; right:110px; padding:26px 30px 22px; border-radius:20px; background:#f3e9d2; color:{INK}; text-align:center; opacity:0;
  box-shadow:0 24px 50px rgba(0,0,0,.45), inset 0 0 0 6px #e3cf9f, inset 0 0 0 9px {TEAL}; }}
.card .ee {{ font-family:CZ; font-size:40px; color:{TEAL}; }} .card small {{ display:block; font-size:28px; color:#5d6b66; margin-top:8px; }} .card b {{ font-size:46px; }}
.ay {{ position:absolute; left:60px; right:60px; text-align:center; font-family:AM; direction:rtl; font-size:66px; line-height:1.9; color:{CREAM}; opacity:0; text-shadow:0 4px 20px rgba(0,0,0,.6); }}
.ay span {{ display:inline-block; }}
.mk, .mk2 {{ display:inline-grid; place-items:center; width:72px; height:72px; margin:0 5px; border-radius:50%; border:4px solid {GOLD}; font-family:CZ; font-size:30px; color:{CREAM}; }}
.op {{ width:600px; margin:18px auto 0; padding:18px 30px; border-radius:24px; background:rgba(246,235,211,.95); color:{INK}; font-family:CZ; font-size:48px; text-align:center; opacity:0; box-shadow:0 14px 30px rgba(0,0,0,.35); }}
#cd {{ position:absolute; left:0; right:0; top:1280px; text-align:center; font-family:CZ; font-size:140px; color:{GOLD}; opacity:0; }}
.door {{ position:absolute; top:760px; width:230px; height:380px; border-radius:115px 115px 12px 12px; background:linear-gradient(#123c42,#0a2a2f); border:6px solid {GOLD}; opacity:0; display:grid; place-items:center; font-family:CZ; font-size:110px; color:{GOLD}; }}
.num {{ position:absolute; top:220px; left:0; right:0; text-align:center; opacity:0; }}
.num span {{ display:inline-grid; place-items:center; width:120px; height:120px; border-radius:50%; border:5px solid {GOLD}; font-family:CZ; font-size:70px; color:{GOLD}; }}
#logo {{ position:absolute; top:70px; left:0; right:0; display:flex; justify-content:center; gap:12px; align-items:center; z-index:5; }}
#logo .tile {{ position:relative; width:58px; height:58px; border-radius:16px; background:{CREAM}; display:grid; place-items:center; }}
#logo .tile span {{ font-family:AM; font-size:34px; color:{INK}; margin-top:-4px; }} #logo .tile em {{ position:absolute; right:9px; top:8px; width:9px; height:9px; border-radius:50%; background:{RED}; }}
#logo b {{ font-family:AM; font-size:40px; color:{CREAM}; }}
"""
    body = f"""<div id="cam">
<svg class="full" viewBox="0 0 1080 1920"><g id="stars">{stars}</g>
 <path d="M985 150 A 38 38 0 1 0 1012 210 A 30 30 0 1 1 985 150 Z" fill="#f3ead8" opacity=".9"/>
 <path d="M-50 1500 C 200 1400 380 1460 560 1420 C 760 1380 900 1430 1130 1400 L 1130 1920 L -50 1920 Z" fill="#07262a"/>
 <path d="M-50 1640 C 260 1570 520 1650 760 1600 C 920 1570 1040 1600 1130 1590 L 1130 1920 L -50 1920 Z" fill="#041a1e"/>
</svg>
<div id="logo"><span class="tile"><span>ر</span><em></em></span><b>رَفِيق</b></div>
<div class="sc" id="s1">
 <svg class="full" viewBox="0 0 1080 1920"><circle id="glow" cx="540" cy="760" r="260" fill="#f2c46b" opacity=".5" style="filter:blur(60px)"/>
  <g transform="translate(540,760)"><path d="M-60 40 L 60 40 L 40 110 L -40 110 Z" fill="#a37a2c"/><path d="M-50 40 C -50 -40 50 -40 50 40 Z" fill="#ffe7b0" opacity=".9"/>
   <path d="M0 -40 C 12 -70 -8 -80 0 -110 C 14 -80 26 -60 0 -40 Z" fill="#ffd27a"/><path d="M-30 110 L 30 110 L 0 140 Z" fill="#a37a2c"/></g></svg>
 <div class="t cz" id="ten" style="top:250px;font-size:90px"><b id="tenn" style="font-size:200px">0</b><br>AYAT</div>
 <div class="t" id="mks" style="top:1000px;opacity:1">{''.join(marker('mk', i) for i in range(1, 11))}</div>
 <div class="t cz" id="which" style="top:1220px;font-size:66px;color:{CREAM}">WHICH TEN?</div>
</div>
<div class="sc" id="s2">
 <div class="t am" id="sk" style="top:240px;font-size:150px;color:{GOLD}">سُورَةُ الْكَهْف</div>
 {card("m809", 640, '<div class="ee">“Whoever memorises ten ayat from the beginning of Sūrat al-Kahf will be protected from the Dajjāl.”</div><small>Ṣaḥīḥ Muslim 809</small>')}
 {card("m2937", 1070, '<div class="ee">“Whoever of you meets him, let him recite over him the opening ayat of Sūrat al-Kahf.”</div><small>Ṣaḥīḥ Muslim 2937</small>')}
</div>
<div class="sc" id="s3">
 <div class="t cz" id="schol" style="top:250px;font-size:72px;line-height:1.2;color:{CREAM}">WHAT THE SCHOLARS<br>EXPLAIN</div>
 <div class="door" id="door0" style="left:90px">1</div><div class="door" id="door1" style="left:425px">2</div><div class="door" id="door2" style="left:760px">3</div>
 <div class="t" id="ans" style="top:1250px"><span class="pill" style="font-size:44px">each one answered in the first ten</span></div>
</div>
<div class="sc" id="s4">
 <div class="num" id="n1"><span>1</span></div>
 <div class="t cz" id="t1t" style="top:380px;font-size:70px">THE TRUTH ABOUT ALLAH</div>
 <div class="t" id="bk" style="top:520px"><span class="pill" style="font-size:32px">“he is one-eyed, and your Lord is not one-eyed” · al-Bukhārī 7131</span></div>
 {card("a5", 760, '<div class="am" style="font-size:72px;color:' + INK + ';text-shadow:none">… <span class="hl">إِن يَقُولُونَ إِلَّا كَذِبًا</span></div><small>al-Kahf 18:5</small>')}
 <div class="t cz" id="a5e" style="top:1080px;font-size:54px;color:{CREAM}">“they speak not except a lie”</div>
</div>
<div class="sc" id="s5">
 <div class="num" id="n2"><span>2</span></div>
 <div class="t cz" id="t2t" style="top:380px;font-size:70px">THE WORLD</div>
 <svg class="full" viewBox="0 0 1080 1920"><g id="garden">{rain}{crops}{coins}</g></svg>{dust}
 {ayah("a7", R7, "w7").replace('class="ay"', 'class="ay" style="top:330px"')}
 <div class="t cz" id="a7e" style="top:700px;font-size:46px;line-height:1.3;color:{CREAM}">“We made what is on the earth an adornment for it,<br>to test them”<br><small style="font-family:KA;font-size:30px;color:#bcd">al-Kahf 18:7</small></div>
</div>
<div class="sc" id="s6">
 <div class="num" id="n3"><span>3</span></div>
 <div class="t cz" id="t3t" style="top:380px;font-size:70px">WHAT TO DO</div>
 <svg class="full" viewBox="0 0 1080 1920" id="cave" style="opacity:0">
  <path d="M120 1420 C 160 1060 360 900 540 900 C 720 900 920 1060 960 1420 Z" fill="#3a3530"/>
  <path d="M330 1420 C 350 1200 440 1100 540 1100 C 640 1100 730 1200 750 1420 Z" fill="#0a0c0d"/>
  <ellipse id="caveglow" cx="540" cy="1300" rx="160" ry="110" fill="#f2c46b" opacity="0" style="filter:blur(30px)"/>
  {fig(470, 1420, 0.7, "#0a1416", "yth")}{fig(540, 1420, 0.75, "#0a1416", "yth")}{fig(610, 1420, 0.68, "#0a1416", "yth")}
 </svg>
 {ayah("a10", R10, "w10").replace('class="ay"', 'class="ay" style="top:300px"')}
 <div class="t cz" id="a10e" style="top:620px;font-size:46px;line-height:1.3;color:{CREAM}">“Our Lord, grant us from Yourself mercy, and prepare<br>for us from our affair right guidance.”<br><small style="font-family:KA;font-size:30px;color:#bcd">al-Kahf 18:10</small></div>
</div>
<div class="sc" id="s7">
 <div class="t cz" id="yt" style="top:220px;font-size:72px">YOUR TURN</div>
 <div class="t am" id="rw" style="top:330px;font-size:200px;color:{GOLD}">رَشَدًا</div>
 <div id="ops" style="position:absolute;left:0;right:0;top:760px">{opts}</div>
 <div id="cd">3</div>
 <div class="t cz" id="way" style="top:1180px;font-size:58px;color:{CREAM}">THE RIGHT WAY THROUGH</div>
</div>
<div class="sc" id="s8">
 <div class="t" id="fri" style="top:260px"><div style="display:inline-block;width:360px;border-radius:24px;overflow:hidden;background:{CREAM};box-shadow:0 20px 40px rgba(0,0,0,.45)">
  <div style="background:{TEAL};color:{CREAM};font-family:CZ;font-size:44px;padding:14px 0">FRIDAY</div><div class="am" style="color:{INK};text-shadow:none;font-size:90px;padding:10px 0">الْجُمُعَة</div></div></div>
 <div class="t cz" style="top:640px;font-size:60px;line-height:1.25;color:{CREAM};opacity:1">READ AL-KAHF<br>MEMORISE THE FIRST TEN</div>
 <div class="t" style="top:880px;opacity:1">{''.join(marker('mk2', i) for i in range(1, 11))}</div>
 <div class="t" id="done" style="top:1100px"><span class="pill" style="font-size:52px;background:{TEAL}">comment “done” ✅</span></div>
 <div class="t" id="arr" style="top:1210px;font-size:90px">👇</div>
</div>
{caps}</div>"""
    open(os.path.join(out, "index.html"), "w").write(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><title>kahf</title>
<script src="assets/gsap.min.js"></script><style>{css}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{END}">
{body}
{chr(10).join(au)}
</div><script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;</script></body></html>
""")
    print("built", END, "s,", len(au), "sounds;", {k: float(v) for k, v in L.items()})

if __name__ == "__main__":
    build()
