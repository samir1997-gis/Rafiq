#!/usr/bin/env python3
"""Writes every sound exactly as heard (wav2vec2), where a tidy transcript hides repeats, stumbles and clipped words.
  python3 listen.py WORK NAME       each piece of the cut: its first and last words in the raw clip [with the words just outside] and as cut
  python3 listen.py WORK file.mp4   a whole finished file, with words said twice in a row pointed out
Needs WORK/ctc/vocab.json and model_quantized.onnx, from huggingface.co/Xenova/wav2vec2-base-960h (resolve/main/ and resolve/main/onnx/)."""
import json, subprocess, sys, numpy as np, onnxruntime as ort, soundfile as sf
W = sys.argv[1]; V = {v: k for k, v in json.load(open(f"{W}/ctc/vocab.json")).items()}; o = ort.SessionOptions(); o.intra_op_num_threads = 2
M = ort.InferenceSession(f"{W}/ctc/model_quantized.onnx", o)
def raw(x, t0=0):                                 # [(word, start, end)]
    x = (x - x.mean()) / (x.std() + 1e-7); L = M.run(None, {M.get_inputs()[0].name: x[None].astype(np.float32)})[0][0].argmax(1); out = []; c = ""; s = e = 0; p = -1
    for i, k in enumerate(L):
        t = t0 + i * .02
        if k != p and V[k] != "<pad>":
            if V[k] == "|":
                if c: out.append((c.lower(), s, e)); c = ""
            else:
                if not c: s = t
                c += V[k]; e = t + .02
        p = k
    return out + ([(c.lower(), s, e)] if c else [])
say = lambda w: " ".join(f"{k[0]}@{k[1]:.1f}" for k in w)
def pieces(n):
    X = {}
    for i, (c, a, b) in enumerate(json.load(open(f"{W}/{n}/pieces.json"))):
        if c not in X: X[c] = sf.read(f"{W}/{c}/audio.wav", dtype="float32")[0]
        x = X[c]; u = max(0, a - 1.2); v = max(0, b - 2); q = x[int(a * 16000):int(b * 16000)]; S = raw(x[int(u * 16000):int((a + 2) * 16000)], u); E = raw(x[int(v * 16000):int((b + 1.2) * 16000)], v)
        A = raw(np.pad(q[:32000], 4800), a - .3); B = raw(np.pad(q[-32000:], 4800), b - min(2, b - a) - .3)
        print(f"{i} {c} {a:.2f}-{b:.2f} | raw [{say([w for w in S if w[2] <= a + .1][-1:])}] {say([w for w in S if w[2] > a + .1][:2])} … {say([w for w in E if w[1] < b - .03][-2:])} [{say([w for w in E if w[1] >= b - .03][:1])}] | cut {say(A[:2])} … {say(B[-2:])}")
def whole(f):
    x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","16000","-f","f32le","-"], capture_output=True, check=True).stdout, np.float32); w = []; t = 0
    while t < len(x) / 16000:
        u = max(0, t - 1); w += [k for k in raw(np.pad(x[int(u * 16000):int((t + 13) * 16000)], (4800 * (t == 0), 0)), u - .3 * (t == 0)) if (t <= k[1] or t == 0) and k[1] < t + 12]; t += 12
    print(" ".join(k[0] for k in w)); q = [k[0] for k in w]
    for k in (4, 3, 2, 1):
        for i in range(len(q)):
            for g in range(3):
                if len(q[i + k + g:i + 2 * k + g]) == k and q[i:i + k] == q[i + k + g:i + 2 * k + g]: print(f"  twice? {w[i][1]:.1f}s", " ".join(q[i:i + 2 * k + g]))
for a in sys.argv[2:]: print("==", a); whole(a) if a.endswith((".mp4", ".mov")) else pieces(a)
