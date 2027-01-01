#!/usr/bin/env python3
"""The two recuts (#422): the takes from the other room mixed and reordered (EDL A and B in edit.py), finished with the approved template:
hook flicker, kinetic captions mid-screen, the ayah and hadith on a card as they're recited, titles behind the head, sound effects.
  python3 recut.py WORK A|B base      → WORK/A/cut.mov, cut.wav;  then transcribe it to cw.json (tr.py)
  python3 recut.py WORK A|B config    → config.json;  then ../template/reel.py WORK/A zoom | masks | layers | mix"""
import json, os, subprocess, sys
from edit import chunks, FPS
from caps import words
W, n, step = sys.argv[1:4]; D = f"{W}/{n}"; C = chunks(n); HERE = os.path.dirname(os.path.abspath(__file__)); POS = []; t = 0
for src, s, f in C: k = round(f / FPS * 30); POS.append((src, s, s + k / 30, t)); t += k / 30
END = t; at = lambda c, x: round(min((max(0, a - x, x - b), t0 + min(max(x, a), b) - a) for src, a, b, t0 in POS if src == c)[1], 2)   # in a cut-out gap: the nearest kept moment
if step == "base":
    G = open(f"{HERE}/../template/grade.txt").read().strip(); L = []; os.makedirs(f"{D}/parts", exist_ok=True)
    for i, (src, a, b, _) in enumerate(POS):
        d = b - a; o = f"{D}/parts/p{i:02}.mov"; L.append(f"file '{o}'")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-t",f"{d+.3:.3f}","-i",f"{W}/{src}/clip.mp4","-frames:v",str(round(d*30)),"-vf",f"scale=1404:2496:flags=lanczos,{G},fps=30,format=yuv420p",
            "-af",f"aresample=48000,atrim=duration={d:.6f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={d-.02:.4f}:d=0.02","-map","0:v:0","-map","0:a:0","-c:v","libx264","-crf","14","-preset","veryfast","-c:a","pcm_s16le",o],check=True)
    open(f"{D}/parts.txt","w").write("\n".join(L))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{D}/parts.txt","-c","copy",f"{D}/cut.mov"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{D}/cut.mov","-vn","-ac","1","-ar","16000",f"{D}/cut.wav"],check=True); print(n, round(END, 2), "s"); sys.exit()
AYAH = lambda a, m, e1, e2, end: [a, end, "card", dict(src="QUR’AN 14:7", ar=[["لَئِنْ شَكَرْتُمْ", a], ["لَأَزِيدَنَّكُمْ", m]], en=[["If you are <b>thankful</b>", e1], ["I will surely give you <b>more</b>", e2]], size=112)]
HAD = lambda a, p, l, end: [a, end, "card", dict(src="THE PROPHET ﷺ SAID · ABU DAWUD 4811", ar=[["لَا يَشْكُرُ اللَّهَ", l], ["مَنْ لَا يَشْكُرُ النَّاسَ", p]], en=[["Whoever doesn’t thank <b>people</b>", p], ["hasn’t thanked <b>Allah</b>", l]], size=84)]
WORD = lambda a, end, en: [a, end, "card", dict(src="THE ROOT: ش ك ر", ar=[["شُكْر", a]], en=en, size=190)]
if n == "A":
    p = [WORD(at("200", 32.95), at("201", 35.1), [["Shukr", at("200", 33.0)], ["The Arabs used it for…", at("201", 33.95)]]), HAD(at("200", 210.45), at("200", 210.5), at("200", 213.2), at("200", 215.35)),
         AYAH(at("200", 144.6), at("200", 146.0), at("200", 150.34), at("200", 152.5), at("200", 154.25))]
    F = [[0, at("200", 3.95), "AN ANIMAL\nIS MORE GRATEFUL\nTHAN YOU", 128], [at("200", 174.3), at("200", 182.9), "ONE MORE\nTHING", 230]]
    TT = [[at("200", 116.3), at("200", 123.3), "", "365 DAYS", 250], [at("200", 227.4), at("200", 231.0), "", "THANK THEM", 215]]
    PW = "explain grows showing much wake lowest right somebody".split()
else:
    p = [[at("200", 26.35), at("200", 30.75), "card", dict(src="QUR’AN 14:34", ar=[["وَإِنْ تَعُدُّوا نِعْمَتَ اللَّهِ", at("200", 26.5)], ["لَا تُحْصُوهَا", at("200", 28.9)]], en=[["If you counted <b>Allah’s blessings</b>", at("200", 27.0)], ["you could <b>never</b> number them", at("200", 29.4)]], size=92)],
         WORD(at("200", 32.95), at("201", 30.2), [["To <b>recognise</b> it", at("201", 25.78)], ["to <b>acknowledge</b> it", at("201", 26.56)], ["and be <b>grateful</b> for it", at("201", 28.2)]]), HAD(at("201", 64.0), at("201", 65.66), at("201", 68.88), at("201", 70.75)),
         AYAH(at("201", 100.5), at("201", 101.5), at("201", 103.6), at("201", 104.8), at("201", 107.85))]
    F = [[0, at("200", 135.35), "STOP\nPLANNING 2027", 150], [at("201", 86.2) - .3, at("201", 88.95), "THE EQUATION\nIS SIMPLE", 158]]
    TT = [[at("200", 21.5), at("200", 25.9), "", "5 MINUTES", 245], [at("201", 79.35), at("201", 83.85), "", "THANK THEM", 215]]
    PW = "asking sat showing lowest go sitting everything".split()
PN = sorted(p); L = words(n, W, cw=json.load(open(f"{D}/cw.json")), skip=[(a, b) for a, b, *_ in PN]); ALL = [w for l in L for w in l]
inF = lambda s: any(a - .05 <= s < b - .05 for a, b, *_ in F)
caps = []; L = [l for l in L if not inF(l[0]["s"])]
stop = sorted([x[0] for x in PN] + [f[0] for f in F])
for i, l in enumerate(L):
    nx = L[i + 1][0]["s"] if i + 1 < len(L) else END; e = nx if nx - l[-1]["e"] < .6 else l[-1]["e"] + .45
    e = min([e] + [s for s in stop if s > l[0]["s"]]); caps.append([round(l[0]["s"], 2), round(e, 2), [[w["w"].replace("'", "’"), round(w["s"], 2), w["g"]] for w in l]])
punch = []
for q in PW:
    w = next(w for w in ALL if w["g"] and w["w"].lower().strip("?.,") == q and not inF(w["s"]) and not any(q == x for x in punch)); punch.append([round(w["s"], 2), round(w["e"], 2)])
json.dump(dict(caps=caps, punch=sorted(punch), end=round(END, 2), titles=TT, title_top=135, cap_top=1090, ftitle_top=1010, split=None, flicks=F, steps=[], panels=PN,
    sections=[[0, round(END / 2, 2)], [round(END / 2, 2), round(END, 2)]], broll=dict(split=[], flick=[f"self{k}" for k in range(6)])), open(f"{D}/config.json", "w"), ensure_ascii=False, indent=1)
print(n, "end", round(END, 2)); [print(" ", [x[0], x[1], x[3] if isinstance(x[2], str) and len(x) > 4 else x[2]]) for x in F + TT + PN]; print("  ", " / ".join(f"{c[0]}-{c[1]} " + " ".join(w[0] for w in c[2]) for c in caps))
