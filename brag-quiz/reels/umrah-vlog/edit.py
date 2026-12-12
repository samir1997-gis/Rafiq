#!/usr/bin/env python3
"""The owner's Madinah vlog (30 Nov 2026): eleven DJI clips from Drive "umrah" (ids in BROLL.md). The best take of each line, retakes
and the "if the camera will flip" aside out, b-roll between. Within a talking span, cuts land in real silence as reels/dajjal-video/edit.py
does (speech measured against the room; 0.08 s before a word, 0.20 s after). B-roll spans are taken as they are.

  python3 edit.py SRC WORK full|benefits   → WORK/clip.mp4 (30 fps, one piece) and WORK/chunks.json, ready for reel.py WORK words / base
"""
import json, os, subprocess, sys
import numpy as np
SRC, W, CUT = sys.argv[1], sys.argv[2], sys.argv[3]
VLOG = [
    ("0136", 0.0, 5.5, "talk"),     # SubhanAllah, I'm just sat here after Fajr salah in Masjid an-Nabawi.
    ("0136", 11.2, 15.5, "talk"),   # It's absolutely gorgeous, really peaceful. (the camera already turned to the masjid)
    ("0136", 16.3, 23.2, "talk"),   # And have a look at the sunrise behind me. Honestly, the sun rises in Medina like no other place.
    ("0142", 1.0, 5.2, "talk"),     # As you can see, we've just caught the umbrellas opening
    ("0139", 0.0, 6.5, "talk"),     # It's really chilly out here, you'll see loads of people wearing coats and jumpers
    ("0139", 12.6, 15.35, "talk"),  # and you can really feel the peace over here, it's not like in Mecca.
]
PHRASES = [
    ("0139", 27.5, 31.25, "talk"),  # I want to give you some key phrases that you will need if you're coming to Medina,
    ("0139", 33.3, 35.6, "raw"),    # (by ear: speech ends 35.58, "like" starts 35.72) a lot of people here don't actually speak English.
    ("0139", 42.3, 45.7, "talk"),   # The first one is bikam, which is asking how much.
    ("0145", 62.05, 68.5, "talk"),  # Or if you want your taxi driver to take you somewhere, you say: bikam ila funduq Hilton. (better than 0139's)
    ("0145", 39.42, 46.85, "raw"),  # (by ear: "because" starts at 47.02) If you're able to say this to the shopkeepers or the taxi drivers, you won't get the tourist prices, you'll get the local prices.
    ("0140", 0.0, 12.0, "talk"),    # And if you want to ask where something is: law samaḥt, ayna … So if you're looking for a shopping mall: law samaḥt, ayna s-sūq.
    ("0141", 0.0, 14.6, "talk"),    # Where's the nearest something: ayna aqrab ḥammām? … ayna aqrab maṭʿam?
    ("0145", 0.0, 4.95, "talk"),    # And the last sentence that will really help you is asking someone what time is something:
    ("0145", 12.1, 14.66, "raw"),   # you can say: matā ṣalāt al-maghrib? (his third go; the words file has no Arabic, so the edges are by ear)
]
END = [("0143", 20.0, 23.5, "broll")]  # the umbrellas open over the courtyard, under the end card
SPANS = (VLOG + PHRASES + END) if CUT == "full" else (PHRASES + END)

def energy(clip):
    wav = os.path.join(W, f"a{clip}.wav")
    if not os.path.exists(wav): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/c{clip}.mp4", "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))[::160] + 1e-9)     # 10 ms steps

# Outdoors the crowd is only ~10 dB under the voice, so silences can't be found by level. Each span is one continuous line, kept whole
# with its own pauses; only its two edges are cut: from the words (Whisper) inside it, 0.12 s before the first, 0.30 s after the last
# (Whisper's word ends are early), never into a neighbouring word, each edge moved to the quietest 10 ms within 0.1 s.
os.makedirs(W, exist_ok=True); segs = []
for clip, a, b, kind in SPANS:
    if kind in ("broll", "raw"): segs.append((clip, a, b)); continue
    ws = json.load(open(f"{SRC}/c{clip}.words.json")); e = energy(clip)
    inn = [k for k, w in enumerate(ws) if w["s"] >= a - 0.05 and w["s"] <= b]
    k0, k1 = inn[0], inn[-1]
    lo = max(ws[k0 - 1]["e"] if k0 else 0.0, ws[k0]["s"] - 0.12)
    hi = min(ws[k1 + 1]["s"] - 0.03 if k1 + 1 < len(ws) else len(e) / 100, ws[k1]["e"] + 0.30)
    snap = lambda t, a0, b0: (int(t * 100) - 10 + int(np.argmin(e[max(0, int(t * 100) - 10):int(t * 100) + 10]))) / 100 if a0 <= t <= b0 else t
    s0 = max(lo, snap(lo, 0, 1e9)); s1 = min(hi, max(snap(hi, 0, 1e9), ws[k1]["e"] + 0.15))      # never into a neighbouring word
    t = max(0, s0)                                    # a pause over 0.8 s inside the line is shortened: cut 0.3 s after a word, 0.12 s before the next
    for k in range(k0, k1):
        if ws[k + 1]["s"] - ws[k]["e"] > 0.8: segs.append((clip, round(t, 3), round(ws[k]["e"] + 0.3, 3))); t = ws[k + 1]["s"] - 0.12
    segs.append((clip, round(t, 3), round(s1, 3)))
# 0145 (the taxi line) begins with "Or": kept, it reads as "or, to a taxi driver".
# Words taken out inside a line (owner, 30 Nov 2026): the "al" of "ayna aqrab al-ḥammām" (the course teaches أَقْرَبُ حَمّامٍ):
# between the quiet dips after "aqrab" (5.84) and before "ḥammām" (6.08).
REMOVE = [("0141", 5.84, 6.08)]
for clip, x0, x1 in REMOVE:
    out = []
    for c, a, b in segs:
        if c == clip and a < x0 and x1 < b: out += [(c, a, x0), (c, x1, b)]
        else: out.append((c, a, b))
    segs = out
parts = []
for k, (clip, a, b) in enumerate(segs):
    out = os.path.abspath(os.path.join(W, f"seg{k:02d}.mov")); parts.append(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", f"{SRC}/c{clip}.mp4", "-t", f"{b - a:.3f}", "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", "fps=30,scale=1728:3072,setsar=1", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out], check=True)
open(os.path.join(W, "parts.txt"), "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(W, "parts.txt"), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                os.path.join(W, "clip.mp4")], check=True)
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(W, "clip.mp4")], capture_output=True, text=True).stdout)
json.dump([[0.0, round(d - 0.05, 3)]], open(os.path.join(W, "chunks.json"), "w"))      # already cut: the template keeps it as one piece
json.dump(segs, open(os.path.join(W, "segs.json"), "w"))
print(len(segs), "segments,", round(d, 1), "s")
