#!/usr/bin/env python3
"""Video 9 (#423; owner, 1 Jan 2027: "taking the best bits from each video to create one perfect script"): the strongest lines of 193, 194 and 196,
from their finished cuts (WORK/NAME/base.mov, t48.wav, config.json). The order was chosen in tools/typesafe-exp/shukr_best_script.py: it opens on "stop
saying alhamdulillah if that's where it ends" and closes on "then say alhamdulillah and actually mean it"; "you don't deserve a better 2027" is the rehook.
  python3 best.py WORK all|config    → WORK/best/base.mov, t48.wav, config.json; then reel.py layers, final.py mux best"""
import json, os, re, subprocess, sys, numpy as np, soundfile as sf
from final import RT
W = sys.argv[1]; D = f"{W}/best"; os.makedirs(D, exist_ok=True); J = lambda n, f: json.load(open(f"{W}/{n}/{f}.json"))
CUT = [("194", 0, 11, {}), ("193", 0, 0, {}), ("193", 3, 3, {}), ("193", 6, 14, {}), ("196", 0, 14, {0: 1.12}), ("194", 12, 14, {12: 1.1})]     # clip, first and last piece, extra zoom where two alike would meet
# the lines the first versions showed as hook text: here they need captions
ADD = {"193": [["You", "*prayed*", "all", "year"], ["and", "you", "still", "didn't"], ["thank", "*Allah*"]], "196": [["You", "don't", "*deserve*"], ["a", "better", "*2027*"]]}
LU = lambda x: float(re.findall(r"I:\s+(-[\d.]+) LUFS", subprocess.run(["ffmpeg","-hide_banner","-f","f32le","-ar","48000","-ac","1","-i","-","-af","ebur128","-f","null","-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode())[-1])
def wall(n, a, b):
    c = subprocess.run(["ffmpeg","-v","error","-ss",str(a/30),"-t",str((b-a)/30),"-i",f"{W}/{n}/base.mov","-vf","fps=3,scale=108:192","-f","rawvideo","-pix_fmt","rgb24","-"], capture_output=True).stdout
    return np.median(np.frombuffer(c, np.uint8).reshape(-1, 192, 108, 3)[:, 26:52, 4:36].reshape(-1, 3), 0)
seg = []; T = 0
for n, i, j, zs in CUT:
    F = np.cumsum([0] + [b - a for a, b in J(n, "keep")])
    for k in range(i, j + 1): seg.append((n, int(F[k]), int(F[k + 1]), zs.get(k, 1), k, T)); T += int(F[k + 1] - F[k])
names = sorted({s[0] for s in seg}); w = {n: wall(n, min(s[1] for s in seg if s[0] == n), max(s[2] for s in seg if s[0] == n)) for n in names}; ref = np.mean(list(w.values()), 0)
au = {n: sf.read(f"{W}/{n}/t48.wav", dtype="float32")[0] for n in names}; part = lambda n: np.concatenate([au[n][a*1600:b*1600] for m, a, b, *_ in seg if m == n]); lv = {n: LU(part(n)) for n in names}; to = np.mean(list(lv.values()))
print("wall", {n: w[n].round() for n in names}, "voice", lv)
run = []                                                 # pieces that follow on in the same file go as one
for n, a, b, z, *_ in seg:
    if run and run[-1][0] == n and run[-1][2] == a and run[-1][3] == z: run[-1][2] = b
    else: run.append([n, a, b, z])
ins = []; fc = ""
for i, (n, a, b, z) in enumerate(run):
    g = ref / w[n]; ins += ["-i", f"{W}/{n}/base.mov"]; cw, ch = round(1080 / z / 2) * 2, round(1920 / z / 2) * 2
    fc += f"[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,crop={cw}:{ch}:(iw-ow)/2:(ih-oh)*0.3,scale=1080:1920:flags=lanczos,setsar=1,format=gbrp,colorchannelmixer=rr={g[0]:.4f}:gg={g[1]:.4f}:bb={g[2]:.4f},format=yuv420p[v{i}];"
fc += "".join(f"[v{i}]" for i in range(len(run))) + f"concat=n={len(run)}:v=1[v]"
o = []
for n, a, b, *_ in seg:
    p = au[n][a*1600:b*1600] * 10 ** ((to - lv[n]) / 20); o.append(np.pad(p, (0, (b - a) * 1600 - len(p))))
sf.write(f"{D}/t48.wav", np.concatenate(o), 48000)
if sys.argv[2] != "config": subprocess.run(["ffmpeg","-v","error","-y",*ins,"-i",f"{D}/t48.wav","-filter_complex",fc,"-map","[v]","-map",f"{len(run)}:a","-r","30","-c:v","libx264","-crf","10","-preset","veryfast","-g","30","-c:a","pcm_s16le",f"{D}/base.mov"], check=True)
json.dump([J(n, "pieces")[k] for n, _, _, _, k, _ in seg], open(f"{D}/pieces.json", "w"))
caps = []; P = []; E = T / 30
for n, i0, j0, _ in CUT:                                  # by whole stretch, whatever the zoom does inside it
    q = [x for x in seg if x[0] == n and i0 <= x[4] <= j0]; a, b, t = q[0][1] / 30, q[-1][2] / 30, q[0][5] / 30
    C = J(n, "config"); tw = J(n, "tw"); m = lambda x: round(min(max(x, a), b) - a + t, 2); src = list(C["caps"])
    if a == 0 and n in ADD:
        q = iter([x for x in tw if x["s"] < 6]); H = []
        for l in ADD[n]: ws = [next(q) for _ in l]; H.append([ws[0]["s"], ws[-1]["e"], [[v.strip("*").replace("'", "’"), x["s"], v[0] == "*"] for v, x in zip(l, ws)]])
        for x, y in zip(H, H[1:] + [[src[0][0]]]): x[1] = min(y[0], x[1] + .5)
        src = H + src
    for s, e, ws in src:
        ws = [x for x in ws if a - .06 <= x[1] < b - .06]
        if ws: caps.append([m(ws[0][1]), m(e), [[x[0], m(x[1]), x[2]] for x in ws]])
    P += [[m(p[0]), m(p[1]), p[2], p[3]] for p in C["panels"] if p[1] > a + .5 and p[0] < b - .5]
at = lambda word: next(x[1] for c in caps for x in c[2] if x[0].lower() == word)
P.append([at("shukur") - .1, at("when") , "card", dict(RT, top=930, cap_top=1455)]); P.sort(key=lambda p: p[0]); caps.sort(key=lambda c: c[0])
C = J("194", "config"); C.update(end=round(E, 2), caps=caps, panels=P, sections=[[0, round(E, 2)]]); json.dump(C, open(f"{D}/config.json", "w"), ensure_ascii=False, indent=1)
print("end", round(E, 1), "boxes", [(p[0], p[1], p[3].get("ref")) for p in P]); print(" / ".join(f"{c[0]:.1f} " + " ".join(x[0] for x in c[2]) for c in caps))
