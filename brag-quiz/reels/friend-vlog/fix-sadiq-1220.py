#!/usr/bin/env python3
"""His cut (RAW/vlog/1220.mp4) ends "على نعمة الصّادِق الطيب" (ṣādiq, "truthful"); he meant الصَّدِيق (ṣadīq, "friend").
The owner asked for the audio to say ṣadīq (20 Dec 2026). Same voice, same recording: keep his "aṣ-ṣ" (to 14.56 s), lay the "-adī"
of his own صديقي from the first line over the "-ādi", then his own q: the timing after it is unchanged, so it stays in sync with his lips. Video copied untouched.

  python3 fix-sadiq-1220.py clip.mp4 fixed.mov      (pcm audio, so a .mov)
"""
import subprocess, sys, tempfile
import numpy as np, wave
SRC, OUT = sys.argv[1], sys.argv[2]
KEEP_TO = 14.56      # end of his ṣ
Q_FROM = 15.00       # his own q (closure, then the release into "aṭ-ṭayyib"), kept from here on
TAKE = (3.85, 4.12)  # "-adī" in his صديقي (first line)
STRETCH = 0.75       # slowed a little (pitch and voice kept) towards the length of his "-ādi"; the q closure is held for the rest
CLOSURE = (15.01, 15.09)   # his q closure, near silence, before the release at 15.11
XF = 0.008
T = tempfile.mkdtemp()

def wav(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(t)] if t else []) + ["-i", path]   # -t on the input: the stretch makes it longer
    cmd += (["-af", af] if af else []) + ["-vn", "-ac", "2", "-ar", "44100", "-c:a", "pcm_s16le", f"{T}/x.wav"]
    subprocess.run(cmd, check=True)
    w = wave.open(f"{T}/x.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)

sr = 44100
full = wav(SRC)
a, q, x = int(KEEP_TO * sr), int(Q_FROM * sr), int(XF * sr)
piece = wav(SRC, TAKE[0] - XF, TAKE[1] - TAKE[0] + 2 * XF, f"rubberband=tempo={STRETCH}:formant=preserved")
n = len(piece)
ramp = np.linspace(0, 1, x)[:, None]
piece[:x] = full[a - x:a] * (1 - ramp) + piece[:x] * ramp            # out of his ṣ
end = a - x + n                                                        # where "-adī" ends
assert end < q, "the stretched -adī runs past his q"
out = full.copy()
out[a - x:end] = piece
# from there to his q: the hush of his own q closure (CLOSURE, before the release), repeated as needed, never the release itself
c = full[int(CLOSURE[0] * sr):int(CLOSURE[1] * sr)]
fill = np.concatenate([c] * (int((q - end) / len(c)) + 2))[:q - end + 2 * x].copy()
fill[:x] = piece[-x:] * (1 - ramp) + fill[:x] * ramp
fill[-x:] = fill[-x:] * (1 - ramp) + full[q:q + x] * ramp
out[end - x:q + x] = fill
w = wave.open(f"{T}/fixed.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes(np.clip(out, -32768, 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", f"{T}/fixed.wav", "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "pcm_s16le", "-shortest", OUT], check=True)
print("fixed", OUT)
