#!/usr/bin/env python3
"""The owner's six shukr clips (1 Jan 2027, #421): "add some captions, take any long pauses out. Don't remove any pauses that are there
for effect, just the ones where I'm thinking". Nothing else: no grade, zooms, music or effects.
  python3 edit.py WORK cut NAME...     picks the best take of each line (EDL, seconds in the source) → WORK/NAME/cut.mov, cut.wav
EDL: (start, end, silence after it). Silence is the room's own, never longer than what was there. Inside a span everything is as he said it."""
import json, subprocess, sys
FPS = 30000 / 1001
EDL = {   # N = the next pause is for effect or natural and stays as it was
 "192": [(.31,5.90,.55),(18.82,21.92,.6),(45.18,48.37,.6),(54.85,65.50,.8),(66.87,80.28,.75),(94.58,98.85,.45),(103.04,107.11,.5),(111.95,117.71,.55),
         (122.88,127.23,.5),(128.37,129.32,.45),(130.92,139.77,.7),(144.07,152.39,.8),(158.76,162.66,.9),(172.69,185.73,.9),(192.22,196.93,.6),(198.84,203.67,.6)],
 "193": [(8.19,11.25,.9),(18.12,29.50,.8),(31.71,35.98,.6),(39.92,47.05,.5),(54.45,55.97,.5),(62.02,65.18,.8),(71.15,76.14,1.0),(81.30,82.60,.7),(84.13,84.87,.8),
         (90.28,93.05,.45),(97.54,99.44,.7),(105.37,108.17,.6),(109.99,113.75,.6),(117.34,120.46,.8),(124.17,125.73,.6)],
 "194": [(11.18,15.92,.9),(19.28,26.35,.5),(30.42,33.05,.8),(43.03,49.42,.45),(55.83,58.61,.6),(63.39,68.40,.9),(86.82,95.96,.9),(109.19,112.76,.6),(116.82,121.33,.8),(124.75,127.97,.6)],
 "195": [(1.80,21.61,.7),(33.38,37.53,.8),(51.98,59.99,.6),(65.04,69.49,.7),(74.56,80.21,1.0),(92.70,103.86,.7),(119.31,121.76,.4),(128.37,129.44,1.0),(138.65,145.76,.6)],
 "196": [(5.48,9.44,1.0),(21.28,24.32,.7),(29.34,33.45,.6),(40.77,44.18,.9),(49.82,56.38,.9),(83.04,100.18,.9),(112.60,117.34,.9),(126.81,139.17,.6),(149.38,154.06,.6)],
 "197": [("196",5.48,9.44,.8),(8.10,19.40,.6),(29.76,41.50,.45),(45.54,52.78,.8),(55.42,57.22,.5),(58.11,60.66,.25),(61.94,97.55,1.0),(110.63,117.12,.3),(121.66,133.06,.7),
         (135.67,165.72,.8),(171.69,187.0,.0),(191.63,194.10,.7),(205.30,209.71,.6)],
 # #422: the two takes in the other room (200, 201), mixed and reordered: hook, body, rehook, payoff, ask
 "A": [("200",1.27,7.16,.55),("200",31.28,33.48,.35),("201",33.70,41.56,.14),("201",44.50,46.22,.5),("201",46.80,56.92,-.32),
       ("200",108.50,112.33,.4),("200",112.95,118.22,.45),("200",119.75,123.25,.7),
       ("200",174.48,175.44,.35),("200",182.69,184.65,.35),("200",193.42,195.81,.45),("200",197.65,199.37,.4),("200",203.34,204.80,-.3),("200",208.42,215.10,.8),
       ("200",218.27,223.4,.5),("200",227.57,231.03,-.3),("200",143.0,147.33,.6),("200",150.34,151.49,.45),("200",152.46,153.91,.8),("201",125.55,129.26,.7)],
 "B": [("200",131.05,139.24,-.32),("200",19.40,26.16,.25),("200",26.81,28.45,.4),("200",29.45,30.56,.7),("200",31.28,33.48,.3),("201",24.66,30.10,.5),("200",97.97,105.20,.75),
       ("201",62.20,64.11,.35),("201",65.60,67.72,.35),("201",68.85,70.46,.8),("201",71.96,79.02,.5),("201",79.50,83.85,.8),
       ("201",86.47,91.25,.4),("201",92.25,94.73,.4),("200",164.89,173.17,.85),("201",99.65,102.9,.4),("201",103.53,107.51,.8),("201",125.55,129.26,.7)],
}
def chunks(n):
    E = [e if isinstance(e[0], str) else (n, *e) for e in EDL[n]]; out = []; before = 0 if n == "B" else .10      # B opens mid-sentence ("because | there is a simple way"): no lead-in
    for i, (src, a, b, g) in enumerate(E):
        hard = g < 0; g = abs(g)                    # a minus: he runs straight on into words we drop, so cut there and take the pause from the next piece
        post = .02 if hard else min(.30, g * .6) if g < .8 else g * .55
        s, e = a - before, b + post; f = round((e - s) * FPS); out.append((src, round(s, 3), f)); before = g - post
    return out
if __name__ == "__main__":
    W = sys.argv[1]
    for n in sys.argv[3:]:
        C = chunks(n); L = []      # one piece at a time: a dozen 3K decoders at once run out of memory
        for i, (src, s, f) in enumerate(C):
            d = f / FPS; o = f"{W}/{n}/p{i:02}.mov"; L.append(f"file '{o}'")
            subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{s:.3f}","-t",f"{d+.3:.3f}","-i",f"{W}/{src}/clip.mp4","-frames:v",str(f),"-vf","fps=30000/1001,scale=1080:1920:flags=lanczos,setsar=1",
                "-af",f"aresample=48000,atrim=duration={d:.6f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-.03:.4f}:d=0.03","-map","0:v:0","-map","0:a:0",
                "-c:v","libx264","-crf","13","-preset","veryfast","-pix_fmt","yuv420p","-c:a","pcm_s16le",o],check=True)
        open(f"{W}/{n}/parts.txt","w").write("\n".join(L))
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{W}/{n}/parts.txt","-c","copy",f"{W}/{n}/cut.mov"],check=True)
        subprocess.run(["ffmpeg","-v","error","-y","-i",f"{W}/{n}/cut.mov","-vn","-ac","1","-ar","16000",f"{W}/{n}/cut.wav"],check=True)
        print(n, round(sum(f for *_, f in C) / FPS, 1), "s")
