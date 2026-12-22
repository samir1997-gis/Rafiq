#!/usr/bin/env python3
"""Word timings for the lines, heard by faster-whisper: brag-quiz/voice/tawakkul/<line>.words.json."""
import glob, json, subprocess, os
import numpy as np
from faster_whisper import WhisperModel
import sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../voice", sys.argv[1] if len(sys.argv) > 1 else "tawakkul"); m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
for f in sorted(glob.glob(D + "/*.mp3")):
    if os.path.exists(f[:-4] + ".words.json"): continue
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    n = os.path.basename(f)[:-4]; ar = n in ("w1", "w2", "a")
    ws = [(w.word.strip(), round(float(w.start), 2), round(float(w.end), 2)) for s in m.transcribe(x, language="ar" if ar else "en", word_timestamps=True)[0] for w in s.words]
    json.dump(ws, open(f[:-4] + ".words.json", "w"), ensure_ascii=False); print(n, round(len(x) / 16000, 2), " ".join(f"{w}@{s}" for w, s, e in ws))
