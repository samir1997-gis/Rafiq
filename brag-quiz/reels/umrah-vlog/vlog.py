#!/usr/bin/env python3
"""The Madinah vlog, as a vlog (owner, 30 Nov 2026: "this is just a vlog… no hardcore editing with sfx… simple captions just strung
together… go in order they were filmed in"; 1 Dec: "don't start with the B-roll… too much cutty… just stitch the videos together, get rid
of the mistakes… if you are adding B-roll, I should be talking over the B-roll").
He's on camera from the first frame, with a caption and a hook line on top for the first seconds. Each clip runs as filmed, pauses and all;
only mistakes and retakes come out. B-roll is laid over his voice, never on its own. His own sound, the DJI watermark out, no grade,
no zooms, no titles, no sound effects, no music.

  python3 vlog.py SRC WORK full|benefits      → WORK/vlog.mp4 (1080×1920, -14 LUFS)
"""
import json, os, subprocess, sys
import numpy as np
SRC, W, CUT = sys.argv[1], sys.argv[2], sys.argv[3]
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
# (clip, start, end, kind): keep = the clip as filmed between two words (0.12 s before the first, up to 0.30 s after the last, never into
# a neighbouring word); raw = edges set by ear (where the words file has no Arabic, or a retake sits right next to it).
VLOG = [
    ("0136", 0.0, 5.6, "keep"),     # 06:26 SubhanAllah, I'm just sat here after Fajr salah in Masjid an-Nabawi.  (out: "you can have a look
    ("0136", 11.2, 25.2, "keep"),   #       if the camera will flip") It's absolutely gorgeous… the sun rises in Medina like no other place. It's absolutely incredible.
    ("0139", 0.0, 22.3, "keep"),    # 06:30 It's really chilly out here… double layered… you can really feel the peace… it's very quiet.  (out: "anyway, so")
]
PHRASES = [
    ("0139", 27.5, 36.14, "raw"),   #       I want to give you some key phrases… a lot of people here don't actually speak English like in Mecca.
                                    #       (out, owner 1 Dec: "The first one is bikam… bikam ila l-funduq": bikam comes last, with the tip)
    ("0140", 0.22, 12.0, "raw"),    # 06:32 1 If you want to ask where something is (his "And" out: owner, 1 Dec): law samaḥt, ayna … / the market: law samaḥt, ayna s-sūq.
    ("0141", 0.0, 14.6, "keep"),    # 06:33 2, 3 the nearest: ayna aqrab ḥammām? … ayna aqrab maṭʿam?   (his "al" out: below)
]
UMBRELLAS = [("0142", 1.0, 10.8, "keep")]   # 06:34 As you can see, we've just caught the umbrellas opening… oh, they've just stopped.
LAST = [
    ("0145", 2.45, 4.85, "keep"),   # 06:38 4 asking someone what time is something,  (out: "And the last sentence that will really help you is": bikam is last now)
    ("0145", 12.1, 14.66, "raw"),   #       you can say: matā ṣalāt al-maghrib?  (his third go; the first two and "or something like that" out)
    ("0145", 20.17, 21.48, "raw"),  #       5 And the last one will really help you  (out: "this one can help you stop…", "the third one…" restarts)
    # each point once (owner, 1 Dec: "if I've already said something once… cut that bit out and just carry on"); cuts in natural gaps
    ("0145", 35.8, 43.2, "raw"),    #       prevent getting, you know, the tourist prices. If you're able to say this to the shopkeepers or the taxi drivers,
                                    #       (out: "you won't get the tourist prices,")
    ("0145", 45.62, 46.85, "raw"),  #       you'll get the local prices.   (out: "because as soon as they know you speak English… the tourist price")
    ("0145", 52.03, 68.95, "raw"),  #       And that's: how much is something. When you're going to the shop… the thobe… bikam ila funduq Hilton.
    ("0145", 69.62, 72.1, "raw"),   #       And as soon as you say that, they think you speak Arabic.   (out: "they think you have some know-how… local prices")
    ("0145", 76.68, 78.6, "raw"),   #       Believe me, I've done this so many times.   (out: "when I speak English the price is hyped up… comes down")
    ("0145", 85.05, 86.05, "raw"),  #       So remember that.
]
SPANS = VLOG + PHRASES + LAST if CUT == "full" else PHRASES + LAST       # the umbrellas opening (0142) out: owner, 1 Dec
HOOK = ("A MORNING IN MADINAH + THE ARABIC YOU'LL {\\c&H0000D4FF&}NEED" if CUT == "full" else
        "5 ARABIC PHRASES YOU'LL {\\c&H0000D4FF&}NEED{\\c&H00FFFFFF&} IN MADINAH")
HOOK2 = "THE LAST ONE WILL HELP YOU AVOID GETTING SCAMMED"     # owner, 1 Dec   # TypeSafe, tools/typesafe-exp/madinah_vlog_hook.py
REMOVE = [("0141", 5.84, 6.08)]     # the "al" of "aqrab al-ḥammām": the course teaches أَقْرَبُ حَمّامٍ (owner asked for it out)
# the Arabic captions in Noto Naskh Arabic (fonts/): the web subsets of Plex and Amiri lack the joined لا, so صَلاةُ showed a box
# B-roll over his voice: (clip he's talking in, from, to, b-roll clip, its start)
OVER = [
    ("0139", 2.0, 6.4, "0134", 2.0),    # "you'll see loads of people wearing coats and jumpers": the courtyard at first light
    ("0139", 16.0, 21.6, "0133", 1.0),  # "if you just have a look around… so busy, but there's a sense of peace": dawn, a man praying
    ("0145", 55.0, 58.4, "0143", 10.0), # "when you're going to the shop and you want to know how much is a thobe": the umbrellas open
]
# What he says in Arabic, written properly (the transcriber can't), over the time he says it in that clip; English words there are dropped.
ARABIC = [
    ("0139", 43.35, 44.0, "بِكَمْ", "bikam"),
    ("0139", 52.6, 54.6, "بِكَمْ إِلى الْفُنْدُقِ؟", "How much to the hotel?"),
    ("0140", 3.0, 5.8, "لَوْ سَمَحْتَ، أَيْنَ …؟", "Excuse me, where is …?"),
    ("0140", 8.2, 9.9, "لَوْ سَمَحْتَ، أَيْنَ السُّوقُ؟", "Excuse me, where's the market?"),
    ("0141", 3.9, 6.8, "لَوْ سَمَحْتَ، أَيْنَ أَقْرَبُ حَمّامٍ؟", "Excuse me, where's the nearest toilet?"),
    ("0141", 9.2, 11.4, "أَيْنَ أَقْرَبُ مَطْعَمٍ؟", "Where's the nearest restaurant?"),
    ("0145", 12.85, 14.66, "مَتى صَلاةُ الْمَغْرِبِ؟", "What time is Maghrib?"),
    ("0145", 58.6, 60.2, "لَوْ سَمَحْتَ، بِكَمِ الثَّوْبُ؟", "Excuse me, how much is the thobe?"),
    ("0145", 66.3, 68.9, "بِكَمْ إِلى فُنْدُقِ هِيلْتون؟", "How much to the Hilton hotel?"),
]
FIX = {"Medina": "Madinah", "Mecca": "Makkah", "al": "", "-Nabawi.": "an-Nabawi.", "Saleh": "salah", "Salah": "salah", "Fajr,": "Fajr", "foam": "thobe",
       "umbrella's": "umbrellas", "become": "bikam", "Bikam": "bikam", "overthrow": "overcoat"}

energy_cache = {}
def energy(clip):
    if clip not in energy_cache:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SRC}/c{clip}.mp4", "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
        energy_cache[clip] = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))[::160] + 1e-9)
    return energy_cache[clip]

segs = []
for clip, a, b, kind in SPANS:
    if kind != "keep": segs.append((clip, a, b, kind)); continue
    ws = json.load(open(f"{SRC}/c{clip}.words.json")); e = energy(clip)
    inn = [k for k, w in enumerate(ws) if a - 0.05 <= w["s"] <= b]; k0, k1 = inn[0], inn[-1]
    lo = max(ws[k0 - 1]["e"] if k0 else 0.0, ws[k0]["s"] - 0.12)
    hi = min(ws[k1 + 1]["s"] - 0.03 if k1 + 1 < len(ws) else len(e) / 100, ws[k1]["e"] + 0.30)
    segs.append((clip, round(max(0, lo), 3), round(hi, 3), kind))
for clip, x0, x1 in REMOVE:
    out = []
    for c, a, b, k in segs:
        out += [(c, a, x0, k), (c, x1, b, k)] if c == clip and a < x0 and x1 < b else [(c, a, b, k)]
    segs = out

# captions (owner, 1 Dec: "a popping colour like yellow… make the font more interesting"): a heavy font, capitals, three or four words
# at a time, the word being said turns yellow; the Arabic in yellow with its English under it
groups, arabic, T = [], [], 0.0
for c, a, b, k in segs:
    ws = json.load(open(f"{SRC}/c{c}.words.json")); ar = [x for x in ARABIC if x[0] == c]
    for x in ar:
        s0, s1 = max(a, x[1]), min(b, x[2])
        if s1 - s0 > 0.3: arabic.append([T + s0 - a, T + s1 - a + 0.25, x[3], x[4]])
    cur = []
    def flush():
        global cur
        if cur: groups.append(cur); cur = []
    for w in ws:
        if not (a <= (w["s"] + w["e"]) / 2 <= b) or any(x[1] - 0.1 <= w["s"] <= x[2] for x in ar): flush(); continue
        t = FIX.get(w["w"], w["w"])
        if not t: continue
        cur.append([T + w["s"] - a, T + w["e"] - a, t])
        if len(cur) >= 3 or t[-1] in ".,?!": flush()
    flush(); T += b - a
d = T
ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
YEL, WHT = "&H0000D4FF&", "&H00FFFFFF&"
word = lambda t: t.strip().rstrip(",").upper().replace("{", "(").replace("}", ")")
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
       "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,Inter Display Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,6,3,2,80,80,560,1",
       "Style: Ar,Noto Naskh Arabic,104,&H0000D4FF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,2,60,60,640,1",
       "Style: ArEn,Inter Display Black,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,5,3,2,80,80,550,1",
       "Style: Hook,Inter Display Black,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,20,0,8,80,80,220,1",
       "Style: Hook2,Inter Display Black,56,&H0000D4FF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,16,0,8,90,90,420,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ass.append(f"Dialogue: 2,{ts(0)},{ts(4.2)},Hook,,0,0,0,,{{\\fad(0,300)}}{HOOK}")
ass.append(f"Dialogue: 2,{ts(0)},{ts(4.2)},Hook2,,0,0,0,,{{\\fad(0,300)}}{HOOK2}")   # on the first frame too
inar = lambda t: any(x[0] - 0.05 <= t < x[1] for x in arabic)
for g, nxt in zip(groups, groups[1:] + [None]):
    end = min(g[-1][1] + 0.35, nxt[0][0]) if nxt else g[-1][1] + 0.5
    for k, (s0, s1, _) in enumerate(g):
        e0 = g[k + 1][0] if k + 1 < len(g) else end
        if e0 - s0 < 0.02 or inar(s0): continue
        txt = " ".join((f"{{\\c{YEL}}}{word(t)}{{\\c{WHT}}}" if j == k else word(t)) for j, (_, _, t) in enumerate(g))
        ass.append(f"Dialogue: 0,{ts(s0)},{ts(e0)},Cap,,0,0,0,,{txt}")
for s0, s1, ar, en in arabic:
    ass += [f"Dialogue: 1,{ts(s0)},{ts(s1)},Ar,,0,0,0,,{ar}", f"Dialogue: 1,{ts(s0)},{ts(s1)},ArEn,,0,0,0,,{en.upper()}"]
caps = groups + arabic
os.makedirs(W, exist_ok=True); open(f"{W}/caps.ass", "w", encoding="utf8").write("\n".join(ass) + "\n")

parts = []
for i, (c, a, b, k) in enumerate(segs):            # the watermark out (DJI's, top left), 1080×1920, b-roll sound at 40%
    out = os.path.abspath(f"{W}/p{i:02d}.mov"); parts.append(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", f"{SRC}/c{c}.mp4", "-t", f"{b - a:.3f}", "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", "delogo=x=72:y=480:w=624:h=88,scale=1080:1920:flags=lanczos,fps=30,setsar=1", "-af", "aresample=48000",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ac", "2", out], check=True)
open(f"{W}/parts.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/parts.txt", "-c", "copy", f"{W}/joined.mov"], check=True)
d = T
ins, fc, last, T0 = [], [], "0:v", 0.0                  # B-roll laid over his voice, a short dissolve in and out
pos = []
for c, a, b, k in segs: pos.append((c, a, b, T0)); T0 += b - a
for n, (c, s0, s1, bc, bs) in enumerate(OVER):
    hit = [(a, b, t0) for cc, a, b, t0 in pos if cc == c and a <= s0 < b]
    if not hit: continue
    a, b, t0 = hit[0]; at = t0 + s0 - a; dur = min(s1, b) - s0
    ins += ["-ss", str(bs), "-t", f"{dur:.2f}", "-i", f"{SRC}/c{bc}.mp4"]; k_in = len(ins) // 6      # inputs actually added
    fc.append(f"[{k_in}:v]delogo=x=72:y=480:w=624:h=88,scale=1080:1920,fps=30,format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st={dur - 0.3:.2f}:d=0.3:alpha=1,setpts=PTS-STARTPTS+{at:.3f}/TB[b{n}]")
    fc.append(f"[{last}][b{n}]overlay=eof_action=pass:enable='between(t,{at:.3f},{at + dur:.3f})'[o{n}]"); last = f"o{n}"
fc.append(f"[{last}]subtitles={W}/caps.ass:fontsdir={FONTS},fade=t=out:st={d - 0.5:.2f}:d=0.5[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/joined.mov"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "0:a",
                "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={d - 0.5:.2f}:d=0.5",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{W}/vlog.mp4"], check=True)
json.dump(segs, open(f"{W}/segs.json", "w"))
print(CUT, len(segs), "pieces,", round(d, 1), "s,", len(caps), "captions")
