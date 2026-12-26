"""Makes a spoken line more whispered: a whispered copy (the same mouth shapes, driven by noise instead of the voice) laid under it.
python3 breathe.py in.mp3 out.mp3 [amount 0-1, default .5]"""
import subprocess, sys, numpy as np
from scipy.linalg import solve_toeplitz
from scipy.signal import lfilter, butter, sosfilt
SR = 44100; f, o, a = sys.argv[1], sys.argv[2], float((sys.argv + [.5])[3])
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
n, h, p = 1536, 384, 46; w = np.hanning(n); r = np.random.default_rng(7); y = np.zeros(len(x) + n); g = np.zeros(len(x) + n); pre = np.append(x[0], x[1:] - .95 * x[:-1])
for i in range(0, len(x) - n, h):
    s = pre[i:i + n] * w; e = (s ** 2).sum()
    if e > 1e-7:
        c = np.correlate(s, s, "full")[n - 1:n + p]; c[0] *= 1.0005; k = solve_toeplitz(c[:p], c[1:p + 1]); q = lfilter([1], np.r_[1, -k], r.standard_normal(n)) * w; y[i:i + n] += q * np.sqrt(e / (q ** 2).sum()) * w
    g[i:i + n] += w ** 2
y = (y / np.maximum(g, .3))[:len(x)]; y = sosfilt(butter(2, 350, "high", fs=SR, output="sos"), y); y *= np.sqrt((x ** 2).mean() / (y ** 2).mean())
v = sosfilt(butter(1, 200, "high", fs=SR, output="sos"), x); m = np.cos(a * np.pi / 2) * v + np.sin(a * np.pi / 2) * y; m = (m / abs(m).max() * .7).astype(np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-16:TP=-2", "-ar", "44100", "-b:a", "192k", o], input=m.tobytes(), check=True)
