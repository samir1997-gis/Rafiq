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
 "B": [(CO, "for all the blessings", "during 2026", 1.45), (RT, "shukr which", "a blessing you've received", .0), (HA, "because the Prophet ﷺ", "thankful to Allah So", .0), (AY, "Because Allah says", "increase you", .25)]}
HOOK = {"192": (3.0, [["DON’T PLAN", 170, 0], ["2027 YET", 250, 1]], False), "193": (None, [["YOU PRAYED ALL YEAR", 112, 0], ["AND STILL DIDN’T", 120, 0], ["THANK ALLAH", 184, 1]], False),
 "194": (None, [["STOP SAYING", 180, 0], ["ALHAMDULILLAH", 148, 1]], False), "195": (None, [["AN ANIMAL", 205, 1], ["IS MORE GRATEFUL", 130, 0], ["THAN YOU", 190, 0]], False),
 "196": (None, [["YOU DON’T DESERVE", 124, 0], ["A BETTER 2027", 160, 1]], False), "197": (None, [["YOU DON’T DESERVE", 124, 0], ["A BETTER 2027", 160, 1]], False),
 "A": (None, [["AN ANIMAL", 205, 1], ["IS MORE GRATEFUL", 130, 0], ["THAN YOU", 190, 0]], False), "B": (None, [["STOP", 200, 0], ["PLANNING 2027", 158, 1]], False)}
def config(n):
    D = f"{W}/{n}"; F = json.load(open(f"{D}/keep.json")); END = sum(b - a for a, b in F) / 30; S = []; t = 0
    for (c, a, b), (f0, f1) in zip(json.load(open(f"{D}/pieces.json")), F): S.append((c, a, b, t)); t += (f1 - f0) / 30
    T = lambda c, x: min((max(0, a - x, x - b), t0 + min(max(x, a), b) - a) for q, a, b, t0 in S if q == c)[1]      # a time in the raw clip → in the cut
    AR = [(T(c, a), T(c, b)) for c, a, b, *_ in (OLD[n]["arab"] if n not in "AB" else [("200", 144.4, 147.1)] if n == "A" else [("201", 100.4, 102.35)])]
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
    if n == "B":                                         # he looks down at the phone here for 0.9 s: a goals list, written and crossed off on his words
        i, j = find("isn't by planning and writing down your goals"); a = seq[i][1]; w = seq[i + 4][1]; z = seq[j][2]
        P.append([round(a - .12, 2), round(z + .22, 2), "goals", dict(title="MY 2027 GOALS", cap_top=1455, items=[[x, round(a + .2 + .3 * k, 2), round(w + .22 * k, 2)] for k, x in enumerate(["Get fit", "Earn more", "Travel more", "Read more"])])]); P.sort()
    if n == "A":                                         # this line opens on his head turned away, hand at his mouth: two lines to read instead
        i, j = find("it means it's not just saying you're grateful for something it's showing it through your actions")
        P.append([round(seq[i][1] - .36, 2), round(seq[j][2] + .2, 2), "goals", dict(title="REAL SHUKR IS…", cap_top=1455, items=[["Not just saying it", round(seq[i + 4][1], 2), 999], ["Showing it", round(seq[i + 11][1], 2), 999]])]); P.sort()
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    C = dict(end=round(END, 2), split=None, steps=[], titles=[], title_top=135, cap_top=1090, ftitle_top=1000, flicks=[], punch=[], panels=P, broll=dict(split=[], flick=[f"self{k}" for k in range(6)]))
    if n in HOOK:
        u, lines, both = HOOK[n]
        if u is None:                                    # the caption lines start after the hook is said: that's when the hook text goes
            u = flat[0]["s"] - .02 if n not in "AB" else seq[find({"A": "And before you skip", "B": "But how many of"}[n])[0]][1] - .02
        C["hookt"] = [round(u, 2), 930 if len(lines) == 2 else 900, lines]; hid = 0 if both else u
    if n in "AB":                                        # big words behind his head, no flicker (owner, 1 Jan 2027: "random flicker effects in random places")
        s = lambda p, q: [round(seq[find(p)[0]][1] - .05, 2), round(seq[find(q)[1]][2] + .1, 2)]
        C["titles"] = {"A": lambda: [[*s("He allowed you to", "housed you for 365 days"), "", "365 DAYS", 250], [*s("Send this video", "being there for you"), "", "THANK THEM", 215]],
                       "B": lambda: [[*s("taken five minutes", "sit down with Allah"), "", "5 MINUTES", 245], [*s("Send this video", "proper thank you"), "", "THANK THEM", 215]]}[n]()
    C["sections"] = [[0, C["end"]]]; caps = []; L = [l for l in L if l[0]["s"] >= hid - .03]
    for i, l in enumerate(L):
        nx = L[i + 1][0]["s"] if i + 1 < len(L) else END; e = nx if nx - l[-1]["e"] < .5 else l[-1]["e"] + .3
        for a, b in AR:
            if l[0]["s"] < a: e = min(e, a)
        caps.append([round(l[0]["s"], 2), round(e, 2), [[w["w"].replace("'", "’"), round(w["s"], 2), w["g"]] for w in l]])
    C["caps"] = caps; json.dump(C, open(f"{D}/config.json", "w"), ensure_ascii=False, indent=1)
    sh = [f"{c[0]}-{c[1]} {' '.join(w[0] for w in c[2])}" for c in caps if c[1] - c[0] < .28]
    print(n, C["end"], "hook to", C.get("hookt", C["flicks"] and C["flicks"][0])[0 if n in HOOK else 1], "| boxes", [(p[0], p[1], p[3].get("ref", p[2])) for p in P], "| Arabic", [(round(a, 2), round(b, 2)) for a, b in AR], "| titles", [t[:2] + t[3:4] for t in C["titles"]], "| flashes", sh)
def mux(n):
    D = f"{W}/{n}"; C = json.load(open(f"{D}/config.json")); wh = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../sfx/soft/whoosh.wav")
    CL = "highpass=f=70,afftdn=nr=12:nf=-60:tn=1,acompressor=threshold=0.07:ratio=3:attack=5:release=120"; LIM = "alimiter=limit=0.82:level=false:attack=3:release=60"; g = 0.0
    for _ in range(4):                                   # the limiter takes a little off: measure, correct, until it is -14
        lu = float(re.findall(r"I:\s+(-[\d.]+) LUFS", subprocess.run(["ffmpeg","-hide_banner","-i",f"{D}/t48.wav","-af",f"{CL},volume={g:.1f}dB,{LIM},ebur128","-f","null","-"],capture_output=True,text=True).stderr)[-1]); g += -14.1 - lu
    ev = [(max(0, t - .05), v) for p in C["panels"] + C["titles"] for t, v in ((p[0], .13), (p[1] - .4, .09))]; ins = sum([["-i", wh] for _ in ev], [])
    ex = []; bg = "[0:v]null[bb];"
    if C["titles"]: q = len(ev) + 2; ex = ["-framerate","30","-i",f"{D}/back/%05d.png","-framerate","30","-i",f"{D}/mask/%05d.png"]; bg = f"[0:v]split[v0][v1];[v0][{q}:v]overlay=0:0:format=auto[b0];[{q+1}:v]format=gray[m];[v1][m]alphamerge[fg];[b0][fg]overlay=0:0:format=auto[bb];"
    fc = bg + f"[bb][1:v]overlay=0:0:format=auto,format=yuv420p[v];[0:a]{CL},volume={g:.1f}dB,{LIM}[vo];" + "".join(f"[{i+2}:a]aresample=48000,pan=mono|c0=c0,volume={v},adelay={int(t*1000)}[w{i}];" for i, (t, v) in enumerate(ev)) + "[vo]" + "".join(f"[w{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)+1}:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{D}/base.mov","-framerate","30","-i",f"{D}/front/%05d.png",*ins,*ex,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-crf","12","-preset","medium","-x264-params","aq-mode=3:aq-strength=1.1","-c:a","aac","-b:a","320k","-movflags","+faststart",f"{D}/final.tmp.mp4"],check=True)
    os.replace(f"{D}/final.tmp.mp4", f"{D}/final.mp4"); print(n, "done")
for n in sys.argv[3:]: {"config": config, "mux": mux}[step](n)
