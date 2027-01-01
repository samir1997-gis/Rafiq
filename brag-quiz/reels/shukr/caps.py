#!/usr/bin/env python3
"""Captions for the six light edits (see edit.py): words as he says them, Anton, the key word gold, mid-screen; the hook as text; the ayah and
hadith in Arabic when he says them.   python3 caps.py WORK ass|burn NAME..."""
import json, re, subprocess, sys
from edit import chunks, FPS
from lines import T
GOLD = "&H49B9E9&"; WHITE = "&HFFFFFF&"; RED = "&H2D37C8&"
AYAH = ("لَئِنْ شَكَرْتُمْ", "لَأَزِيدَنَّكُمْ", "Qur’an 14:7")
# hook: lines (size, gold?), shown until; arab: source clip, start, end, lines; key: gold words; fix: (regex → text) on the joined words
V = {
 "192": dict(hook=[("DON’T PLAN", 207, 0), ("2027 YET", 317, 1)], until=3.0, arab=[("192", 183.03, 185.73, *AYAH)], ref=("192", 148.0, 152.39, "Abu Dawud 4811")),
 "193": dict(hook=[("YOU PRAYED ALL YEAR", 163, 0), ("AND STILL DIDN’T", 163, 0), ("THANK ALLAH", 276, 1)], until=None, arab=[("193", 110.95, 113.75, *AYAH)], ref=("193", 25.6, 29.5, "Abu Dawud 4811")),
 "194": dict(hook=[("STOP SAYING", 235, 0), ("ALHAMDULILLAH", 262, 1)], until=None, arab=[]),
 "195": dict(hook=[("AN ANIMAL", 262, 1), ("IS MORE GRATEFUL", 163, 0), ("THAN YOU", 221, 0)], until=None, arab=[("195", 128.37, 129.44, "عَبْدًا شَكُورًا", "", "Bukhari 4837")]),
 "196": dict(hook=[("YOU DON’T DESERVE", 177, 0), ("A BETTER 2027", 262, 1)], until=None, arab=[("196", 92.95, 96.09, *AYAH)]),
 "197": dict(hook=[("YOU DON’T DESERVE", 177, 0), ("A BETTER 2027", 262, 1)], until=None, arab=[("197", 159.14, 162.70, *AYAH)]),
}
def tmap(n):
    out, t = [], 0
    for src, s, f in chunks(n): out.append((src, s, s + f / FPS, t)); t += f / FPS
    return lambda c, x: next(t0 + x - a for src, a, b, t0 in out if src == c and a - .05 <= x <= b + .05)
def ts(t): t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02}:{t%60:05.2f}"
def words(n, W, text=None, cw=None, skip=()):        # the lines before and after each Arabic window are timed apart
    cw = cw or json.load(open(f"{W}/{n}/cw.json")); out = []; lo = 0; parts = (text or T[n]).split("@"); assert len(parts) == len(skip) + 1
    for p, (a, b) in zip(parts, [*skip, (1e9, 0)]):
        out += align(n, p, [w for w in cw if lo - .1 <= (w["s"] + w["e"]) / 2 <= a + .05], lo); lo = b + .05
    return out
def align(n, text, ws, p0):
    """The hand-set lines, each word timed from the transcript (words it missed are spread between their neighbours)."""
    import difflib
    low = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); norm = {"shukr": "shukur", "hes": "he"}
    N = lambda w: norm.get(low(w), low(w)); ws = [w for w in ws if low(w["w"])]
    L = [[w for w in l.split()] for l in re.split(r"\s*/\s*", text.replace("\n", " ").strip()) if l.strip()]
    gold = lambda l: [(m2.group(0).strip("*"), m2.group(0).startswith("*")) for m2 in re.finditer(r"\*[^*]+\*|[^\s*]+", " ".join(l))]
    L = [[(w, g) for t, g in gold(l) for w in t.split()] for l in L]; flat = [(k, w, g) for k, l in enumerate(L) for w, g in l]
    A = [N(w) for _, w, _ in flat]; B = [N(w["w"]) for w in ws]; tm = [None] * len(A)
    for a, b, s in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for q in range(s): tm[a + q] = (ws[b + q]["s"], ws[b + q]["e"])
    miss = [A[q] for q, t in enumerate(tm) if t is None and A[q]]
    for q, t in enumerate(tm):
        if t is None:
            p = tm[q - 1][1] if q else p0; r = next((x for x in range(q, len(tm)) if tm[x] and (x == q or True) and x > q), None)
            nx = tm[r][0] if r else p + .3 * (len(tm) - q); st2 = max(0, nx - p) / ((r or len(tm)) - q); tm[q] = (p, p + st2)
    print(n, "not heard, spread:", miss)
    out = [[] for _ in L]
    for (k, w, g), t in zip(flat, tm): out[k].append(dict(w=w, g=g, s=max(t[0], p0), e=max(t[1], t[0] + .05)))
    return out
def build(n, W):
    v = V[n]; m = tmap(n); ar = [(m(c, a), m(c, b), l1, l2, r) for c, a, b, l1, l2, r in v["arab"]]; cap = words(n, W, skip=[(a, b) for a, b, *_ in ar]); end = sum(f for *_, f in chunks(n)) / FPS
    first = HOOKEND[n]
    until = v["until"] or first
    PNG = []; ev = []; E = lambda a, b, s, t, l=1: ev.append(f"Dialogue: {l},{ts(a)},{ts(b)},{s},,0,0,0,,{t}")
    y = 1040 if len(v["hook"]) == 2 else 985
    for k, (t, sz, g) in enumerate(v["hook"]):
        E(0, until, "Hook", r"{\an5\pos(540,%d)\fs%d\c%s\fad(0,120)}%s" % (y, sz, GOLD if g else WHITE, t), 3); y += int((sz + (v["hook"][k+1][1] if k + 1 < len(v["hook"]) else 0)) / 2 * .98)
    use = [w for l in cap for w in l]
    for k, c in enumerate(cap):
        a = c[0]["s"]; nx = cap[k + 1][0]["s"] if k + 1 < len(cap) else end; b = min(nx, c[-1]["e"] + .7)
        for x, y2, *_ in ar:
            if a < x: b = min(b, x)
        t = ""
        for w in c:
            d = int((w["s"] - a) * 1000); g = w["g"]; txt = re.sub(r"[.,]+$", "", w["w"]).upper().replace("'", "’")
            txt = txt.replace("ﷺ", r"{\fnAmiri\fs150\bord2}ﷺ{\fnAnton\bord4}")
            z = 146 if g else 118
            t += r"{\fs%d\c%s\alpha&HFF&\t(%d,%d,0.5,\alpha&H00&)}%s " % (z, GOLD if g else WHITE, d, d + 90, txt)
        yy = 1420 if a < until else 1130
        E(a, b, "Cap", r"{\an5\move(540,%d,540,%d,0,140)\fad(0,70)}%s" % (yy + 14, yy, t.strip()))
    for a, b, l1, l2, r in ar:
        e = b + .45; e = min([e] + [w["s"] for w in use if w["s"] > a]); mid = (a + b) / 2
        PNG.append((a, e, l1, 1060)); 
        if l2: PNG.append((mid - .15, e, l2, 1250))
        E(a, e, "Ref", r"{\an5\pos(540,%d)\fad(160,120)}%s" % (1400 if l2 else 1215, r), 2)
    if v.get("ref"): c, a, b, r = v["ref"]; E(m(c, a), m(c, b) + .3, "Ref", r"{\an5\pos(540,1270)\fad(160,120)}%s" % r, 2)
    st = lambda nme, f, sz, c, o, sh: f"Style: {nme},{f},{sz},{c},{c},&H30150F0B,&H90000000,0,0,0,0,100,100,0.5,0,1,{o},{sh},5,70,70,0,1"
    head = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    head += "\n".join([st("Hook","Anton",150,"&H00FFFFFF",5,4), st("Cap","Anton",92,"&H00FFFFFF",4,3), st("Ar","Amiri",170,"&H0049B9E9",5,4), st("Ref","Anton",66,"&H00FFFFFF",3,2)])
    open(f"{W}/{n}/c.ass", "w").write(head + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
    arabic(n, W, PNG)
    print(n, f"hook to {until:.1f}", "arabic", [(round(a, 1), round(b, 1)) for a, b, *_ in ar], "|", " / ".join(f"{c[0]['s']:.1f} " + " ".join(w["w"] for w in c) for c in cap))
def arabic(n, W, P):           # Chromium joins and orders the letters properly (ffmpeg's subtitles don't)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport=dict(width=1080, height=260))
        for k, (a, e, t, y) in enumerate(P):
            f = open(f"{W}/fonts/amiri-arabic-700-normal.ttf", "rb").read(); import base64
            g.set_content(f"<style>@font-face{{font-family:A;src:url(data:font/ttf;base64,{base64.b64encode(f).decode()})}}body{{margin:0;height:260px;display:flex;align-items:center;justify-content:center;font:700 170px A;color:#E9B949;direction:rtl;-webkit-text-stroke:10px #0B0F15;paint-order:stroke fill;text-shadow:0 5px 18px rgba(0,0,0,.6);white-space:nowrap}}</style>{t}")
            g.evaluate("document.fonts.ready"); g.wait_for_timeout(80); g.screenshot(path=f"{W}/{n}/ar{k}.png", omit_background=True)
        b.close()
    json.dump([(a, e, y) for a, e, t, y in P], open(f"{W}/{n}/ar.json", "w"))
def graph(n, W):               # the picture chain: captions, then each Arabic line fading in and out
    A = json.load(open(f"{W}/{n}/ar.json")); ins = []; fc = f"[0:v]ass={W}/{n}/c.ass:fontsdir={W}/fonts[x0]"
    for k, (a, e, y) in enumerate(A):
        ins += ["-loop", "1", "-framerate", "30000/1001", "-t", f"{e - a:.3f}", "-i", f"{W}/{n}/ar{k}.png"]
        fc += f";[{k+1}:v]format=rgba,fade=in:st=0:d=0.16:alpha=1,fade=out:st={e-a-.14:.3f}:d=0.14:alpha=1,setpts=PTS+{a:.3f}/TB[a{k}];[x{k}][a{k}]overlay=0:{y-130}:eof_action=pass[x{k+1}]"
    return ins, fc, f"[x{len(A)}]"
HOOKEND = {"192": 3.0, "193": 3.3, "194": 2.5, "195": 3.8, "196": 2.9, "197": 2.9}
if __name__ == "__main__":
    W, step = sys.argv[1:3]
    for n in sys.argv[3:]:
        if step == "ass": build(n, W)
        else:
            lu = re.findall(r"I:\s+(-[\d.]+) LUFS", subprocess.run(["ffmpeg","-hide_banner","-i",f"{W}/{n}/cut.mov","-vn","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr)[-1]
            g = -14.5 - float(lu)
            ins, fc, out = graph(n, W)
            subprocess.run(["ffmpeg","-v","error","-y","-i",f"{W}/{n}/cut.mov",*ins,"-filter_complex",fc,"-map",out,"-map","0:a","-af",f"volume={g:.1f}dB,alimiter=limit=0.84:level=false:attack=3:release=60",
                "-c:v","libx264","-crf","19","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",f"{W}/shukr-{n}.mp4"],check=True); print(n, "gain", round(g, 1))
