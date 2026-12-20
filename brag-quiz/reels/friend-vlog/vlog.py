#!/usr/bin/env python3
"""The evening vlog in Arabic (owner, 20 Dec 2026: "edit it similar to the Madinah vlog. colour grade, interesting hook on screen, captions
in both Arabic and English, English more prominent"). Drive: RAW/DJI_20261220195949_0168_D.MP4.
He tells his evening in simple Arabic, thinking between words. As in the Madinah vlog: his takes in order, his own sound, no sfx or zooms;
one clean take of each line, cut while he looks at the camera (his repeats, false starts and phone checks are out). Captions:
the English big (what he means), the Arabic as he says it, smaller, under it (a two-line English caption grows up, away from it). House grade (template/grade.txt), lifted for dusk.
Hook tested with TypeSafe (tools/typesafe-exp/friend_vlog_hook.py).

  python3 vlog.py clip.mp4 WORK      → WORK/friend-vlog.mp4 (1080×1920, -14 LUFS)
"""
import os, subprocess, sys
SRC, W = sys.argv[1], sys.argv[2]
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "umrah-vlog", "fonts")
# (start, end, captions): one clean take per line, picked by watching the clip (owner, 20 Dec: no glances at the phone, nothing said twice).
# He says each line two or three times, checking his phone between takes; only the last fluent take is kept, cut on its first and last word
# while his eyes are on the camera. Captions are (seconds into the span, Arabic as it should be said, English).
SPANS = [
    (25.70, 30.00, [(0, "اليَوْمَ ذَهَبْتُ", "Today I went"), (2.15, "لِزِيارَةِ صَدِيقِي", "to visit my friend.")]),   # 3rd take (out: 0.8 s, 10.8 s)
    (37.40, 39.75, [(0, "هُوَ يَسْكُنُ فِي شَقَّةٍ", "He lives in a flat")]),             # out: "on the second floor", "on the sixth"
    (52.15, 54.30, [(0, "فِي الطّابِقِ السّابِعِ", "on the seventh floor.")]),            # ends before he looks down at 54.4
    (70.95, 73.93, [(0, "شَرِبْنا الشّايَ وَصَلَّيْنا المَغْرِبَ", "We drank tea and prayed Maghrib.")]),   # 4th take (three broken ones out)
    (75.85, 78.45, [(0, "الحَمْدُ لِلّهِ عَلى نِعْمَةِ", "Alhamdulillah for the blessing")]),
    (82.35, 84.95, [(0, "الصَّدِيقِ الطَّيِّبِ", "of a good friend.")]),
]
HOOK = "SIMPLE ARABIC YOU CAN USE {\\c&H0000D4FF&}TONIGHT"
HOOK2 = "MY EVENING, IN UNDER 20 SECONDS"
END = "HOW MUCH DID YOU UNDERSTAND? COMMENT BELOW"
# framed 1.25× in from the top: the phone in his hand at the bottom of the shot is out
CROP = "crop=iw*0.8:ih*0.8:iw*0.04:0"
GRADE = ("eq=brightness=0.035:gamma=1.10:contrast=1.06:saturation=1.12,"
         "curves=r='0/0 0.3/0.31 0.7/0.73 1/0.98':g='0/0.01 0.3/0.3 0.7/0.7 1/0.97':b='0/0.04 0.3/0.31 0.7/0.68 1/0.94',"
         "vibrance=intensity=0.15,unsharp=5:5:0.35,vignette=PI/6")

ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
       "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: En,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,6,3,2,70,70,600,1",
       "Style: Ar,Noto Naskh Arabic,96,&H0000D4FF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,70,70,450,1",
       "Style: Hook,Inter Display Black,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,20,0,8,80,80,220,1",
       "Style: Hook2,Inter Display Black,56,&H0000D4FF,&H00FFFFFF,&H00000000,&HB4000000,0,0,0,0,100,100,1,0,3,16,0,8,90,90,420,1", "",
       "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
T = 0.0
for a, b, caps in SPANS:
    d = b - a
    for j, (o, ar, en) in enumerate(caps):
        e = caps[j + 1][0] if j + 1 < len(caps) else d
        ass += [f"Dialogue: 1,{ts(T + o + 0.05)},{ts(T + e)},Ar,,0,0,0,,{{\\fad(120,80)}}{ar}",
                f"Dialogue: 1,{ts(T + o + 0.05)},{ts(T + e)},En,,0,0,0,,{{\\fad(120,80)}}{en.upper()}"]
    T += d
ass += [f"Dialogue: 2,{ts(0)},{ts(4.2)},Hook,,0,0,0,,{{\\fad(0,300)}}{HOOK}",
        f"Dialogue: 2,{ts(0)},{ts(4.2)},Hook2,,0,0,0,,{{\\fad(0,300)}}{HOOK2}",
        f"Dialogue: 2,{ts(T - 3.0)},{ts(T)},Hook2,,0,0,0,,{{\\fad(250,0)}}{END}"]
os.makedirs(W, exist_ok=True)
open(f"{W}/caps.ass", "w", encoding="utf8").write("\n".join(ass) + "\n")

# each span cut on its own (trimming many spans from one stream holds too many frames in memory), joined, then graded and captioned
parts = []
for i, (a, b, _) in enumerate(SPANS):
    out = f"{W}/p{i:02d}.mov"; parts.append(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", SRC, "-t", f"{b - a:.3f}", "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", f"{CROP},scale=1080:1920:flags=lanczos,fps=30,setsar=1", "-af", f"aresample=48000,afade=t=in:d=0.04,afade=t=out:st={b - a - 0.05:.3f}:d=0.05",
                    "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-threads", "2", "-c:a", "pcm_s16le", out], check=True)
open(f"{W}/parts.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/parts.txt",
                "-vf", f"{GRADE},subtitles={W}/caps.ass:fontsdir={FONTS}",
                "-af", "highpass=f=80,afftdn=nf=-25,loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                "-movflags", "+faststart", f"{W}/friend-vlog.mp4"], check=True)
print("built", f"{W}/friend-vlog.mp4", f"{T:.1f} s")
