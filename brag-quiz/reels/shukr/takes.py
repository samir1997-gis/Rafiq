#!/usr/bin/env python3
"""The cut list, one clean take of every line (owner, 1 Jan 2027: "mistakes I make and then re-say it, and the pre-mistake is still in there";
"words cut off"). Chosen from a letter-by-letter listening of the raw sound (a tidy transcript hides stumbles), times in seconds in the raw clip.
Edges snap to the voice: 0.03 s before its first sound, and after the last only once it has died away. "!" = he runs straight on: cut at the quietest
point there. Nothing else ever shortens a word (a rule that trimmed phone glances cut word ends off: the picture is fixed in tight.py instead).
  python3 takes.py WORK NAME...   → keep.json (frames at 30 fps in cut.mov), tight.wav"""
import json, os, re, shutil, subprocess, sys, numpy as np, soundfile as sf
from tight import speech
from caps import tmap
SP = {
 "192": "192 .31 5.9|18.82 21.92|45.18 48.3|55.3 65.3|66.87 80.25|94.58 98.8|103.0 107.1|111.95 117.6|122.88 127.1|128.37 129.3|130.92 139.77|144.07 152.39|158.76 162.66|172.69 185.5|192.22 196.9|198.84 203.5",
 "193": "193 8.19 11.25|18.12 22.17!|23.6 29.6|32.3 35.5|39.92 42.5|43.26 46.27!|46.5! 47.1|54.2 55.9|62.02 65.18|71.15 73.9|74.7 76.1|81.3 82.7|84.13 84.8|90.2 93.2|97.54 99.5|105.37 108.1|110.0 113.0|117.5 120.46|124.1 125.9",
 "194": "194 11.18 15.9|19.28 26.3|30.42 33.0|43.03 49.4|55.83 58.6|63.39 68.3|86.82 95.9|109.19 112.7|116.82 121.3|124.7 127.9",
 "195": "195 1.8 21.6|33.38 37.5|52.2 59.9|65.04 69.5|74.56 80.2|92.66! 94.7!|97.86! 100.18!|100.84! 103.9|119.31 121.7|128.37 129.4|138.65 145.8",
 "196": "196 5.48 9.4|21.4 24.3|29.34 33.4|40.77 44.1|49.82 56.38|83.04 100.1|112.9 117.3|126.81 139.1|149.38 154.1",
 "197": "196 5.48 9.4|197 8.1 10.7|11.5 14.3|16.0 19.4|29.88 31.5|32.1 39.6|40.5 41.42!|45.97 51.9|55.42 57.2|61.9 67.6|68.3 72.7|75.0 78.8|79.85 89.2|89.85 92.5|93.7 97.5|111.3 112.1|113.6 117.1|122.0 126.8|127.7 132.95|144.4! 149.6|150.0 157.6|159.1 161.9|163.0 165.72|171.75 176.5|178.1 186.5!|191.9 194.1|205.4 209.3",
 "A": "200 1.27 7.0|31.6 33.5|201 33.7 41.56!|44.5 46.1|47.3 49.3|52.72! 56.7|200 108.5 112.3|112.95 118.2|119.9 123.3|174.5 175.45|193.3 195.8|197.6 199.3|203.4 204.76!|208.3 215.1|218.2 223.95|227.6 231.02!|143.1 147.1|150.25! 151.5|152.4 153.9|201 125.55 129.1",
 "B": "200 131.07! 135.5!|19.4 30.5|31.6 33.5|201 24.7 30.1|200 97.97 105.1|208.3 215.1|201 72.1 78.9|79.9 83.9|200 155.4 162.6!|164.9 173.1|201 99.65 102.2|103.5 106.16!|125.55 129.1"}
KEEP = {"194": [(13, 15), (19, 26.5)]}                                     # his own beats between question and answer stay
def pieces(n, W):
    out = []; c = None; X = {}
    for p in SP[n].split("|"):
        p = p.split()
        if len(p) == 3: c = p.pop(0)
        if c not in X:
            x, _ = sf.read(f"{W}/{c}/audio.wav", dtype="float32"); k = len(x) // 160; e = 10 * np.log10((x[:k * 160].reshape(-1, 160) ** 2).mean(1) + 1e-9); X[c] = (speech(x), np.convolve(e, np.ones(3) / 3, "same"))
        S, E = X[c]; fl = np.percentile(E, 10); (a, ha), (b, hb) = [(float(q.rstrip("!")), q.endswith("!")) for q in p]
        low = lambda t: (int((t - .07) * 100) + int(np.argmin(E[int((t - .07) * 100):int((t + .07) * 100)]))) / 100
        if ha: a = low(a)
        if hb: b = low(b)
        I = [[max(s, a), min(t, b)] for s, t in S if min(t, b) - max(s, a) > .05 or (s >= a and t <= b)]
        if not ha: s0 = next(s for s, t in S if t > I[0][0]); I[0][0] = s0 if a - s0 < .35 else a
        if not hb:
            t1 = next(t for s, t in S if t >= I[-1][1] - .001); I[-1][1] = t1 if t1 - b < .45 else b
        cur = [I[0][0] - (0 if ha else .03), None]
        for i, (s, t) in enumerate(I):
            last = i == len(I) - 1; nx = I[i + 1][0] if not last else next((q for q, _ in S if q > t), t + 1)
            e = t
            if not (last and hb):                      # let the last sound die away, but stop before the next breath or word
                while e < min(t + .22, nx - .05) and E[int(e * 100)] > fl + 9: e += .01
                e += .05
            if last: cur[1] = e; out.append((c, *cur))
            elif nx - t > .42:
                if any(u < t < v for u, v in KEEP.get(n, [])): continue
                cur[1] = e; out.append((c, *cur)); cur = [nx - .03, None]
    return out
if __name__ == "__main__":
    W = sys.argv[1]
    for n in [q for q in sys.argv[2:] if q in SP]:
        P = pieces(n, W); D = f"{W}/{n}"; json.dump(P, open(f"{D}/pieces.json", "w")); F = []; o = []; t = 0
        for c, a, b in P:
            f = round((b - a) * 30 + .3); x, _ = sf.read(f"{W}/{c}/audio.wav", dtype="float32", start=int(a * 16000), frames=int(f / 30 * 16000)); k = np.minimum(1, np.arange(len(x)) / 100); o.append(x * k * k[::-1])
            if n in "AB": F.append([t + 6, t + 6 + f]); t += f + 12
            else:
                m = tmap(n); s = None
                for q in np.arange(a, b, .02):
                    try: s = m(c, q) - (q - a); break
                    except StopIteration: pass
                try: m(c, b - .03)
                except StopIteration: print("  not in cut.mov:", n, c, round(a, 2), round(b, 2))
                F.append([max(0, round(s * 30)), max(0, round(s * 30)) + f])
        if n in "AB" and "nopic" not in sys.argv:          # the recuts, straight from the raw clips: his natural picture, no grade
            L = []; os.makedirs(f"{D}/parts", exist_ok=True)
            for i, ((c, a, b), (f0, f1)) in enumerate(zip(P, F)):
                f = f1 - f0 + 12; o2 = f"{D}/parts/p{i:02}.mov"; L.append(f"file '{o2}'")
                subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a-.2:.3f}","-t",f"{f/30+.3:.3f}","-i",f"{W}/{c}/clip.mp4","-frames:v",str(f),"-vf","scale=1404:2496:flags=lanczos,fps=30,format=yuv420p","-af",f"aresample=48000,apad,atrim=duration={f/30:.6f},asetpts=PTS-STARTPTS",
                    "-map","0:v:0","-map","0:a:0","-c:v","libx264","-crf","12","-preset","veryfast","-c:a","pcm_s16le",o2],check=True)
            open(f"{D}/parts.txt","w").write("\n".join(L)); subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{D}/parts.txt","-c","copy",f"{D}/cut.mov"],check=True); shutil.rmtree(f"{D}/parts")
        json.dump(F, open(f"{D}/keep.json", "w")); sf.write(f"{D}/tight.wav", np.concatenate(o), 16000); print(n, len(P), "pieces", round(sum(b - a for a, b in F) / 30, 1), "s")
