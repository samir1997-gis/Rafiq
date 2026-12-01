#!/usr/bin/env python3
"""The Madinah vlog, as a vlog (owner, 30 Nov 2026: "this is just a vlog… no hardcore editing with sfx… simple captions just strung
together… go in order they were filmed in"). The clips in filming order (DJI times, 28 Nov 06:12–06:38 Madinah time), the clean take of
each line, retakes and long pauses out, his own sound, the DJI watermark out, short captions at the bottom, the Arabic written properly.
No grade, no zooms, no titles, no sound effects, no music.

  python3 vlog.py SRC WORK full|benefits      → WORK/vlog.mp4 (1080×1920, -14 LUFS)
"""
import json, os, subprocess, sys
import numpy as np
SRC, W, CUT = sys.argv[1], sys.argv[2], sys.argv[3]
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
# Left out to keep it short: 0133, 0135 (more dawn b-roll), the thobe example and "believe me…" (0145).
# (clip, start, end, kind): talk = edges from the words (0.12 s before, up to 0.30 s after, never into a neighbour), pauses over 0.8 s
# shortened; raw = edges set by ear; broll = the shot as it is, its sound quieter.
VLOG = [
    ("0132", 2.5, 5.0, "broll"),    # 06:12 the masjid at night, minarets lit
    ("0134", 3.0, 5.2, "broll"),    # 06:23 first light over the courtyard
    ("0136", 0.0, 5.5, "talk"),     # 06:26 SubhanAllah, I'm just sat here after Fajr salah in Masjid an-Nabawi.
    ("0136", 11.2, 15.5, "talk"),   #       It's absolutely gorgeous, really peaceful. (0137, 0138: retakes of this, dropped)
    ("0136", 16.3, 23.2, "talk"),   #       And have a look at the sunrise behind me. Honestly, the sun rises in Medina like no other place.
    ("0139", 0.0, 6.5, "talk"),     # 06:30 It's really chilly out here, you'll see loads of people wearing coats and jumpers
    ("0139", 12.6, 15.35, "talk"),  #       and you can really feel the peace over here, it's not like in Mecca.
]
PHRASES = [
    ("0139", 27.5, 31.25, "talk"),  #       I want to give you some key phrases that you will need if you're coming to Medina,
    ("0139", 33.3, 35.56, "raw"),    #       a lot of people here don't actually speak English.
    ("0139", 42.3, 45.7, "talk"),   #       The first one is bikam, which is asking how much.
    ("0139", 47.0, 54.6, "talk"),   #       So for example, if you want to ask how much is it to the hotel, to your taxi: bikam ila l-funduq.
    ("0140", 0.0, 12.0, "talk"),    # 06:32 where something is: law samaḥt, ayna … / the market: law samaḥt, ayna s-sūq.
    ("0141", 0.0, 14.6, "talk"),    # 06:33 the nearest: ayna aqrab ḥammām? (his "al" taken out) … ayna aqrab maṭʿam?
]
UMBRELLAS = [
    ("0142", 1.0, 5.2, "talk"),     # 06:34 As you can see, we've just caught the umbrellas opening
    ("0143", 20.0, 23.0, "broll"),  # 06:35 the umbrellas open
]
LAST = [
    ("0145", 0.0, 4.85, "talk"),    # 06:38 And the last sentence that will really help you is asking someone what time is something,
    ("0145", 12.1, 14.66, "raw"),   #       you can say: matā ṣalāt al-maghrib? (his third go)
    ("0145", 20.17, 21.48, "raw"),  #       And the last one will really help you
    ("0145", 35.8, 46.85, "raw"),   #       prevent getting, you know, the tourist prices. If you're able to say this to the shopkeepers or the taxi drivers,
                                    #       you won't get the tourist prices, you'll get the local prices.
    ("0145", 85.05, 86.05, "raw"),  #       So remember that.
]
SPANS = VLOG + PHRASES + UMBRELLAS + LAST if CUT == "full" else PHRASES + LAST + [("0143", 20.0, 22.5, "broll")]
REMOVE = [("0141", 5.84, 6.08)]     # the "al" of "aqrab al-ḥammām": the course teaches أَقْرَبُ حَمّامٍ (owner asked for it out)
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
]
FIX = {"Medina": "Madinah", "Mecca": "Makkah", "al": "", "-Nabawi.": "an-Nabawi.", "Saleh": "salah", "Salah": "salah", "Fajr,": "Fajr", "foam": "thobe",
       "umbrella's": "umbrellas", "become": "bikam", "Bikam": "bikam"}

energy_cache = {}
def energy(clip):
    if clip not in energy_cache:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SRC}/c{clip}.mp4", "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
        energy_cache[clip] = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))[::160] + 1e-9)
    return energy_cache[clip]

segs = []
for clip, a, b, kind in SPANS:
    if kind != "talk": segs.append((clip, a, b, kind)); continue
    ws = json.load(open(f"{SRC}/c{clip}.words.json")); e = energy(clip)
    inn = [k for k, w in enumerate(ws) if a - 0.05 <= w["s"] <= b]; k0, k1 = inn[0], inn[-1]
    lo = max(ws[k0 - 1]["e"] if k0 else 0.0, ws[k0]["s"] - 0.12)
    hi = min(ws[k1 + 1]["s"] - 0.03 if k1 + 1 < len(ws) else len(e) / 100, ws[k1]["e"] + 0.30)
    t = max(0, lo)
    for k in range(k0, k1):
        if ws[k + 1]["s"] - ws[k]["e"] > 0.8: segs.append((clip, round(t, 3), round(ws[k]["e"] + 0.3, 3), kind)); t = ws[k + 1]["s"] - 0.12
    segs.append((clip, round(t, 3), round(max(hi, ws[k1]["e"] + 0.15) if hi > ws[k1]["e"] else hi, 3), kind))
for clip, x0, x1 in REMOVE:
    out = []
    for c, a, b, k in segs:
        out += [(c, a, x0, k), (c, x1, b, k)] if c == clip and a < x0 and x1 < b else [(c, a, b, k)]
    segs = out

# captions: his words, a few at a time, mapped onto the cut; the Arabic lines in their place
caps, T = [], 0.0
for c, a, b, k in segs:
    if k != "broll":
        ws = json.load(open(f"{SRC}/c{c}.words.json"))
        ar = [x for x in ARABIC if x[0] == c]
        for x in ar:
            s0, s1 = max(a, x[1]), min(b, x[2])
            if s1 - s0 > 0.3: caps.append([T + s0 - a, T + s1 - a + 0.25, x[3], x[4]])
        cur = []
        for w in ws:
            if not (a <= (w["s"] + w["e"]) / 2 <= b) or any(x[1] - 0.1 <= w["s"] <= x[2] for x in ar): 
                if cur: caps.append([T + cur[0]["s"] - a, T + cur[-1]["e"] - a + 0.15, " ".join(v["w"] for v in cur), None]); cur = []
                continue
            v = dict(w); v["w"] = FIX.get(w["w"], w["w"])
            if not v["w"]: continue
            cur.append(v)
            if len(cur) >= 4 or v["w"][-1] in ".,?!":
                caps.append([T + cur[0]["s"] - a, T + cur[-1]["e"] - a + 0.15, " ".join(x["w"] for x in cur), None]); cur = []
        if cur: caps.append([T + cur[0]["s"] - a, T + cur[-1]["e"] - a + 0.15, " ".join(v["w"] for v in cur), None])
    T += b - a
caps.sort(key=lambda x: x[0])
for i in range(len(caps) - 1):                        # one caption at a time, each held until the next
    caps[i][1] = min(max(caps[i][1], caps[i][0] + 0.6), caps[i + 1][0])
ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
clean = lambda s: s.strip().rstrip(",") if s else s
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
       "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Cap,Inter SemiBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3,2,2,90,90,560,1",
       "Style: Ar,IBM Plex Sans Arabic,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3,2,2,60,60,620,1",
       "Style: ArEn,Inter SemiBold,50,&H00E6F0F0,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,3,2,2,90,90,540,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for s, e, txt, en in caps:
    if en is None: ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{clean(txt)}")
    else: ass += [f"Dialogue: 0,{ts(s)},{ts(e)},Ar,,0,0,0,,{txt}", f"Dialogue: 0,{ts(s)},{ts(e)},ArEn,,0,0,0,,{en}"]
os.makedirs(W, exist_ok=True); open(f"{W}/caps.ass", "w", encoding="utf8").write("\n".join(ass) + "\n")

parts = []
for i, (c, a, b, k) in enumerate(segs):            # the watermark out (DJI's, top left), 1080×1920, b-roll sound at 40%
    out = os.path.abspath(f"{W}/p{i:02d}.mov"); parts.append(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", f"{SRC}/c{c}.mp4", "-t", f"{b - a:.3f}", "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", "delogo=x=72:y=480:w=624:h=88,scale=1080:1920:flags=lanczos,fps=30,setsar=1", "-af", f"volume={0.4 if k == 'broll' else 1.0},aresample=48000",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ac", "2", out], check=True)
open(f"{W}/parts.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/parts.txt", "-c", "copy", f"{W}/joined.mov"], check=True)
d = T
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/joined.mov",
                "-vf", f"subtitles={W}/caps.ass:fontsdir={FONTS},fade=t=in:st=0:d=0.4,fade=t=out:st={d - 0.5:.2f}:d=0.5",
                "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={d - 0.5:.2f}:d=0.5",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{W}/vlog.mp4"], check=True)
json.dump(segs, open(f"{W}/segs.json", "w"))
print(CUT, len(segs), "pieces,", round(d, 1), "s,", len(caps), "captions")
