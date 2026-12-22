#!/usr/bin/env python3
"""Render out/index.html frame by frame (3D by SwiftShader, so no graphics card needed) in a few browsers at once, then add out/audio.wav.
  python3 render.py out/raw.mp4 [--workers 3]      python3 render.py --stills 0 1.5 3      (out/still-<t>.jpg)"""
import os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "stop" if os.environ.get("VERSION") == "stop" else ""); FPS = 30
def page(p):
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.on("pageerror", lambda e: print("PAGE ERROR", e, flush=True)); pg.goto("file://" + os.path.join(OUT, "index.html")); pg.evaluate("document.fonts.ready.then(()=>frame(0))"); pg.wait_for_timeout(400); return b, pg
def part(a):
    i, f0, f1 = a; seg = os.path.join(OUT, f"seg{i:02d}.mp4"); t0 = time.time()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-threads", "1", "-pix_fmt", "yuv420p", seg], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg = page(p)
        for f in range(f0, f1): pg.evaluate(f"frame({f / FPS:.5f})"); enc.stdin.write(pg.screenshot(type="jpeg", quality=95))
        b.close()
    enc.stdin.close(); enc.wait(); print(f"seg {i} frames {f0}-{f1} {time.time() - t0:.0f}s", flush=True); return seg
if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        with sync_playwright() as p:
            b, pg = page(p)
            for t in sys.argv[2:]: pg.evaluate(f"frame({t})"); pg.screenshot(path=os.path.join(OUT, f"still-{t}.jpg"), type="jpeg", quality=92)
            b.close(); sys.exit()
    w = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 3
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(OUT, "audio.wav")])); n = round(dur * FPS); step = 60
    jobs = [(i, a, min(n, a + step)) for i, a in enumerate(range(0, n, step))]
    only = [int(x) for x in sys.argv[sys.argv.index("--segs") + 1].split(",")] if "--segs" in sys.argv else None      # re-render just these 2-second pieces
    with ProcessPoolExecutor(w) as ex: list(ex.map(part, [j for j in jobs if only is None or j[0] in only]))
    segs = [os.path.join(OUT, f"seg{i:02d}.mp4") for i, _, _ in jobs]
    open(os.path.join(OUT, "segs.txt"), "w").write("".join(f"file '{s}'\n" for s in segs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "segs.txt"), "-i", os.path.join(OUT, "audio.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", sys.argv[1]], check=True); print("done", n, "frames")
