#!/usr/bin/env python3
"""Bang-on cuts (owner, 1 Jan 2027: "you start when I start speaking, not half a second before, or while I'm breathing in"; "you've included
frames where I'm looking down at my phone"). Works on WORK/NAME/cut.mov (edit.py's best takes): finds where his VOICE starts and stops (pitch
in the sound, so a breath doesn't count), then
  at every cut: 0.03 s before the first sound, 0.06 s after the last;  inside a take: a pause under 0.45 s is left alone, a longer one is cut
  the same way, unless it's in EFFECT (then that long);  and a frame with the head down and the lids shut (gaze.json) never survives in a pause.
  python3 tight.py WORK plan NAME...   → keep.json, tight.wav, a list of the joins
  python3 tight.py WORK cut NAME...    → tight.mov (1080x1920, 30 fps, graded as the Ramadan reels)"""
import json, subprocess, sys, numpy as np
from edit import chunks, FPS
PRE, POST, LONG = .035, .07, .45
EFFECT = {"194": [(2.4, 3.7, .6), (34.0, 35.9, .45)], "195": [(7.0, 8.0, .4)], "196": [(4.4, 5.7, .4), (44.3, 47.0, .45)], "193": [(3.2, 4.2, .35)]}   # (from, to, length) in cut.mov
DROP = {"B": [(60.85, 63.2)]}        # "then it's not about you planning and writing": read off the phone
def joins(n):
    t = 0; out = []
    for _, _, f in chunks(n): t += (round(f / FPS * 30) / 30 if n in "AB" else f / FPS); out.append(t)
    return out[:-1]
def speech(x, r=16000, hop=160):
    """10 ms steps: voiced = loud enough and periodic; then the hissy start or end of the word (s, t, sh, f) that touches it."""
    N = len(x) // hop; X = np.pad(x, 480); win = np.hanning(960); lo = np.zeros(N); hi = np.zeros(N); per = np.zeros(N)
    fr = np.fft.rfftfreq(960, 1 / r); L = (fr > 100) & (fr < 1000); H = (fr > 2200) & (fr < 7500)
    for i in range(N):
        s = X[i * hop:i * hop + 960] * win; F = np.abs(np.fft.rfft(s)) ** 2; lo[i] = F[L].sum(); hi[i] = F[H].sum()
        ac = np.fft.irfft(np.abs(np.fft.rfft(s, 2048)) ** 2); per[i] = ac[50:200].max() / (ac[0] + 1e-12)
    lo = 10 * np.log10(lo + 1e-9); hi = 10 * np.log10(hi + 1e-9); pl, ph = np.percentile(lo, 92), np.percentile(hi, 92)
    v = ((lo > pl - 24) & (per > .33)) | (lo > pl - 15); S = []; i = 0
    while i < N:
        if v[i]:
            j = i
            while j < N and v[j]: j += 1
            if j - i >= 4: S.append([i, j])
            i = j
        else: i += 1
    for s in S:
        k = s[0]                                        # a soft start ("the", "pr-") and a soft end ("-where", "-ful", "-nakum"): follow the voice until it dies away
        while k > 0 and s[0] - k < 12 and ((lo[k - 1] > pl - 33 and per[k - 1] > .45) or hi[k - 1] > ph - 22): k -= 1
        z = next((m for m in range(k, max(0, k - 13), -1) if hi[m] > ph + 3), None)      # a long hiss ("sh-ukr"), or one before a closed mouth ("s-top", "s-tart"); a breath isn't this loud
        if z is not None:
            while z > 0 and s[0] - z < 40 and hi[z - 1] > ph - 8: z -= 1
            k = z
        s[0] = k; k = s[1]
        while k < N - 1 and k - s[1] < 35 and lo[k] > pl - 40 and per[k] > .3: k += 1
        q = k                                           # and a hiss after a closed mouth ("wat-ched", "si-x")
        for m in range(q, min(N, q + 20)):
            if hi[m] > ph - 28 and m - k <= 9: k = m + 1
        s[1] = k
    M = []
    for a, b in S:
        if M and a - M[-1][1] <= 9: M[-1][1] = max(b, M[-1][1])
        else: M.append([a, b])
    return [(a / 100, b / 100) for a, b in M if b - a >= 6]
def plan(n, W):
    import soundfile as sf
    x, _ = sf.read(f"{W}/{n}/cut.wav", dtype="float32"); S = speech(x); J = joins(n); g = json.load(open(f"{W}/{n}/gaze.json")); END = len(x) / 16000
    down = [i / 10 for i, v in enumerate(g) if v[0] is not None and ((v[0] > 15 and v[3] > .3) or v[0] > 30)]
    S = [q for q in S if not any(a < (q[0] + q[1]) / 2 < b for a, b in DROP.get(n, []))]
    K = [[max(0, S[0][0] - PRE), None]]; log = []
    for (a0, a1), (b0, b1) in zip(S, S[1:]):
        gap = b0 - a1; cut = any(a1 - .12 <= j <= b0 + .12 for j in J); dn = any(a1 < (p + q) / 2 < b0 for p, q in DROP.get(n, [])) or any(a1 - .05 <= d <= b0 + .05 for d in down)
        eff = next((l for f, t, l in EFFECT.get(n, []) if f <= a1 and b0 <= t and not dn), None)
        if gap <= PRE + POST + .03 or (not cut and not dn and gap < LONG): continue
        if eff and eff < gap: pa, pb = eff * .65, eff * .35
        elif eff: continue
        else: pa, pb = POST, PRE
        K[-1][1] = a1 + pa; K.append([b0 - pb, None]); log.append((round(a1, 2), round(gap, 2), "join" if cut else "pause", "DOWN" if dn else ""))
    K[-1][1] = min(END, S[-1][1] + .18); F = [[round(a * 30), round(b * 30)] for a, b in K]; F = [f for f in F if f[1] > f[0]]
    for f in F:                                      # the head already dropping as the last word fades: out before it shows
        t = [d for d in down if 0 <= f[1] / 30 - d < .2 and d > f[0] / 30 + .4]
        if t: f[1] = int((min(t) - .04) * 30)
    for f in F:                                      # lids shut in the last tenth of a second, after the word: trimmed as well
        c = 0
        while c < 3 and f[1] - f[0] > 15 and g[min(len(g) - 1, round((f[1] - 1) / 3))][3] > .4: f[1] -= 1; c += 1
    for a, b in TRIM.get(n, []):                     # air and a breath the voice follower kept, heard and trimmed by hand
        for f in F:
            f[0] = b if f[0] == a else f[0]; f[1] = b if f[1] == a else f[1]
    left = [d for d in down if any(a / 30 <= d < b / 30 for a, b in F)]
    json.dump(F, open(f"{W}/{n}/keep.json", "w")); o = np.concatenate([x[int(a / 30 * 16000):int(b / 30 * 16000)] for a, b in F]); sf.write(f"{W}/{n}/tight.wav", o, 16000)
    S2 = speech(o); gaps = [round(b[0] - a[1], 2) for a, b in zip(S2, S2[1:])]; miss = [round(j, 1) for j in J if not any(abs(j - l[0]) < 1.2 and l[2] == "join" for l in log)]
    print(f"{n}: {END:.1f} → {len(o)/16000:.1f} s, {len(F)} pieces; longest gaps left {sorted(gaps)[-6:]}; joins with no gap found {miss}; head down while speaking at {left}")
TRIM = {"194": [(1034, 1027), (1066, 1069)], "196": [(1356, 1349), (1359, 1361)], "197": [(2275, 2269)]}   # a cut's frame → where it goes instead
def glances(n, W):
    """Per piece: how many frames at its start his eyes are still coming up from the phone, and at its end his head is already going down
    (gaze.json: 10 a second, head pitch, yaw, eyes down, lids). The sound is never touched: only the picture is led in later or out earlier."""
    F = json.load(open(f"{W}/{n}/keep.json")); g = np.array([[np.nan] * 4 if v[0] is None else v[:4] for v in json.load(open(f"{W}/{n}/gaze.json"))], float); md = np.nanmedian(g, 0); o = []
    for a, b in F:
        k = np.arange(a, b); q = np.stack([np.interp(k / 3, np.arange(len(g)), np.nan_to_num(g[:, c], nan=md[c])) for c in range(4)], 1); m = np.median(q, 0)
        bad = (q[:, 3] > md[3] + .22) | (q[:, 0] > max(m[0], md[0]) + 7) | (q[:, 2] > md[2] + .2); out = (q[:, 3] > md[3] + .25) & (q[:, 0] > m[0] + 4) | (q[:, 0] > m[0] + 14); N = len(k); s = e = 0
        while s < min(7, N // 4) and bad[s]: s += 1
        while e < min(5, N // 4) and out[N - 1 - e]: e += 1
        o.append((s + 1 if s > 1 else 0, e + 1 if e > 1 else 0))
    return o
def cut(n, W):
    """The pieces joined: the camera's drifting colour (green, then purple) evened out by the wall behind him, so a join doesn't show as a colour
    jump; every other piece a touch closer (8%), so a join reads as a new shot, not a skip."""
    import cv2, soundfile as sf
    AB = n in "AB"; F = json.load(open(f"{W}/{n}/keep.json")); w, h = (1404, 2496) if AB else (1080, 1920)
    sm = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{W}/{n}/cut.mov","-vf","fps=30,scale=108:192","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout, np.uint8).reshape(-1, 192, 108, 3)
    wall = (sm[:, 20:58, 82:106] if AB else sm[:, 26:52, 4:36]).reshape(len(sm), -1, 3).astype(float); wall = np.median(wall, 1); k = np.ones(9) / 9
    wall = np.stack([np.convolve(np.pad(wall[:, c], 4, "edge"), k, "valid") for c in range(3)], 1); lum = wall.mean(1); ref = np.median(lum)
    tint = np.median(wall / lum[:, None], 0); tint = np.array([1.012, 1.0, .988]) if not AB else tint * .5 + np.array([1.0, 1.0, 1.0]) * .5
    gain = np.clip(tint * (lum[:, None] * .5 + ref * .5) / wall, .8, 1.25)
    Z = []; z = 0; last = -9; t = 0
    for a, b in F:
        if t - last >= 1.5: z = 1 - z if t else 0; last = t
        Z.append(1.08 if z else 1.0); t += (b - a) / 30
    json.dump(Z, open(f"{W}/{n}/zoom.json", "w"))
    cv2.setNumThreads(2); dec = subprocess.Popen(["ffmpeg","-v","error","-i",f"{W}/{n}/cut.mov","-vf","fps=30","-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE, bufsize=w*h*3)
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-crf","11","-preset","veryfast","-g","30","-pix_fmt","yuv420p",f"{W}/{n}/tight_v.mp4"], stdin=subprocess.PIPE)
    want = {}; GL = glances(n, W); print(n, "picture led in/out:", [(i, *q) for i, q in enumerate(GL) if any(q)])
    for i, ((a, b), (d, u)) in enumerate(zip(F, GL)):    # source frame → (zoom, how many times to write it)
        N = b - a; M = min(3 * d, N // 2); Q = min(3 * u, N // 2)
        for j in range(N):
            f = a + d + int(j * (M - d) / M) if d and j < M else b - 1 - u - int((N - 1 - j) * (Q - u) / Q) if u and j >= N - Q else a + j
            want[f] = (Z[i], want.get(f, (0, 0))[1] + 1)
    i = 0; x = np.arange(256)
    while i < F[-1][1]:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3: break
        if i in want:
            im = np.frombuffer(buf, np.uint8).reshape(h, w, 3); q = min(i, len(gain) - 1); im = cv2.LUT(im, np.clip(x[:, None] * gain[q], 0, 255).astype(np.uint8).reshape(256, 1, 3)); zz, rep = want[i]
            if zz != 1 or AB: cw, ch = int(w / zz), int(h / zz); x0, y0 = (w - cw) // 2, int((h - ch) * .3); im = cv2.resize(im[y0:y0 + ch, x0:x0 + cw], (1080, 1920), interpolation=cv2.INTER_AREA if AB else cv2.INTER_CUBIC)
            for _ in range(rep): enc.stdin.write(im.tobytes())
        i += 1
    dec.kill(); enc.stdin.close(); assert enc.wait() == 0
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{W}/{n}/cut.mov","-vn","-ac","1","-ar","48000",f"{W}/{n}/c48.wav"],check=True); s48, _ = sf.read(f"{W}/{n}/c48.wav", dtype="float32"); o = []
    for a, b in F:
        p = s48[a * 1600:b * 1600].copy(); p = np.pad(p, (0, (b - a) * 1600 - len(p))); f = np.linspace(0, 1, 240); p[:240] *= f; p[-480:] *= np.linspace(1, 0, 480); o.append(p)
    sf.write(f"{W}/{n}/t48.wav", np.concatenate(o), 48000)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{W}/{n}/tight_v.mp4","-i",f"{W}/{n}/t48.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","pcm_s16le",f"{W}/{n}/base.mov"],check=True); print(n, "cut", round(sum(b - a for a, b in F) / 30, 1), "s")
if __name__ == "__main__":
    W, step = sys.argv[1:3]
    for n in sys.argv[3:]: {"plan": plan, "cut": cut}[step](n, W)
