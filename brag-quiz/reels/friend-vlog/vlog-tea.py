#!/usr/bin/env python3
"""The tea clip (owner's upload, DJI_20261220185415_0163_D.MP4), and "edit 2" of the evening vlog with it dropped in after
"شربنا الشاي وصلّينا المغرب" (owner, 20 Dec 2026). Same look as vlog.py: house grade, the crop, English big with the Arabic under it,
the same hook and end question.
Tea clip: one stretch, 7.0–15.8 s (cup down → "أشرب الشاي", "هذا كوب" → a sip → "آه"); his two sips before he speaks are out.
The tea clip is quieter than the evening one, so each part is levelled to the same speech loudness before they're joined.

  python3 vlog-tea.py tea  TEA.mp4             WORK   → WORK/tea.mp4
  python3 vlog-tea.py edit2 TEA.mp4 FIXED.mov  WORK   → WORK/edit2.mp4   (FIXED.mov = fix-sadiq-1220.py output of RAW/vlog/1220.mp4)
"""
import os, subprocess, sys
import numpy as np
MODE = sys.argv[1]
W = sys.argv[-1]
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "umrah-vlog", "fonts")
CROP = "crop=iw*0.8:ih*0.8:iw*0.04:0"
# night footage: grain cleaned first (hqdn3d), the shadows lifted less, only a touch of sharpening on the light (none on colour):
# the first grade lifted and sharpened the dusk grain into blotches on his face (owner, 20 Dec)
GRADE = ("hqdn3d=5:4:8:6,eq=brightness=0.02:gamma=1.07:contrast=1.05:saturation=1.10,"
         "curves=r='0/0 0.3/0.31 0.7/0.73 1/0.98':g='0/0.01 0.3/0.3 0.7/0.7 1/0.97':b='0/0.04 0.3/0.31 0.7/0.68 1/0.94',"
         "vibrance=intensity=0.12,unsharp=5:5:0.15:5:5:0,vignette=PI/6")
TEA_PRE = "eq=brightness=-0.02:gamma=0.935"   # the café is already bright: undo the dusk lift so his face isn't washed out

TEA = (7.0, 15.8, [(0.4, "أَشْرَبُ الشّايَ", "I'm drinking tea."), (3.4, "هٰذا كُوبٌ", "This is a cup."), (4.6, None, None)])
EVE = [(0, "اليَوْمَ ذَهَبْتُ", "Today I went"), (2.5, "لِزِيارَةِ صَدِيقِي", "to visit my friend."),
       (4.5, "هُوَ يَسْكُنُ فِي شَقَّةٍ", "He lives in a flat"), (6.6, "فِي الطّابِقِ الثّانِي", "on the second floor."),
       (9.12, "شَرِبْنا الشّايَ وَصَلَّيْنا المَغْرِبَ", "We drank tea and prayed Maghrib."),
       (11.9, "الحَمْدُ لِلّهِ عَلى نِعْمَةِ", "Alhamdulillah for the blessing"), (14.32, "الصَّدِيقِ الطَّيِّبِ", "of a good friend.")]
JOIN = 11.86          # in the evening clip: the dip between "المغرب" and "الحمد"

def caps_in(caps, a, b):
    """caps (time in clip) that fall in a..b, re-timed from a"""
    out = []
    for j, (t, ar, en) in enumerate(caps):
        e = caps[j + 1][0] if j + 1 < len(caps) else b
        if e > a and t < b:
            out.append((max(t, a) - a, ar, en))
    return out

if MODE == "tea":
    PARTS = [(sys.argv[2], TEA[0], TEA[1], TEA[2], TEA_PRE)]
    HOOK2, OUT = "TEA TIME, IN UNDER 10 SECONDS", "tea.mp4"
else:
    tea, eve = sys.argv[2], sys.argv[3]
    PARTS = [(eve, 0.0, JOIN, caps_in(EVE, 0.0, JOIN), ""),
             (tea, TEA[0], TEA[1], TEA[2], TEA_PRE),
             (eve, JOIN, 15.93, caps_in(EVE, JOIN, 15.93), "")]
    HOOK2, OUT = "MY EVENING, IN UNDER 30 SECONDS", "edit2.mp4"
HOOK = "SIMPLE ARABIC YOU CAN USE {\\c&H0000D4FF&}TONIGHT"
END = "HOW MUCH DID YOU UNDERSTAND? COMMENT BELOW"

ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
       "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: En,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,6,3,2,70,70,600,1",
       "Style: Ar,Noto Naskh Arabic,96,&H0000D4FF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,70,70,450,1",
       "Style: Hook,Inter Display Black,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,20,0,8,80,80,220,1",
       "Style: Hook2,Inter Display Black,56,&H0000D4FF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,16,0,8,90,90,420,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
T = 0.0
for src, a, b, caps, pre in PARTS:
    d = b - a
    for j, (o, ar, en) in enumerate(caps):
        e = caps[j + 1][0] if j + 1 < len(caps) else d
        if ar:
            ass += [f"Dialogue: 1,{ts(T + o + 0.05)},{ts(T + e)},Ar,,0,0,0,,{{\\fad(120,80)}}{ar}",
                    f"Dialogue: 1,{ts(T + o + 0.05)},{ts(T + e)},En,,0,0,0,,{{\\fad(120,80)}}{en.upper()}"]
    T += d
ass += [f"Dialogue: 2,{ts(0)},{ts(4.2)},Hook,,0,0,0,,{{\\fad(0,300)}}{HOOK}",
        f"Dialogue: 2,{ts(0)},{ts(4.2)},Hook2,,0,0,0,,{{\\fad(0,300)}}{HOOK2}",
        f"Dialogue: 2,{ts(T - 3.0)},{ts(T)},Hook2,,0,0,0,,{{\\fad(250,0)}}{END}"]
os.makedirs(W, exist_ok=True)
open(f"{W}/caps.ass", "w", encoding="utf8").write("\n".join(ass) + "\n")

def speech_db(src, a, b):
    """loudness of his speech in a..b: the 90th percentile of 50 ms levels"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32); n = 800
    lv = [20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1e-9) for i in range(0, len(x) - n, n)]
    return float(np.percentile(lv, 90))

ref = speech_db(PARTS[0][0], PARTS[0][1], PARTS[0][2]) if MODE == "tea" else speech_db(PARTS[0][0], 0.0, 15.93)
parts = []
for i, (src, a, b, _, pre) in enumerate(PARTS):
    gain = ref - speech_db(src, a, b)
    out = f"{W}/q{i:02d}.mov"; parts.append(out)
    vf = ",".join(f for f in (CROP, "scale=1080:1920:flags=lanczos", pre, "fps=30", "setsar=1") if f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", src, "-t", f"{b - a:.3f}", "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", vf, "-af", f"aresample=48000,volume={gain:.2f}dB,afade=t=in:d=0.01,afade=t=out:st={b - a - 0.01:.3f}:d=0.01",
                    "-ac", "2", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-threads", "2", "-c:a", "pcm_s16le", out], check=True)
    print(f"part {i}: {a}-{b} s, {gain:+.1f} dB")
open(f"{W}/parts.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/parts.txt",
                "-vf", f"{GRADE},subtitles={W}/caps.ass:fontsdir={FONTS}",
                "-af", "highpass=f=80,afftdn=nf=-25,loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                "-movflags", "+faststart", f"{W}/{OUT}"], check=True)
print("built", f"{W}/{OUT}", f"{T:.1f} s")
