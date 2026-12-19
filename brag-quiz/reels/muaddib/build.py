#!/usr/bin/env python3
"""h6-muaddib, the story of a word, Dune edition #2 (owner, 15 Dec 2026: "do another post related to Dune", the week Dune: Part Three
(Dune Messiah) comes out; h3-lisan reached 7k views). The lines in brag-quiz/voice/muaddib-lines.json told on the same cinematic dusk
desert as h3-lisan (#303), Cinzel for the titles and Amiri for the Arabic, every move on its word, eased (MOTION-STYLE.md):
  1 "Everyone calls Paul Muad'Dib… something nobody expects": robed figures on the ridge, MUAD'DIB turns into مُؤَدِّب on "Arabic"
  2 مُؤَدِّب (Rafiq) · "the muad'dib is a little desert mouse… Paul takes its name": a jerboa hops across the dune, PAUL → MUAD'DIB
  3 "a mu'addib is a teacher… adab… how to carry yourself": TEACHER, a teacher with a book and a pupil, أَدَب
  4 "In Baghdad, the caliphs hired a mu'addib… Harun al-Rashid's princes… al-Kisa'i": the Round City is drawn, the year counts to 786
  5 "And Frank Herbert knew… the instructor of boys": the novel (1965), the quote card with the mouse
  6 your turn: أَدَب (Rafiq): manners / books / both? 3-2-1; "BOTH!" (the one slam): good manners and literature
  7 the ask: Usul or Shai-Hulud? Then the cream end card.
No clip from the film, no Dune logo or the film's font (as #303). Figures are faceless (owner, 27 Oct). The hook won a TypeSafe check
(tools/typesafe-exp/muaddib_hook.py). Herbert's "instructor of boys" is the Fremen's own gloss of muad'dib in the novel.

  python3 brag-quiz/reels/muaddib/build.py    then  cd brag-quiz/reels/muaddib/out/v && npx -y hyperframes@0.8.153 render -o ../raw.mp4
"""
import json, os, re, shutil, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
V6 = os.path.join(ROOT, "brag-output-v6/composition/assets"); VO = os.path.join(ROOT, "brag-quiz/voice/muaddib")
INK, CREAM, GOLD, SAND, RUST, TEAL, RED = "#17262B", "#F6EBD3", "#F2C46B", "#E7B07A", "#8A3B16", "#2E7263", "#B4322A"
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
mp3 = lambda n: os.path.join(VO, n + ".mp3")
def words(n):
    ws = json.load(open(os.path.join(VO, n + ".words.json")))
    return [(w[0], w[1], w[2] if len(w) > 2 else (ws[i + 1][1] if i + 1 < len(ws) else w[1] + 0.45)) for i, w in enumerate(ws)]
ORDER = [("h1", 0.3), ("word", 0.35), ("b1", 0.3), ("b2", 0.4), ("b3", 0.45), ("b3b", 0.4), ("t1", 0.55), ("adab", 0.3), ("b4", 3.6),
         ("end", 0.7)]                                                                           # b4 waits for the 3-2-1
ARABIC = ("word", "adab")
def spoken(n):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp3(n), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
    e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same")) + 1e-9)
    return np.where(e > -45)[0][-1] / 16000 + 0.05
L, t = {}, 0.0
for n, g in ORDER: t += g; L[n] = round(t, 2); t += spoken(n)
END = round(t + 0.9, 2)
TEXT = {x["file"]: x["text"] for x in json.load(open(VO + "-lines.json"))}
def at(n, key, last=False):
    hits = [s for w, s, e in words(n) if key in re.sub(r"[^a-z0-9']", "", w.lower())]
    if hits: return round(L[n] + (hits[-1] if last else hits[0]), 2)
    tx = TEXT[n].lower(); i = tx.rfind(key) if last else tx.find(key)        # not heard as written: place it by its share of the line
    assert i >= 0, (n, key)
    return round(L[n] + spoken(n) * i / len(tx), 2)

def build():
    out = os.path.join(HERE, "out", "v"); a = os.path.join(out, "assets")
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(a)
    for f in ("karla-latin-700-normal.woff2",): shutil.copy(os.path.join(V6, "fonts", f), a)
    for f in ("cinzel-latin-700-normal.woff2",): shutil.copy(os.path.join(ROOT, "brag-quiz/fonts", f), a)
    shutil.copy(os.path.join(ROOT, "brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf"), a)   # Amiri's web subset lifts the marks of مُؤَدِّب off the word
    shutil.copy(os.path.join(V6, "lib/gsap.min.js"), a)
    for f in ("shimmer.wav", "tick-lo.wav", "thump.wav", "whoosh.wav", "flip.wav", "impact.wav", "wind.wav"): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/soft", f), a)
    for f in ("click.wav", "swoosh.wav", "tap.wav"): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/ref", f), a)
    lv = lambda f: float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    target = lv(mp3("b4"))                                                   # Rafiq's Arabic level with Callum (the standard)
    for n in L:
        if n in ARABIC: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3(n), "-af", f"volume={target - lv(mp3(n)):.1f}dB,alimiter=limit=0.95", os.path.join(a, n + ".mp3")], check=True)
        else: shutil.copy(mp3(n), a)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", os.path.join(a, "wind.wav"), "-af",
                    f"atrim=0:{END},afade=t=in:d=0.6,afade=t=out:st={END - 0.4}:d=0.4", "-c:a", "libmp3lame", "-q:a", "3", os.path.join(a, "bed.mp3")], check=True)
    au = []
    def snd(name, t0, vol, d=None, track=None):
        d = d or dur(os.path.join(a, name))
        au.append(f'<audio id="s{len(au)}" src="assets/{name}" data-start="{max(0, t0):.3f}" data-duration="{d:.3f}" data-volume="{vol:.3f}" data-track-index="{track or 3 + len(au)}"></audio>')
    for n, t0 in L.items(): snd(f"{n}.mp3", t0, 1.0, track=1)
    snd("bed.mp3", 0, 0.12, END, track=2)                                   # the desert wind under it all
    js = []; T = js.append
    IN = lambda sel, t, y=40, d=0.5: T(f'tl.fromTo("{sel}", {{opacity:0, y:{y}}}, {{opacity:1, y:0, duration:{d}, ease:"power3.out"}}, {t:.2f});')
    POP = lambda sel, t, s=0.6: T(f'tl.fromTo("{sel}", {{opacity:0, scale:{s}}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.4)"}}, {t:.2f});')
    OUT = lambda sel, t, y=-40: T(f'tl.to("{sel}", {{opacity:0, y:{y}, duration:0.3, ease:"power2.in"}}, {t:.2f});')
    def draw(sel, t, d=0.6): T(f'tl.fromTo("{sel}", {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:{d}, ease:"power2.inOut"}}, {t:.2f});')
    def scene(sel, t0, t1):
        if t0 > 0: T(f'tl.fromTo("{sel}", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out"}}, {t0:.2f});')
        if t1: T(f'tl.to("{sel}", {{opacity:0, y:-60, duration:0.35, ease:"power2.in"}}, {t1:.2f});'); snd("whoosh.wav", t1 - 0.05, 0.3)
    def count(sel, a0, b0, t, d):
        T(f'(() => {{ const o = {{v:{a0}}}, el = document.querySelector("{sel}"); tl.to(o, {{v:{b0}, duration:{d}, ease:"power2.out", onUpdate:() => el.textContent = Math.round(o.v)}}, {t:.2f}); }})();')
        for k in range(12): snd("click.wav", t + d * (1 - (1 - (k + 1) / 12) ** 2) * 0.95, 0.15)

    # the desert lives the whole time: the sand drifts, the moons rise a little
    T(f'tl.fromTo("#grains", {{x:0}}, {{x:-260, duration:{END:.2f}, ease:"sine.inOut"}}, 0);')
    T(f'tl.fromTo("#moons", {{y:30}}, {{y:-30, duration:{END:.2f}, ease:"sine.inOut"}}, 0);')
    T(f'tl.fromTo("#dune1", {{x:0}}, {{x:-60, duration:{END:.2f}, ease:"sine.inOut"}}, 0);')


    # 1 · the hook: robed figures on the ridge; MUAD'DIB turns Arabic on "Arabic"
    pa = at("h1", "paul")
    T(f'tl.fromTo(".arm", {{rotation:0}}, {{rotation:-60, duration:0.22, yoyo:true, repeat:3, stagger:0.04, ease:"power2.out", svgOrigin:"0 0", immediateRender:false}}, {pa:.2f});')
    snd("thump.wav", pa + 0.15, 0.25)
    T(f'tl.fromTo("#ttl", {{scale:1}}, {{scale:1.06, duration:0.25, yoyo:true, repeat:1, ease:"power2.out", immediateRender:false}}, {pa + 0.3:.2f});'); snd("whoosh.wav", pa + 0.2, 0.4)
    ab = at("h1", "arabic")
    T(f'tl.to("#ttl", {{opacity:0, y:-30, duration:0.25, ease:"power2.in"}}, {ab - 0.15:.2f});')
    POP("#ttlar", ab, 0.7); snd("shimmer.wav", ab, 0.3, 1.2)
    IN("#qmark", at("h1", "nobody") - 0.1, 20); snd("tap.wav", at("h1", "nobody"), 0.3)
    S2 = L["word"] - 0.2; scene("#s1", 0, S2 - 0.05)
    # 2 · مُؤَدِّب · "a little desert mouse… and Paul takes its name"
    scene("#s2", S2, L["b2"] - 0.35)
    POP("#mw", L["word"] - 0.05, 0.7); snd("tick-lo.wav", L["word"], 0.4)
    ms = at("b1", "mouse")
    T(f'tl.set("#jer", {{opacity:1}}, {ms - 0.5:.2f});')
    T(f'tl.fromTo("#jerx", {{x:-420}}, {{x:0, duration:1.1, ease:"power2.out"}}, {ms - 0.5:.2f});')
    T(f'tl.fromTo("#jery", {{y:0}}, {{y:-70, duration:0.18, yoyo:true, repeat:5, ease:"sine.out", immediateRender:false}}, {ms - 0.5:.2f});')
    for k in range(3): snd("tap.wav", ms - 0.45 + k * 0.36, 0.2)
    IN("#mlab", ms + 0.1, 20)
    pn = at("b1", "paul")
    POP("#pm", pn - 0.05, 0.7); snd("swoosh.wav", pn - 0.1, 0.3)
    draw("#pmarr", at("b1", "name") - 0.2, 0.45); POP("#pm2", at("b1", "name"), 0.7); snd("tick-lo.wav", at("b1", "name"), 0.4)
    # 3 · "a mu'addib is a teacher… adab… how to carry yourself"
    S3 = L["b2"] - 0.1; scene("#s3", S3, L["b3"] - 0.4)
    te = at("b2", "teacher")
    T(f'tl.fromTo("#tch", {{opacity:0, scale:1.6}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.4)"}}, {te - 0.05:.2f});'); snd("impact.wav", te, 0.3, 1.0)
    IN("#teachfig", te + 0.2, 60)
    ad = at("b2", "adab")
    POP("#adw", ad - 0.05, 0.7); snd("tick-lo.wav", ad, 0.4)
    cy = at("b2", "carry")
    T(f'tl.fromTo("#pupil", {{rotation:14}}, {{rotation:0, duration:0.5, ease:"back.out(1.6)", svgOrigin:"760 1240"}}, {cy:.2f});'); snd("tap.wav", cy, 0.3)
    POP("#manr", cy + 0.25, 0.8)
    # 4 · Baghdad: the Round City is drawn; 2026 rolls back to 786; Harun's princes; al-Kisāʾī
    S4 = L["b3"] - 0.1; scene("#s4", S4, L["b3b"] - 0.4)
    bg = at("b3", "baghdad")
    draw(".rc", bg - 0.1, 0.9); snd("whoosh.wav", bg - 0.1, 0.3)
    T(f'tl.fromTo("#dome", {{scale:0}}, {{scale:1, duration:0.45, ease:"back.out(1.6)", svgOrigin:"540 760"}}, {bg + 0.5:.2f});')
    IN("#bgl", bg + 0.2, 20)
    POP("#crown", at("b3", "caliphs") - 0.05, 0.6); snd("shimmer.wav", at("b3", "caliphs"), 0.3, 1.0)
    for i in range(2): POP(f"#son{i}", at("b3", "sons") - 0.05 + i * 0.15, 0.6); snd("tap.wav", at("b3", "sons") + i * 0.15, 0.25)
    hr = at("b3", "harun")
    IN("#yr", hr - 0.2, 20); count("#yrn", 2026, 786, hr, 1.4)
    POP("#kis", at("b3", "kisa") - 0.1, 0.7); snd("tick-lo.wav", at("b3", "kisa"), 0.45)
    # 5 · "And Frank Herbert knew… the instructor of boys"
    S5 = L["b3b"] - 0.1; scene("#s5", S5, L["t1"] - 0.4)
    IN("#dbook", at("b3b", "herbert") - 0.1, 50); snd("tap.wav", at("b3b", "herbert"), 0.3)
    T(f'tl.fromTo("#dbook", {{rotation:0}}, {{rotation:-6, duration:0.08, yoyo:true, repeat:3, ease:"power2.inOut", immediateRender:false}}, {at("b3b", "knew"):.2f});')
    T(f'tl.to("#dbook", {{opacity:0.3, scale:0.75, y:-180, duration:0.5, ease:"power2.inOut"}}, {at("b3b", "fremen") - 0.2:.2f});')
    POP("#quote", at("b3b", "instructor") - 0.1, 0.7); snd("shimmer.wav", at("b3b", "instructor"), 0.4, 1.2)
    T(f'tl.to("#quote em", {{color:"{GOLD}", duration:0.3, ease:"power2.out"}}, {at("b3b", "boys"):.2f});')
    # 6 · your turn: أَدَب · manners / books / both? 3-2-1 · "BOTH!" (the one slam)
    S6 = L["t1"] - 0.1; scene("#s6", S6, L["end"] - 0.45)
    IN("#yt", L["t1"], 20)
    POP("#aw", L["adab"] - 0.05, 0.7); snd("tick-lo.wav", L["adab"], 0.4)
    for i, key in enumerate(("manners", "books", "both")):
        tk = at("t1", key, last=(key == "both")); POP(f"#op{i}", tk - 0.05, 0.8); snd("tap.wav", tk, 0.3)
    c0 = round(L["adab"] + spoken("adab") + 0.35, 2)
    for k, nm in enumerate(("3", "2", "1")):
        T(f'tl.set("#cd", {{textContent:"{nm}", opacity:1}}, {c0 + k:.2f});'); T(f'tl.fromTo("#cd", {{scale:1.4}}, {{scale:1, duration:0.35, ease:"power3.out"}}, {c0 + k:.2f});')
        snd("click.wav", c0 + k, 0.5)
    T(f'tl.to("#cd", {{opacity:0, duration:0.2, ease:"power2.in"}}, {L["b4"] - 0.1:.2f});')
    bo = L["b4"]
    T(f'tl.to("#op2", {{backgroundColor:"{GOLD}", scale:1.08, duration:0.3, ease:"back.out(1.4)"}}, {bo:.2f});')
    T(f'tl.to(["#op0", "#op1"], {{backgroundColor:"#f6dfa6", duration:0.3, ease:"power2.out"}}, {bo:.2f});')
    T(f'tl.to("#aw", {{opacity:0, scale:0.7, duration:0.2, ease:"power2.in"}}, {bo - 0.12:.2f});')
    T(f'tl.fromTo("#both", {{opacity:0, scale:1.9}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.7)"}}, {bo:.2f});')
    T(f'tl.fromTo("#cam", {{x:-14}}, {{x:14, duration:0.05, yoyo:true, repeat:9, ease:"sine.inOut", immediateRender:false}}, {bo:.2f});')
    T(f'tl.set("#cam", {{x:0}}, {bo + 0.55:.2f});')
    snd("impact.wav", bo - 0.03, 0.8, 1.6)
    T(f'tl.to("#ops, #yt", {{opacity:0, y:-40, duration:0.3, ease:"power2.in"}}, {at("b4", "manners") - 0.3:.2f});')
    POP("#mb0", at("b4", "manners") - 0.05, 0.7); snd("tap.wav", at("b4", "manners"), 0.35)
    POP("#mb1", at("b4", "literature") - 0.05, 0.7); snd("flip.wav", at("b4", "literature"), 0.35)
    IN("#live", at("b4", "live") - 0.3, 30); snd("shimmer.wav", at("b4", "live"), 0.3, 1.0)
    # 7 · the ask
    S7 = L["end"] - 0.1; scene("#s7", S7, None)
    IN("#ask", L["end"] + 0.05, 30)
    POP("#vu", at("end", "usul") - 0.1, 0.6); snd("tap.wav", at("end", "usul"), 0.4)
    POP("#vs", at("end", "shai") - 0.1, 0.6); snd("tap.wav", at("end", "shai"), 0.4)
    POP("#url", at("end", "comments"), 0.8); snd("tick-lo.wav", at("end", "comments"), 0.5)
    T(f'tl.fromTo("#arr", {{opacity:0, y:0}}, {{opacity:1, y:18, duration:0.4, yoyo:true, repeat:3, ease:"sine.inOut"}}, {at("end", "comments"):.2f});')

    # captions: the line being said, word by word, at the bottom
    caps = ""; k = 0
    for n in L:
        if n in ARABIC: continue
        ws = words(n); chunk = []
        for i, (w, s, e) in enumerate(ws):
            chunk.append((w, s))
            if w[-1] in ",.:?!" or len(chunk) >= 6 or i + 1 == len(ws):
                nxt = L[n] + ws[i + 1][1] if i + 1 < len(ws) else L[n] + e + 0.4
                caps += f'<div class="cap" id="cp{k}">' + " ".join(f'<span id="cp{k}w{j}">{x}</span>' for j, (x, _) in enumerate(chunk)) + "</div>"
                T(f'tl.set("#cp{k}", {{opacity:1}}, {L[n] + chunk[0][1] - 0.02:.2f});')
                for j, (x, s0) in enumerate(chunk): T(f'tl.fromTo("#cp{k}w{j}", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.2, ease:"power3.out"}}, {L[n] + s0:.2f});')
                T(f'tl.to("#cp{k}", {{opacity:0, duration:0.15, ease:"power2.in"}}, {nxt - 0.18:.2f});'); k += 1; chunk = []

    rng = np.random.default_rng(4)
    grains = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fbe2bd" opacity="{o:.2f}"/>' for x, y, r, o in
                     zip(rng.uniform(0, 1400, 140), rng.uniform(700, 1900, 140), rng.uniform(1.5, 4, 140), rng.uniform(0.2, 0.6, 140)))
    stars = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff6dc" opacity="{o:.2f}"/>' for x, y, r, o in
                    zip(rng.uniform(0, 1080, 60), rng.uniform(0, 600, 60), rng.uniform(1, 3, 60), rng.uniform(0.3, 0.9, 60)))
    robe = lambda x, s, c: (f'<g transform="translate({x},1010) scale({s})"><path d="M-40 0 C -36 -80 -30 -120 0 -150 C 30 -120 36 -80 40 0 Z" fill="{c}"/>'
                            f'<path d="M-24 -150 C -24 -196 24 -196 24 -150 C 24 -130 -24 -130 -24 -150 Z" fill="{c}"/>'
                            f'<g class="arm" transform="translate(14,-120)"><path d="M0 0 L 34 -10" stroke="{c}" stroke-width="16" stroke-linecap="round"/><circle cx="36" cy="-11" r="10" fill="{c}"/></g></g>')
    crowd = "".join(robe(x, s, c) for x, s, c in ((160, 0.9, "#3b1e12"), (300, 1.0, "#2e170e"), (430, 0.85, "#3b1e12"), (650, 0.9, "#2e170e"), (780, 1.05, "#3b1e12"), (920, 0.85, "#2e170e")))
    def card(id, ar, en, ref, top, hl=None):
        if hl: ar = ar.replace(hl, f'<span class="hl">{hl}</span>', 1)
        return f'<div class="card" id="{id}" style="top:{top}px"><div class="aa">{ar}</div><div class="ee">{en}</div><small>{ref}</small></div>'
    ICON = {"manners": f'<svg class="icn" viewBox="0 0 70 56"><path d="M35 50 C 10 34 4 22 12 12 C 20 4 30 8 35 16 C 40 8 50 4 58 12 C 66 22 60 34 35 50 Z" fill="{RED}" stroke="{INK}" stroke-width="3"/></svg>',
            "books": f'<svg class="icn" viewBox="0 0 70 56"><path d="M6 8 L 33 12 L 33 52 L 6 48 Z M 64 8 L 37 12 L 37 52 L 64 48 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/></svg>',
            "both": f'<svg class="icn" viewBox="0 0 70 56"><path d="M4 14 L 24 16 L 24 48 L 4 46 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3"/><path d="M48 46 C 30 34 26 26 32 18 C 38 12 44 16 48 22 C 52 16 58 12 64 18 C 70 26 66 34 48 46 Z" fill="{RED}" stroke="{INK}" stroke-width="3"/></svg>'}
    ops = "".join(f'<div class="op" id="op{i}">{ICON[k]}<span>{k}</span></div>' for i, k in enumerate(("manners", "books", "both")))
    sons = "".join(f'<g id="son{i}"><g transform="translate({x},1110) scale(0.6)"><path d="M-44 0 C -40 -80 -32 -126 0 -140 C 32 -126 40 -80 44 0 Z" fill="#2e170e"/><circle cx="0" cy="-160" r="26" fill="#2e170e"/></g></g>' for i, x in enumerate((430, 650)))
    css = f"""
@font-face {{ font-family:"CZ"; src:url("assets/cinzel-latin-700-normal.woff2"); }}
@font-face {{ font-family:"AM"; src:url("assets/NotoNaskhArabic-Bold.ttf"); }}
@font-face {{ font-family:"KA"; src:url("assets/karla-latin-700-normal.woff2"); }}
* {{ margin:0; box-sizing:border-box; }} html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:linear-gradient(#1b1d3a 0%, #4a2f55 30%, #b4573a 55%, #f0a35e 68%, #f7c98b 74%); font-family:KA; color:{CREAM}; }}
#cam {{ position:absolute; inset:0; }}
svg.full {{ position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:visible; }}
.sc {{ position:absolute; inset:0; opacity:0; }} #s1 {{ opacity:1; }}
.t {{ position:absolute; left:0; right:0; text-align:center; opacity:0; }}
.cz {{ font-family:CZ; letter-spacing:.06em; color:{GOLD}; text-shadow:0 4px 0 {RUST}, 0 10px 30px rgba(0,0,0,.5); }}
.am {{ font-family:AM; direction:rtl; color:{CREAM}; text-shadow:0 6px 0 {RUST}, 0 14px 40px rgba(0,0,0,.45); line-height:1.3; }}
.pill {{ display:inline-block; padding:8px 30px; border-radius:999px; background:rgba(23,38,43,.78); border:2px solid rgba(242,196,107,.6); font-family:KA; color:{CREAM}; }}
.cap {{ position:absolute; left:70px; right:70px; top:1580px; text-align:center; font-family:KA; font-size:50px; line-height:1.2; color:#fff; text-shadow:0 3px 0 rgba(0,0,0,.55), 0 0 18px rgba(0,0,0,.5); opacity:0; }}
.cap span {{ display:inline-block; opacity:0; }}
.card {{ position:absolute; left:110px; right:110px; padding:28px 30px 24px; border-radius:20px; background:#f3e3c0; color:{INK}; text-align:center; opacity:0;
  box-shadow:0 24px 50px rgba(0,0,0,.4), inset 0 0 0 6px #e3c993, inset 0 0 0 9px {RUST}; }}
.card .aa {{ font-family:AM; font-size:78px; direction:rtl; line-height:1.5; }} .card .hl {{ border-radius:12px; padding:0 8px; }}
.card .ee {{ font-family:CZ; font-size:38px; color:{RUST}; margin-top:4px; }} .card small {{ display:block; font-size:26px; color:#6b5a44; margin-top:8px; }}
.op {{ display:flex; align-items:center; gap:22px; width:640px; margin:18px auto 0; padding:18px 30px; border-radius:24px; background:rgba(246,235,211,.95); color:{INK}; font-family:CZ; font-size:46px; opacity:0; box-shadow:0 14px 30px rgba(0,0,0,.35); }}
.op svg {{ flex:none; }}
#cd {{ position:absolute; left:0; right:0; top:1290px; text-align:center; font-family:CZ; font-size:140px; color:{GOLD}; opacity:0; text-shadow:0 6px 0 {RUST}; }}
.sb {{ position:absolute; padding:10px 28px; border-radius:30px; background:{CREAM}; color:{INK}; font-size:56px; opacity:0; box-shadow:0 10px 24px rgba(0,0,0,.35); }}
#logo {{ position:absolute; top:70px; left:0; right:0; display:flex; justify-content:center; gap:12px; align-items:center; z-index:5; }}
#logo .tile {{ position:relative; width:58px; height:58px; border-radius:16px; background:{CREAM}; display:grid; place-items:center; }}
#logo .tile span {{ font-family:AM; font-size:38px; color:{INK}; margin-top:-6px; }} #logo .tile em {{ position:absolute; right:9px; top:8px; width:9px; height:9px; border-radius:50%; background:{RED}; }}
#logo b {{ font-family:AM; font-size:44px; color:{CREAM}; }}

.sm {{ font-family:CZ; font-size:44px; color:{CREAM}; }}
.icn {{ flex:none; width:70px; height:56px; }}
"""
    body = f"""<div id="cam">
<svg class="full" viewBox="0 0 1080 1920">{stars}
 <g id="moons"><circle cx="985" cy="175" r="48" fill="#f3ead8" opacity=".92"/><circle cx="968" cy="165" r="48" fill="#4a2f55" opacity=".25"/><circle cx="905" cy="250" r="17" fill="#f3ead8" opacity=".8"/></g>
 <circle cx="300" cy="1060" r="190" fill="#ffd9a0" opacity=".55"/><circle cx="300" cy="1060" r="130" fill="#ffe7bf" opacity=".8"/>
 <path id="dune1" d="M-100 1080 C 150 980 360 1040 560 1000 C 760 960 900 1010 1200 980 L 1200 1920 L -100 1920 Z" fill="#c97b45"/>
 <path d="M-100 1230 C 200 1140 420 1240 680 1180 C 880 1140 1000 1190 1200 1160 L 1200 1920 L -100 1920 Z" fill="#b5652f"/>
 <path d="M-100 1420 C 260 1330 520 1440 760 1380 C 920 1340 1040 1380 1200 1360 L 1200 1920 L -100 1920 Z" fill="#9a5226"/>
 <g id="grains">{grains}</g>
</svg>
<div id="logo"><span class="tile"><span>ر</span><em></em></span><b>رَفِيق</b></div>
<div class="sc" id="s1">
 <div class="t cz" id="ttl" style="top:300px;font-size:128px;opacity:1">MUAD’DIB</div>
 <div class="t am" id="ttlar" style="top:250px;font-size:190px;color:{GOLD}">مُؤَدِّب</div>
 <div class="t cz" id="qmark" style="top:600px;font-size:64px;color:{CREAM}">…in Arabic?</div>
 <svg class="full" viewBox="0 0 1080 1920">{crowd}</svg>
</div>
<div class="sc" id="s2">
 <div class="t am" id="mw" style="top:200px;font-size:220px">مُؤَدِّب</div>
 <svg class="full" viewBox="0 0 1080 1920"><g id="jer" style="opacity:0"><g id="jerx"><g transform="translate(540,1000)"><g id="jery">
  <path d="M60 -10 C 140 -10 220 -60 250 -130" fill="none" stroke="#5a341c" stroke-width="7" stroke-linecap="round"/><ellipse cx="250" cy="-134" rx="16" ry="10" fill="#2a120a"/>
  <ellipse cx="0" cy="-60" rx="80" ry="56" fill="#d8a06a"/><path d="M30 -20 C 70 0 80 10 60 20 L 20 20 Z" fill="#c08550"/>
  <circle cx="-74" cy="-104" r="40" fill="#d8a06a"/><ellipse cx="-70" cy="-170" rx="18" ry="46" fill="#d8a06a" transform="rotate(-12 -70 -170)"/>
  <ellipse cx="-70" cy="-168" rx="9" ry="34" fill="#e9b79b" transform="rotate(-12 -70 -168)"/><path d="M-40 -20 L -50 14" stroke="#c08550" stroke-width="8" stroke-linecap="round"/></g></g></g></g></svg>
 <div class="t" id="mlab" style="top:1060px"><span class="pill" style="font-size:44px">a desert mouse · the jerboa</span></div>
 <div class="t" id="pm" style="top:1210px"><span class="pill" style="font-size:52px">PAUL</span></div>
 <svg class="full" viewBox="0 0 1080 1920"><path id="pmarr" pathLength="1" d="M540 1300 L 540 1370 M 515 1345 L 540 1372 L 565 1345" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
 <div class="t cz" id="pm2" style="top:1390px;font-size:80px">MUAD’DIB</div>
</div>
<div class="sc" id="s3">
 <div class="t cz" id="tch" style="top:230px;font-size:120px">TEACHER</div>
 <svg class="full" viewBox="0 0 1080 1920"><g id="teachfig" style="opacity:0">
  <g transform="translate(400,1240) scale(1.3)"><path d="M-44 0 C -40 -80 -32 -126 0 -140 C 32 -126 40 -80 44 0 Z" fill="#2e170e"/><circle cx="0" cy="-160" r="26" fill="#2e170e"/>
   <rect x="20" y="-112" width="74" height="54" rx="6" fill="{TEAL}" stroke="{GOLD}" stroke-width="4" transform="rotate(-12 20 -112)"/></g>
  <g id="pupil"><g transform="translate(760,1240) scale(0.95)"><path d="M-44 0 C -40 -80 -32 -126 0 -140 C 32 -126 40 -80 44 0 Z" fill="#3b1e12"/><circle cx="0" cy="-160" r="26" fill="#3b1e12"/></g></g></g></svg>
 <div class="t am" id="adw" style="top:470px;font-size:170px;color:{GOLD}">أَدَب</div>
 <div class="t" id="manr" style="top:1300px"><span class="pill" style="font-size:46px">manners · how to carry yourself</span></div>
</div>
<div class="sc" id="s4">
 <svg class="full" viewBox="0 0 1080 1920">
  <circle class="rc" pathLength="1" cx="540" cy="760" r="300" fill="none" stroke="{CREAM}" stroke-width="10" stroke-dasharray="1" stroke-dashoffset="1"/>
  <circle class="rc" pathLength="1" cx="540" cy="760" r="230" fill="none" stroke="{CREAM}" stroke-width="7" stroke-dasharray="1" stroke-dashoffset="1"/>
  <path class="rc" pathLength="1" d="M540 460 L 540 1060 M 240 760 L 840 760" fill="none" stroke="{CREAM}" stroke-width="5" stroke-dasharray="1" stroke-dashoffset="1" opacity=".6"/>
  <g id="dome"><circle cx="540" cy="760" r="90" fill="{TEAL}" stroke="{GOLD}" stroke-width="6"/><path d="M540 670 L 540 630" stroke="{GOLD}" stroke-width="6"/><circle cx="540" cy="622" r="9" fill="{GOLD}"/></g>
  <g id="crown" transform="translate(540,1170)"><path d="M-70 30 L -70 -20 L -35 10 L 0 -40 L 35 10 L 70 -20 L 70 30 Z" fill="{GOLD}" stroke="{RUST}" stroke-width="5"/></g>
  {sons}
 </svg>
 <div class="t" id="bgl" style="top:250px"><span class="pill" style="font-size:52px">BAGHDAD · THE ROUND CITY</span></div>
 <div class="t cz" id="yr" style="top:1250px;font-size:52px;color:{CREAM}">HARUN AL-RASHID · <b id="yrn" style="color:{GOLD}">2026</b></div>
 <div class="t" id="kis" style="top:1340px"><span class="pill" style="font-size:46px">the tutor: al-Kisāʾī</span></div>
</div>
<div class="sc" id="s5">
 <div id="dbook" style="position:absolute;left:390px;top:300px;width:300px;height:400px;border-radius:10px 22px 22px 10px;background:linear-gradient(#d39a5c,#a8642f);border:6px solid #5a2e14;opacity:0;box-shadow:0 20px 40px rgba(0,0,0,.4)">
  <div style="position:absolute;left:0;right:0;top:60px;text-align:center;font-family:CZ;font-size:44px;color:#3a1a0a">A NOVEL</div>
  <div style="position:absolute;left:0;right:0;bottom:50px;text-align:center;font-family:CZ;font-size:56px;color:#3a1a0a">1965</div></div>
 <div class="t" id="quote" style="top:760px"><div class="card" style="position:relative;left:0;right:0;margin:0 110px;opacity:1"><div class="ee" style="font-size:40px;color:#6b5a44">the Fremen call the muad’dib</div>
  <div class="ee" style="font-size:76px;line-height:1.15;color:{INK}">“<em style="font-style:normal">the instructor of boys</em>”</div><small>Frank Herbert, Dune (1965)</small></div></div>
</div>
<div class="sc" id="s6">
 <div class="t cz" id="yt" style="top:200px;font-size:72px">YOUR TURN</div>
 <div class="t am" id="aw" style="top:300px;font-size:200px">أَدَب</div>
 <div id="ops" style="position:absolute;left:0;right:0;top:720px">{ops}</div>
 <div id="cd">3</div>
 <div class="t cz" id="both" style="top:300px;font-size:150px">BOTH!</div>
 <div class="t" id="mb0" style="top:620px;left:80px;right:auto;width:440px"><div class="card" style="position:relative;left:0;right:0;opacity:1"><div class="ee" style="font-size:46px;color:{INK}">good manners</div><small>أَدَب</small></div></div>
 <div class="t" id="mb1" style="top:620px;left:560px;right:auto;width:440px"><div class="card" style="position:relative;left:0;right:0;opacity:1"><div class="ee" style="font-size:46px;color:{INK}">literature</div><small>أَدَب</small></div></div>
 <div class="t cz" id="live" style="top:960px;font-size:56px;line-height:1.25;color:{CREAM}">BOOKS THAT TEACH<br>YOU HOW TO LIVE</div>
</div>
<div class="sc" id="s7">
 <div class="t cz" id="ask" style="top:250px;font-size:80px;line-height:1.15;color:{CREAM}">WHICH DUNE<br>WORD NEXT?</div>
 <div class="t" id="vu" style="top:560px;left:90px;right:auto;width:420px"><div class="card" style="position:relative;left:0;right:0;opacity:1"><div class="aa">أُصُول</div><div class="ee">USUL</div></div></div>
 <div class="t" id="vs" style="top:560px;left:570px;right:auto;width:420px"><div class="card" style="position:relative;left:0;right:0;opacity:1"><div class="aa">شَيْء خُلُود</div><div class="ee">SHAI-HULUD</div></div></div>
 <div class="t" id="url" style="top:1020px"><span class="pill" style="font-size:52px;background:{TEAL}">rafiq-arabic.com</span></div>
 <div class="t" id="arr" style="top:1130px;font-size:90px">👇</div>
</div>
{caps}</div>"""
    open(os.path.join(out, "index.html"), "w").write(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><title>muaddib</title>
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
