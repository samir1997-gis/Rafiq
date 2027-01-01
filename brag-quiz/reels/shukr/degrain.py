#!/usr/bin/env python3
"""The dark doorway beside him (200, 201) carries the camera's speckle, and it crawls ("it looks a bit grainy", 1 Jan 2027). Puts only that empty
doorway softly out of focus; he, his hands and his sleeves are left exactly as they are.
  python3 degrain.py in.mov out.mov"""
import subprocess, sys, cv2, numpy as np
a, b = sys.argv[1:3]; w, h, X, Y = 1080, 1920, 290, 760; cv2.setNumThreads(2)
d = subprocess.Popen(["ffmpeg","-v","error","-i",a,"-f","rawvideo","-pix_fmt","bgr24","-"], stdout=subprocess.PIPE, bufsize=w*h*3)
e = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-i",a,"-map","0:v","-map","1:a","-c:v","libx264","-crf","11","-preset","veryfast","-g","30","-x264-params","aq-mode=3","-pix_fmt","yuv420p","-c:a","copy","-shortest",b], stdin=subprocess.PIPE)
fade = np.minimum(1, (Y - np.arange(Y)) / 120).astype(np.float32)[:, None]; RN = np.random.default_rng(1); col = np.arange(X)[None]; G = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)
while True:
    buf = d.stdout.read(w * h * 3)
    if len(buf) < w * h * 3: break
    im = np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy(); p = im[:Y, :X].astype(np.float32); s = G(p, 5); B, Gr, Rd = s[..., 0], s[..., 1], s[..., 2]
    me = cv2.dilate(((Rd - Gr > 13) | (Rd - B > 26)).astype(np.uint8), np.ones((25, 25)))                     # skin and robe: his
    edge = np.median(np.argmax(s[40:400].max(2) > 145, 1)); edge = edge if 60 < edge < X else X - 30                              # where the white door frame starts
    door = ((col < edge - 4) & (me == 0)).astype(np.float32); n = G(door, 11)[..., None] + 1e-3; soft = G(p * door[..., None], 11) / n
    k = (np.minimum(door, G(door, 3)) * fade)[..., None]; im[:Y, :X] = np.clip(p * (1 - k) + soft * k + RN.random((Y, X, 1), np.float32) * k + .5 * (1 - k), 0, 255).astype(np.uint8); e.stdin.write(im.tobytes())
e.stdin.close(); assert e.wait() == 0
