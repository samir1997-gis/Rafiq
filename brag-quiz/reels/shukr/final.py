#!/usr/bin/env python3
"""The finish for all eight (after tight.py cut and tr.py on tight.wav): captions word by word mid-screen, the ayah and hadith in the cream box,
the hook as text. The two recuts also get the template's hook flicker and titles behind the head.
  python3 final.py WORK config NAME...    → WORK/NAME/config.json
  python3 final.py WORK mux NAME...       the six light ones: picture + layers + voice + the box's soft whoosh → NAME/final.mp4"""
import json, re, subprocess, sys, os
from edit import chunks, FPS
from caps import words, V as OLD, tmap
W, step = sys.argv[1:3]
AY = dict(ar="﴿<s>لَئِن شَكَرْتُمْ</s> لَأَزِيدَنَّكُمْ﴾", en="“If you are <b>thankful</b>, I will surely give you <b>more</b>.”", ref="Ibrahim 14:7", size=84)
HA = dict(pre="The Prophet <i>ﷺ</i> said", ar="لَا يَشْكُرُ اللَّهَ مَنْ <s>لَا يَشْكُرُ النَّاسَ</s>", en="“Whoever does not thank <b>people</b> has not thanked <b>Allah</b>.”", ref="Sunan Abi Dawud 4811", size=68)
AB = dict(pre="The Prophet <i>ﷺ</i> said", ar="أَفَلَا أَكُونُ <s>عَبْدًا شَكُورًا</s>", en="“Should I not be a <b>thankful</b> servant?”", ref="Sahih al-Bukhari 4836", size=84)
CO = dict(ar="﴿وَإِن تَعُدُّوا نِعْمَةَ اللَّهِ <s>لَا تُحْصُوهَا</s>﴾", en="“If you tried to count the blessings of Allah, you could <b>never</b> number them.”", ref="an-Nahl 16:18", size=58)
RT = dict(ar="<s>شُكْر</s>", en="thankfulness that <b>shows</b>", ref="root: ش ك ر", size=130)
# box: (card, from these words, to the end of these words, extra seconds)
BOX = {"192": [(HA, "The Prophet ﷺ said", "grateful to Allah", .1), (AY, "Allah already answered", "So before you start", .1)],
 "193": [(HA, "because the Prophet ﷺ", "hasn't thanked Allah", .1), (AY, "But Allah said", "give you more", .1)], "194": [],
 "195": [(AB, "He said should I", "@", .35)], "196": [(AY, "He said @", "give you more", .15)], "197": [(AY, "worthy or deserving", "give you more", .1)],
 "A": [(RT, "shukr But", "But the Arabs used it", .1), (HA, "because the Prophet ﷺ", "thankful to Allah I'm", .0), (AY, "Because Allah says", "give you more", .1)],
 "B": [(CO, "for all the blessings", "during 2026", 1.45), (RT, "shukr which", "a blessing you've received", .0), (HA, "The Prophet ﷺ said", "thankful to Allah So", .0), (AY, "Because Allah says", "give you more", .1)]}
HOOK = {"192": (3.0, [["DON’T PLAN", 170, 0], ["2027 YET", 250, 1]], False), "193": (None, [["YOU PRAYED ALL YEAR", 112, 0], ["AND STILL DIDN’T", 120, 0], ["THANK ALLAH", 184, 1]], False),
 "194": (None, [["STOP SAYING", 180, 0], ["ALHAMDULILLAH", 148, 1]], False), "195": (None, [["AN ANIMAL", 205, 1], ["IS MORE GRATEFUL", 130, 0], ["THAN YOU", 190, 0]], False),
 "196": (None, [["YOU DON’T DESERVE", 124, 0], ["A BETTER 2027", 160, 1]], False), "197": (None, [["YOU DON’T DESERVE", 124, 0], ["A BETTER 2027", 160, 1]], False)}
def config(n):
    D = f"{W}/{n}"; F = json.load(open(f"{D}/keep.json")); END = sum(b - a for a, b in F) / 30; starts = []; t = 0
    for a, b in F: starts.append(t); t += (b - a) / 30
    def T(c):                                            # a time in cut.mov → in the tight cut
        for (a, b), s in zip(F, starts):
            if c < a / 30: return s
            if c <= b / 30: return s + c - a / 30
        return END
    if n in "AB":
        POS = []; q = 0
        for src, s, f in chunks(n): k = round(f / FPS * 30); POS.append((src, s, s + k / 30, q)); q += k / 30
        at = lambda c, x: min((max(0, a - x, x - b), t0 + min(max(x, a), b) - a) for src, a, b, t0 in POS if src == c)[1]
        AR = [(T(at(*((("200", 144.5) if n == "A" else ("201", 100.45))))), T(at(*(("200", 147.5) if n == "A" else ("201", 103.0)))))]
    else: m = tmap(n); AR = [(T(m(c, a)), T(m(c, b))) for c, a, b, *_ in OLD[n]["arab"]]
    L = words(n, W, cw=json.load(open(f"{D}/tw.json")), skip=AR); flat = [w for l in L for w in l]
    N = lambda w: re.sub(r"[^a-z0-9@]", "", w.lower().replace("shukur", "shukr")); seq = [(N(w["w"]), w["s"], w["e"]) for w in flat if N(w["w"])]
    for a, b in AR: seq.append(("@", a, b))
    seq.sort(key=lambda w: w[1])
    def find(p, after=0):
        p = [N(w) for w in p.split() if N(w)]; h = [i for i in range(len(seq) - len(p) + 1) if [s[0] for s in seq[i:i + len(p)]] == p and seq[i][1] >= after]
        assert h, (n, p); return h[0], h[0] + len(p) - 1
    P = []
    for c, a, b, x in BOX[n]:
        i, _ = find(a); i += a == "worthy or deserving" and 3; st = seq[i][1] - .12; _, j = find(b, st); tail = {"thankful to Allah I'm": 1, "thankful to Allah So": 1}.get(b, 0); en = seq[j - tail][2] + x
        P.append([round(max(0, st), 2), round(min(en, END - .05), 2), "card", dict(c, top=930, cap_top=1455)])
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    C = dict(end=round(END, 2), split=None, steps=[], titles=[], title_top=135, cap_top=1090, ftitle_top=1000, flicks=[], punch=[], panels=P, broll=dict(split=[], flick=[f"self{k}" for k in range(6)]))
    if n in HOOK:
        u, lines, both = HOOK[n]
        if u is None:                                    # the caption lines start after the hook is said: that's when the hook text goes
            u = flat[0]["s"] - .02
        C["hookt"] = [round(u, 2), 930 if len(lines) == 2 else 900, lines]; hid = 0 if both else u
    else:
        u = seq[find({"A": "And before you skip", "B": "You know the more"}[n])[0]][1]; C["flicks"] = [[0, round(u - .05, 2), {"A": "AN ANIMAL\nIS MORE GRATEFUL\nTHAN YOU", "B": "STOP\nPLANNING 2027"}[n], {"A": 122, "B": 138}[n]]]; hid = u - .06 if n == "A" else 0
        if n == "B":                                     # two glances down mid-sentence: covered by a flicker with the point on it
            C["flicks"] += [[5.88, 6.66, "WHAT YOU\nWANT", 190], [14.84, 15.5, "THANK HIM", 205]]; P[0][0] = 15.5
        s = lambda p, q: [round(seq[find(p)[0]][1] - .05, 2), round(seq[find(q)[1]][2] + .1, 2)]
        C["titles"] = {"A": lambda: [[*s("He allowed you to", "housed you for 365 days"), "", "365 DAYS", 250], [*s("Send this video", "being there for you"), "", "THANK THEM", 215]],
                       "B": lambda: [[*s("taken five minutes", "sit down with Allah"), "", "5 MINUTES", 245], [*s("Send this video", "proper thank you"), "", "THANK THEM", 215]]}[n]()
        C["punch"] = [[round(seq[find(p)[0]][1], 2), round(seq[find(p)[0]][2], 2)] for p in {"A": ["explain", "grows", "lowest", "somebody"], "B": ["asking", "showing", "lowest", "everything"]}[n]]
    C["sections"] = [[0, C["end"]]]; caps = []; L = [l for l in L if l[0]["s"] >= hid - .03]
    for i, l in enumerate(L):
        nx = L[i + 1][0]["s"] if i + 1 < len(L) else END; e = nx if nx - l[-1]["e"] < .5 else l[-1]["e"] + .3
        for a, b in AR:
            if l[0]["s"] < a: e = min(e, a)
        caps.append([round(l[0]["s"], 2), round(e, 2), [[w["w"].replace("'", "’"), round(w["s"], 2), w["g"]] for w in l]])
    C["caps"] = caps; json.dump(C, open(f"{D}/config.json", "w"), ensure_ascii=False, indent=1)
    sh = [f"{c[0]}-{c[1]} {' '.join(w[0] for w in c[2])}" for c in caps if c[1] - c[0] < .28]
    print(n, C["end"], "hook to", C.get("hookt", C["flicks"] and C["flicks"][0])[0 if n in HOOK else 1], "| boxes", [(p[0], p[1], p[3]["ref"]) for p in P], "| Arabic", [(round(a, 2), round(b, 2)) for a, b in AR], "| titles", [t[:2] + t[3:4] for t in C["titles"]], "| flashes", sh)
def mux(n):
    D = f"{W}/{n}"; C = json.load(open(f"{D}/config.json")); wh = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../sfx/soft/whoosh.wav")
    CL = "highpass=f=70,afftdn=nr=12:nf=-60:tn=1,acompressor=threshold=0.07:ratio=3:attack=5:release=120"; LIM = "alimiter=limit=0.82:level=false:attack=3:release=60"; g = 0.0
    for _ in range(4):                                   # the limiter takes a little off: measure, correct, until it is -14
        lu = float(re.findall(r"I:\s+(-[\d.]+) LUFS", subprocess.run(["ffmpeg","-hide_banner","-i",f"{D}/t48.wav","-af",f"{CL},volume={g:.1f}dB,{LIM},ebur128","-f","null","-"],capture_output=True,text=True).stderr)[-1]); g += -14.1 - lu
    ev = [(max(0, t - .05), v) for p in C["panels"] for t, v in ((p[0], .3), (p[1] - .4, .2))]; ins = sum([["-i", wh] for _ in ev], [])
    fc = f"[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v];[0:a]{CL},volume={g:.1f}dB,{LIM}[vo];" + "".join(f"[{i+2}:a]aresample=48000,pan=mono|c0=c0,volume={v},adelay={int(t*1000)}[w{i}];" for i, (t, v) in enumerate(ev)) + "[vo]" + "".join(f"[w{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+1}:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{D}/base.mov","-framerate","30","-i",f"{D}/front/%05d.png",*ins,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-crf","19","-preset","medium","-maxrate","9M","-bufsize","18M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{D}/final.tmp.mp4"],check=True)
    os.replace(f"{D}/final.tmp.mp4", f"{D}/final.mp4"); print(n, "done")
for n in sys.argv[3:]: {"config": config, "mux": mux}[step](n)
