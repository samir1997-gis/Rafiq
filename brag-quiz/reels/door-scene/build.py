#!/usr/bin/env python3
"""The door scene (owner, 3 Dec 2026, #397): a ~28 s listening scene with three characters (father, son, visitor), each with their own
ElevenLabs voice, and flat faceless animation in our colours (cream / ink / teal / gold / rubric). A knock at the door, the father calls
from the sofa, the son opens, the visitor gives the salam, "man huwa?", "I'm your father's friend", come in, close the door, into the
living room. Each line is shown in Arabic (lit word by word as it is said), transliteration and English. Every word but one (أَغْلِقْ)
is already in the course.

Voices: brag-quiz/voice/door-scene-lines.json  (father George, visitor Daniel, son Rafiq's voice).
Word timing: the spoken span of each mp3 is found with ffmpeg's silencedetect, then split between the words by length (the voices are
Arabic, so no English aligner can be used).

  python3 brag-quiz/reels/door-scene/build.py
  cd brag-quiz/reels/door-scene/out/v && npx -y hyperframes@0.8.153 render --crf 10 -o ../door-scene.mp4
"""
import json, math, os, re, shutil, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
V6 = os.path.join(ROOT, "brag-output-v6/composition/assets"); VO = os.path.join(ROOT, "brag-quiz/voice/door-scene")
SFX = os.path.join(ROOT, "brag-quiz/sfx")
INK, CREAM, GOLD, GOLD2, RED, TEAL, DEEP = "#17262b", "#f1ece0", "#a8842c", "#E9B949", "#B4322A", "#2e7263", "#14232a"
SKIN = "#d9b183"
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
mp3 = lambda n: os.path.join(VO, n + ".mp3")

# ---- the script: (file, speaker, [arabic words], [transliteration words], english) -------------------------------------------------
LINES = [
 ("l2-father",  "father",  "يا وَلَدِي، افْتَحِ الْبابَ".split(),            ["yā", "waladī,", "iftaḥ", "al-bāb"],           "“My son, open the door.”"),
 ("l3-visitor", "visitor", "السَّلامُ عَلَيْكُمْ".split(),                    ["as-salāmu", "ʿalaykum"],                     "“Peace be upon you.”"),
 ("l4-son",     "son",     "وَعَلَيْكُمُ السَّلامُ. مَنْ أَنْتَ؟".split(),    ["wa ʿalaykumu", "s-salām.", "man", "anta?"],  "“And peace be upon you. Who are you?”"),
 ("l5-father",  "father",  "مَنْ هُوَ؟".split(),                             ["man", "huwa?"],                              "“Who is it?”"),
 ("l6-visitor", "visitor", "أَنا صَدِيقُ أَبِيكَ".split(),                    ["anā", "ṣadīqu", "abīk"],                     "“I’m your father’s friend.”"),
 ("l7-son",     "son",     "تَفَضَّلْ، ادْخُلْ".split(),                      ["tafaḍḍal,", "udkhul"],                       "“Please, come in.”"),
 ("l8-father",  "father",  "أَغْلِقِ الْبابَ".split(),                         ["aghliq", "al-bāb"],                          "“Close the door.”"),
 ("l9-son",     "son",     "تَفَضَّلْ إِلى غُرْفَةِ الْجُلُوسِ".split(),      ["tafaḍḍal", "ilā", "ghurfat", "al-julūs"],    "“Please, come into the living room.”"),
]
WHO = {"father": ("Father", TEAL), "son": ("Son", GOLD2), "visitor": ("Visitor", INK)}
N = [l[0][:2] for l in LINES]                                    # l2 .. l9


def span(n):
    """(speech start, speech end) inside the mp3, by silencedetect."""
    d = dur(mp3(n))
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", mp3(n), "-af", "silencedetect=n=-38dB:d=0.07", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    s0 = en[0] if st and st[0] < 0.05 and en else 0.0
    s1 = st[-1] if st and st[-1] > d - 0.5 and st[-1] > s0 + 0.3 else d
    return max(0.0, s0 - 0.03), min(d, s1 + 0.05)


HOOK = [("CAN", 0), ("YOU", 1), ("FOLLOW", 1), ("THIS", 1), ("ARABIC", 1), ("CONVERSATION", 1), ("AND", 1), ("UNDERSTAND", 1), ("IT?", 1)]   # Callum's hook (h1), word by word
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3("h1"), "-af", "atempo=1.18", "-c:a", "libmp3lame", "-q:a", "2", mp3("h1f")], check=True)   # the hook a touch faster
HK0, HK1 = span("h1f")
HKEND = HK1 - HK0                                                 # how long the hook is spoken
OFF = round(HKEND + .3, 2)                                       # the knock comes after the hook
SP = {l[0]: span(l[0]) for l in LINES}
D = {l[0]: SP[l[0]][1] - SP[l[0]][0] for l in LINES}              # how long each line is spoken
F = {l[0][:2]: l[0] for l in LINES}                              # "l2" -> "l2-father"
g = lambda k: D[F[k]]

# ---- the clock (when each line is SPOKEN) -------------------------------------------------------------------------------------------
K1, K2 = OFF + 0.55, OFF + 1.0                                               # the two knocks
L = {}
L["l2"] = OFF + 2.2
L["l3"] = L["l2"] + g("l2") + 2.9
L["l4"] = L["l3"] + g("l3") + 0.5
L["l5"] = L["l4"] + g("l4") + 1.0
L["l6"] = L["l5"] + g("l5") + 1.1
L["l7"] = L["l6"] + g("l6") + 0.5
L["l8"] = L["l7"] + g("l7") + 1.0
L["l9"] = L["l8"] + g("l8") + 1.3
SIT = L["l9"] + 2.7                                              # the guest sits down; the scene ends a moment later and the end card follows
END = round(max(L["l9"] + g("l9"), SIT + .9) + .9, 2)
END_OF = {k: L[k] + g(k) for k in L}

# ---- sounds made here ---------------------------------------------------------------------------------------------------------------
def wav(path, x, sr=44100):
    x = np.clip(x, -1, 1); w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()

def knock(path):
    sr = 44100; t = np.arange(int(sr * .5)) / sr; rng = np.random.default_rng(3)
    body = np.sin(2 * np.pi * (95 + 70 * np.exp(-t * 60)) * t) * np.exp(-t * 26)               # the low thud of a fist on wood
    wood = np.sin(2 * np.pi * 410 * t) * np.exp(-t * 55) * .45 + np.sin(2 * np.pi * 690 * t) * np.exp(-t * 80) * .2
    tick = rng.standard_normal(len(t)) * np.exp(-t * 600) * .35
    x = body * .9 + wood + tick; wav(path, x / np.max(np.abs(x)) * .9)

def thud(path):
    sr = 44100; t = np.arange(int(sr * .9)) / sr; rng = np.random.default_rng(5)
    body = np.sin(2 * np.pi * (60 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 11)
    air = np.convolve(rng.standard_normal(len(t)), np.ones(40) / 40, "same") * np.exp(-t * 28) * .6
    x = body + air; wav(path, x / np.max(np.abs(x)) * .9)


# ---- figures ------------------------------------------------------------------------------------------------------------------------
def figure(fid, k, torso, pants=None, robe=False, cap=None, hair=None, trim=None):
    """A faceless figure, feet at (0,0), facing us. Parts to animate: fid_b (bob), fid_aL/_aR (arms, pivot at the shoulder), fid_h
    (head, pivot at the neck), fid_lL/_lR (legs), fid_p (the ring that pulses when this person speaks)."""
    if robe:
        low = (f'<path d="M-58 -410 Q0 -438 58 -410 L76 -8 Q0 6 -76 -8 Z" fill="{torso}"/>'
               f'<ellipse cx="-28" cy="-6" rx="26" ry="12" fill="{INK}"/><ellipse cx="28" cy="-6" rx="26" ry="12" fill="{INK}"/>'
               + (f'<path d="M0 -424 V-60" stroke="{trim}" stroke-width="6"/>' if trim else ""))
    else:
        leg = lambda s: (f'<g transform="translate({s * 24},-250)"><g id="{fid}_l{"L" if s < 0 else "R"}"><rect x="-15" y="0" width="30" height="240" rx="14" fill="{pants}"/>'
                         f'<ellipse cx="0" cy="246" rx="24" ry="12" fill="{INK}"/></g></g>')
        low = leg(-1) + leg(1) + f'<path d="M-58 -410 Q0 -438 58 -410 L52 -236 H-52 Z" fill="{torso}"/>'
    arm = lambda s: (f'<g transform="translate({s * 62},-396)"><g id="{fid}_a{"L" if s < 0 else "R"}"><path d="M0 0 V166" stroke="{torso}" stroke-width="32" stroke-linecap="round"/>'
                     f'<circle cx="0" cy="178" r="15" fill="{SKIN}"/></g></g>')
    top = ""
    if cap: top = (f'<path d="M-41 -490 Q-40 -536 0 -538 Q40 -536 41 -490 Z" fill="{cap}"/><rect x="-41" y="-500" width="82" height="10" fill="{trim or GOLD2}"/>')
    if hair: top = f'<path d="M-43 -474 Q-48 -528 0 -530 Q48 -528 43 -474 Q30 -500 0 -502 Q-30 -500 -43 -474Z" fill="{hair}"/>'
    head = (f'<g id="{fid}_h"><rect x="-13" y="-444" width="26" height="36" fill="{SKIN}"/><circle cx="0" cy="-474" r="42" fill="{SKIN}"/>{top}</g>')
    ring = f'<circle id="{fid}_p" cx="0" cy="-474" r="46" fill="none" stroke="{GOLD2}" stroke-width="7" opacity="0"/>'
    return (f'<g id="{fid}"><ellipse cx="0" cy="2" rx="{84 * k:.0f}" ry="{13 * k:.0f}" fill="rgba(23,38,43,.2)"/><g id="{fid}_b"><g transform="scale({k})">'
            f'{low}{arm(-1)}{arm(1)}{ring}{head}</g></g></g>')


def build():
    out = os.path.join(HERE, "out", "v"); a = os.path.join(out, "assets")
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(a)
    shutil.copy(os.path.join(ROOT, "brag-quiz/fonts/anton-latin-400-normal.woff2"), a)
    for f in ("ibm-plex-sans-arabic-arabic-700-normal.woff2", "karla-latin-500-normal.woff2", "karla-latin-700-normal.woff2"): shutil.copy(os.path.join(V6, "fonts", f), a)
    shutil.copy(os.path.join(V6, "lib/gsap.min.js"), a)
    for f in ("creak.wav", "thump.wav", "whoosh.wav", "shimmer.wav", "tick.wav"): shutil.copy(os.path.join(SFX, "soft", f), a)
    for f in ("swoosh.wav", "swoosh-low.wav", "click.wav", "tap.wav"): shutil.copy(os.path.join(SFX, "ref", f), a)
    shutil.copy(os.path.join(SFX, "boom.wav"), a); shutil.copy(os.path.join(SFX, "crash.wav"), a)
    knock(os.path.join(a, "knock.wav")); thud(os.path.join(a, "thud.wav"))
    for l in LINES + [("h1f",)]:                                  # every line brought to the same loudness (the son's voice came out 6-13 dB quieter)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp3(l[0]), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3(l[0]), "-af", f"volume={-21 - lufs:.2f}dB,alimiter=limit=0.9", "-c:a", "libmp3lame", "-q:a", "2", os.path.join(a, l[0] + ".mp3")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", os.path.join(V6, "sfx-gen/fountain.mp3"), "-af",
                    f"atrim=0:{END},afade=t=in:d=1.0,afade=t=out:st={END - 1.8}:d=1.8", "-c:a", "libmp3lame", "-q:a", "3", os.path.join(a, "bed.mp3")], check=True)

    au = []
    def snd(name, t0, vol, d=None, track=None):
        d = d or dur(os.path.join(a, name))
        au.append(f'<audio id="s{len(au)}" src="assets/{name}" data-start="{max(0, t0):.3f}" data-duration="{min(d, END - max(0, t0)):.3f}" data-volume="{vol:.3f}" data-track-index="{track or 3 + len(au)}"></audio>')
    js = []; T = js.append
    J = lambda o: json.dumps(o, ensure_ascii=False)
    def to(sel, t, ease="power3.out", **p): T(f'tl.to({J(sel)}, {J({**p, "ease": ease})}, {t:.3f});')
    def fr(sel, t, frm, ease="power3.out", **p): T(f'tl.fromTo({J(sel)}, {J(frm)}, {J({**p, "ease": ease})}, {t:.3f});')
    def st(sel, t, **p): T(f'gsap.set({J(sel)}, {J(p)});' if t == 0 else f'tl.set({J(sel)}, {J(p)}, {t:.3f});')   # at 0: set now, so frame 0 is right
    def cam(c, t, d, ease="power2.inOut"): T(f'tl.to(CAM, {{cx:{c[0]}, cy:{c[1]}, s:{c[2]}, duration:{d}, ease:"{ease}", onUpdate:camSet}}, {t:.3f});')
    def shake(t, amp=9):
        T(f'tl.to(CAM, {{cy:"+={amp}", duration:.05, ease:"power2.out", onUpdate:camSet}}, {t:.3f}); tl.to(CAM, {{cy:"-={amp}", duration:.3, ease:"elastic.out(1,0.35)", onUpdate:camSet}}, {t + .05:.3f});')
    def whip(t, d=.5):                                           # the sound of a fast pan (a blur filter is too slow to render)
        snd("swoosh.wav", t - .05, .5)
    def pulse(fid, t0, n=2):
        for i in range(n):
            fr(f"#{fid}_p", t0 + i * .42, {"scale": .8, "opacity": .85}, "power2.out", scale=2.1, opacity=0, duration=.55)
    def lean(fid, t, deg, d=.4): to(f"#{fid}_h", t, "power2.out", rotation=deg, duration=d)
    def walk(fid, t, d, x1, robe=False, vol=.14):
        to(f"#{fid}", t, "power2.inOut", x=x1, duration=d)
        steps = max(2, int(d / .32)); sd = d / steps
        for i in range(steps):
            to(f"#{fid}_b", t + i * sd, "sine.inOut", y=-9, duration=sd / 2); to(f"#{fid}_b", t + i * sd + sd / 2, "sine.inOut", y=0, duration=sd / 2)
            if not robe:
                sgn = 1 if i % 2 == 0 else -1
                to(f"#{fid}_lL", t + i * sd, "sine.inOut", rotation=16 * sgn, duration=sd); to(f"#{fid}_lR", t + i * sd, "sine.inOut", rotation=-16 * sgn, duration=sd)
            snd("tap.wav", t + i * sd + sd * .5, vol)
        if not robe: to(f"#{fid}_lL", t + d, "power2.out", rotation=0, duration=.2); to(f"#{fid}_lR", t + d, "power2.out", rotation=0, duration=.2)

    # ---- the world --------------------------------------------------------------------------------------------------------------------
    FY = 1130                                                    # the floor
    FX0, FY0, FX1, FY1 = 345, 388, 735, 1130                     # the door opening
    planks = "".join(f'<line x1="-500" y1="{y}" x2="2700" y2="{y}" stroke="#bfb293" stroke-width="3"/>' for y in range(FY + 70, 1920, 78))
    world = f"""
<defs>
 <linearGradient id="outside" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d6"/><stop offset=".6" stop-color="#f6df9a"/><stop offset="1" stop-color="#e9c868"/></linearGradient>
 <linearGradient id="spill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6df9a" stop-opacity=".95"/><stop offset="1" stop-color="#f6df9a" stop-opacity=".05"/></linearGradient>
 <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c9"/><stop offset="1" stop-color="#f0cf78"/></linearGradient>
 <clipPath id="open"><rect x="{FX0}" y="{FY0}" width="{FX1 - FX0}" height="{FY1 - FY0}"/></clipPath>
 <clipPath id="sofaclip"><rect x="1200" y="0" width="1000" height="1140"/></clipPath>
</defs>
<rect x="-500" y="-400" width="1580" height="{FY + 400}" fill="#e9e0cc"/><rect x="1080" y="-400" width="1620" height="{FY + 400}" fill="#f0e3c3"/>
<rect x="-500" y="900" width="1580" height="{FY - 900}" fill="#ddd2b9"/><rect x="1080" y="900" width="1620" height="{FY - 900}" fill="#e6d6b0"/>
<rect x="-500" y="{FY - 22}" width="3200" height="22" fill="#cdbf9f"/><rect x="1068" y="-400" width="24" height="{FY + 400}" fill="#d8cdb2"/>
<rect x="-500" y="{FY}" width="3200" height="800" fill="#d6c9ab"/>{planks}
<!-- hall: a framed calligraphy, a plant, the doormat -->
<g><rect x="860" y="470" width="170" height="220" rx="8" fill="{DEEP}"/><rect x="876" y="486" width="138" height="188" rx="4" fill="{CREAM}"/>
 <circle cx="945" cy="580" r="46" fill="none" stroke="{GOLD}" stroke-width="5"/><path d="M915 590 Q930 540 950 575 Q962 600 975 560" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/></g>
<g><path d="M120 1130 L136 1030 H236 L252 1130 Z" fill="{RED}" opacity=".9"/><path d="M186 1030 C140 940 110 900 118 820 C170 870 190 940 186 1030Z M186 1030 C230 930 250 880 300 850 C290 920 240 970 186 1030Z M186 1030 C180 900 190 800 200 740 C226 800 214 920 186 1030Z" fill="{TEAL}"/></g>
<rect x="400" y="1136" width="280" height="34" rx="8" fill="{RED}"/><rect x="418" y="1144" width="244" height="18" rx="5" fill="none" stroke="{GOLD2}" stroke-width="3"/>
<!-- outside the door -->
<rect x="{FX0}" y="{FY0}" width="{FX1 - FX0}" height="{FY1 - FY0}" fill="url(#outside)"/>
<g clip-path="url(#open)"><circle cx="660" cy="520" r="54" fill="#fffdf0" opacity=".9"/><ellipse cx="400" cy="1110" rx="120" ry="110" fill="{TEAL}" opacity=".85"/><ellipse cx="700" cy="1120" rx="130" ry="90" fill="{TEAL}"/><rect x="{FX0}" y="1080" width="390" height="50" fill="#b9a77c"/>
 <g id="visOut_g">{figure("visOut", 1.25, INK, robe=True, cap=CREAM, trim=GOLD2)}</g></g>
<!-- the door: frame, light spilling in, the leaf -->
<path d="M318 360 H762 V{FY} H735 V388 H345 V{FY} H318 Z" fill="{DEEP}"/><rect x="306" y="{FY - 16}" width="468" height="16" fill="#b9a77c"/>
<polygon id="spill" points="{FX0},{FY} {FX1},{FY} 1010,1790 70,1790" fill="url(#spill)" opacity="0"/>
<g id="leaf"><rect x="{FX0}" y="{FY0}" width="{FX1 - FX0}" height="{FY1 - FY0}" fill="#1d3a40"/>
 {''.join(f'<rect x="{x}" y="{y}" width="150" height="{h}" rx="6" fill="#26474e" stroke="{DEEP}" stroke-width="5"/>' for x, y, h in ((375, 430, 250), (555, 430, 250), (375, 730, 330), (555, 730, 330)))}
 <circle cx="540" cy="700" r="30" fill="none" stroke="{GOLD2}" stroke-width="9"/><circle cx="540" cy="670" r="10" fill="{GOLD2}"/>
 <circle cx="700" cy="790" r="22" fill="{GOLD2}"/><rect x="662" y="783" width="48" height="14" rx="7" fill="{GOLD}"/></g>
<!-- living room: window, shelf, lamp, rug -->
<g><rect x="1330" y="350" width="330" height="440" rx="10" fill="{DEEP}"/><rect x="1346" y="366" width="298" height="408" fill="url(#glass)"/><line x1="1495" y1="366" x2="1495" y2="774" stroke="{DEEP}" stroke-width="8"/><line x1="1346" y1="570" x2="1644" y2="570" stroke="{DEEP}" stroke-width="8"/>
 <path d="M1290 330 H1346 V800 H1290 Z" fill="{TEAL}"/><path d="M1644 330 H1700 V800 H1644 Z" fill="{TEAL}"/></g>
<g><rect x="2150" y="450" width="260" height="680" rx="8" fill="#5a4630"/>{''.join(f'<rect x="2168" y="{y}" width="224" height="12" fill="#3f3120"/>' for y in (600, 760, 920))}
 {''.join(f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" rx="3" fill="{c}"/>' for x, y, w, h, c in ((2176, 600, 26, 120, RED), (2206, 600, 30, 100, GOLD2), (2240, 600, 24, 130, TEAL), (2270, 600, 34, 90, CREAM), (2180, 760, 40, 110, TEAL), (2226, 760, 28, 130, RED), (2260, 760, 36, 100, GOLD2), (2190, 920, 34, 120, GOLD2), (2232, 920, 38, 100, CREAM), (2278, 920, 30, 130, RED)))}</g>
<g><rect x="2030" y="1010" width="90" height="120" rx="6" fill="#5a4630"/><rect x="2070" y="880" width="10" height="140" fill="{DEEP}"/><path d="M2030 880 L2050 800 H2100 L2120 880 Z" fill="{GOLD2}"/></g>
<g><rect x="1280" y="1138" width="840" height="64" rx="14" fill="{RED}"/><rect x="1304" y="1150" width="792" height="40" rx="8" fill="none" stroke="{GOLD2}" stroke-width="4"/></g>
<!-- the sofa: back, then the two sitters (clipped at the seat), then its front -->
<rect x="1370" y="720" width="640" height="260" rx="40" fill="#8f342b"/><rect x="1400" y="750" width="110" height="110" rx="22" fill="{GOLD2}" transform="rotate(-6 1455 805)"/><rect x="1870" y="750" width="110" height="110" rx="22" fill="{TEAL}" transform="rotate(7 1925 805)"/>
<g clip-path="url(#sofaclip)"><g id="faG">{figure("fa", 1.2, TEAL, robe=True, cap=CREAM, trim=GOLD2)}</g><g id="vsG" opacity="0">{figure("vs", 1.25, INK, robe=True, cap=CREAM, trim=GOLD2)}</g></g>
<rect x="1340" y="948" width="680" height="192" rx="20" fill="#a8443a"/><rect x="1340" y="948" width="680" height="30" rx="14" fill="#b95448"/>
{''.join(f'<circle cx="{x}" cy="1050" r="7" fill="#8f342b"/>' for x in range(1420, 1960, 90))}
<rect x="1318" y="800" width="86" height="340" rx="34" fill="#9a3b32"/><rect x="1956" y="800" width="86" height="340" rx="34" fill="#9a3b32"/>
<!-- the people in the hall -->
{figure("son", 1.18, GOLD2, pants=DEEP, hair=INK)}
{figure("vis", 1.25, INK, robe=True, cap=CREAM, trim=GOLD2)}
"""

    # ---- captions ---------------------------------------------------------------------------------------------------------------------
    cards = []
    PUNC = re.compile(r"[ً-ْٰ،.؟?,!]")
    for i, (fname, who, ar, tr, en) in enumerate(LINES):
        n = fname[:2]; label, col = WHO[who]
        s0, s1 = SP[fname]; t0 = L[n]
        wts = [len(PUNC.sub("", w)) + 1.5 for w in ar]; tot = sum(wts); cum = 0; starts = []
        for w in wts: starts.append(t0 + (s1 - s0) * cum / tot); cum += w
        starts.append(t0 + (s1 - s0))
        arh = "".join(f'<span class="w" id="{n}a{j}">{w}</span> ' for j, w in enumerate(ar))
        trh = "".join(f'<span class="t" id="{n}t{j}">{w}</span> ' for j, w in enumerate(tr))
        where = " · from the sofa" if (who == "father" and n == "l8") else ""
        cards.append(f'<div class="card" id="c{n}"><div class="who"><i style="background:{col}"></i>{label}{where}</div><div class="ar">{arh}</div><div class="tr">{trh}</div><div class="en">{en}</div></div>')
        enter, leave = t0 - .15, t0 + (s1 - s0) + .5
        fr(f"#c{n}", enter, {"y": 90, "opacity": 0}, "power3.out", y=0, opacity=1, duration=.42)
        to(f"#c{n}", leave, "power2.in", y=50, opacity=0, duration=.28)
        for j in range(len(ar)):
            to(f"#{n}a{j}", starts[j], "back.out(1.4)", color=RED, scale=1.07, duration=.2)
            to(f"#{n}a{j}", starts[j + 1], "power2.out", color=INK, scale=1, duration=.3)
            if j < len(tr):
                to(f"#{n}t{j}", starts[j], "power2.out", color=RED, duration=.18); to(f"#{n}t{j}", starts[j + 1], "power2.out", color=INK, duration=.3)
        au_start = max(0.0, t0 - s0)
        snd(fname + ".mp3", t0 - s0, 1.0, track=1 + i)           # the voice, started so its speech lands on t0

    # ---- the story --------------------------------------------------------------------------------------------------------------------
    T('const CAM = {cx:540, cy:960, s:1}, camEl = document.getElementById("cam");')
    T('function camSet() { camEl.style.transform = `translate(${540 - CAM.cx * CAM.s}px, ${960 - CAM.cy * CAM.s}px) scale(${CAM.s})`; }')
    T('camSet(); const G = (id) => document.getElementById(id);')
    # starting poses
    st("#son", 0, x=250, y=FY); st("#vis", 0, x=540, y=FY, opacity=0); st("#visOut", 0, x=540, y=FY)
    st("#fa", 0, x=1590, y=1250); st("#vs", 0, x=1800, y=1250)
    for fid in ("son_aL", "son_aR", "vis_aL", "vis_aR", "visOut_aL", "visOut_aR", "fa_aL", "fa_aR", "vs_aL", "vs_aR"): st("#" + fid, 0, transformOrigin="50% 0%")
    for fid in ("son", "vis", "visOut", "fa", "vs"): st(f"#{fid}_h", 0, transformOrigin="50% 100%")
    for fid in ("son_lL", "son_lR"): st("#" + fid, 0, transformOrigin="50% 0%")
    st("#leaf", 0, transformOrigin="0% 50%")

    # frame 0: the hook is already on screen ("CAN" slams in on frame 0), its words land as Callum says them; then two knocks
    snd("h1f.mp3", -HK0 if False else 0, 1.0, track=30)
    wts = [len(w) + 1 for w, _ in HOOK[1:]]; tt = HK0 + .55; tot = sum(wts); acc = 0
    fr("#hw0", 0, {"scale": 1.7, "opacity": 1}, "expo.out", scale=1, duration=.22); snd("boom.wav", 0, .5); snd("crash.wav", 0, .35)
    for i, (w, _) in enumerate(HOOK[1:], 1):
        fr(f"#hw{i}", tt + (HK1 - HK0 - .55) * acc / tot, {"opacity": 0, "y": 30}, "power3.out", opacity=1, y=0, duration=.3); acc += wts[i - 1]
    to("#hook", OFF - .1, "power2.in", y=-90, opacity=0, duration=.35)
    for k, (t, cl, yy) in enumerate(((K1, CREAM, 560), (K2, GOLD2, 790))):
        snd("knock.wav", t, 1.0 if k else .9)
        fr(f"#kn{k}", t, {"scale": 1.8, "opacity": 0}, "expo.out", scale=1, opacity=1, duration=.2)
        to(f"#kn{k}", t + .62, "power2.in", opacity=0, y=-40, duration=.28)
        T(f'tl.to("#leaf", {{x:6, duration:.045, ease:"power2.out"}}, {t:.3f}); tl.to("#leaf", {{x:0, duration:.35, ease:"elastic.out(1,0.3)"}}, {t + .045:.3f});')
        T(f'tl.to("#knk", {{rotation:{14 if k == 0 else -12}, duration:.06, ease:"power2.out", svgOrigin:"540 670"}}, {t:.3f}); tl.to("#knk", {{rotation:0, duration:.5, ease:"elastic.out(1,0.3)"}}, {t + .06:.3f});')
        shake(t)
    snd("boom.wav", K1, .35)

    # the father calls from the sofa
    cam((1670, 960, 1.0), K2 + .5, .5, "power3.inOut"); whip(K2 + .5)
    pulse("fa", L["l2"] - .05)
    to("#fa_aL", L["l2"] + .05, "back.out(1.4)", rotation=62, duration=.35)         # his hand sweeps towards the door, on "iftah"
    to("#fa_aL", END_OF["l2"] + .2, "power2.inOut", rotation=4, duration=.5)
    lean("fa", L["l2"], 7); lean("fa", END_OF["l2"], 0)

    # the son goes to the door
    tw = END_OF["l2"] + .35
    cam((540, 900, 1.04), tw - .15, .55, "power3.inOut"); whip(tw - .15)
    walk("son", tw + .25, 1.25, 940)
    tr_ = tw + 1.55
    to("#son_aL", tr_, "power2.out", rotation=64, duration=.35)                                    # his hand goes to the handle
    snd("click.wav", tr_ + .35, .5)
    OPEN = tr_ + .5
    to("#leaf", OPEN, "power2.inOut", scaleX=.16, duration=1.0)                                   # the door swings in
    to("#son_aL", OPEN, "power2.inOut", rotation=22, duration=.9)
    to("#spill", OPEN, "power2.out", opacity=.7, duration=1.0)
    snd("creak.wav", OPEN - .05, .5)
    cam((560, 880, 1.1), OPEN - .1, 1.6, "power2.inOut")
    # visitor: hand on chest for the salam
    v = L["l3"]
    pulse("visOut", v - .05)
    to("#visOut_aR", v - .15, "back.out(1.4)", rotation=50, scaleY=.55, duration=.5)                # a hand to the heart
    lean("visOut", v, 5); to("#visOut_h", v + .55, "power2.inOut", rotation=-4, duration=.5)
    # son answers and asks who
    s = L["l4"]
    pulse("son", s - .05, 3)
    to("#son_aR", s, "back.out(1.4)", rotation=-16, duration=.4)                                   # open hand
    lean("son", s + .1, -6); to("#son_h", s + 1.35, "power2.inOut", rotation=7, duration=.5)       # "who are you?" a questioning tilt
    cam((640, 880, 1.06), s - .1, 1.2, "power2.inOut")
    to("#visOut_aR", s + .1, "power2.inOut", rotation=0, scaleY=1, duration=.6)
    # father calls again
    f2 = L["l5"]
    cam((1670, 960, 1.0), END_OF["l4"] + .3, .5, "power3.inOut"); whip(END_OF["l4"] + .3)
    pulse("fa", f2 - .05); lean("fa", f2, -8, .3)
    to("#fa_aR", f2, "back.out(1.4)", rotation=-48, duration=.35)                                  # a hand cupped to call
    to("#fa_aR", END_OF["l5"] + .2, "power2.inOut", rotation=-4, duration=.5); lean("fa", END_OF["l5"] + .2, 0, .5)
    cam((600, 900, 1.06), END_OF["l5"] + .35, .5, "power3.inOut"); whip(END_OF["l5"] + .35)
    # visitor: "I'm your father's friend"
    v2 = L["l6"]
    pulse("visOut", v2 - .05); lean("visOut", v2, 4)
    to("#visOut_aL", v2, "back.out(1.4)", rotation=-30, duration=.4); to("#visOut_aL", END_OF["l6"], "power2.inOut", rotation=0, duration=.5)
    # come in
    c = L["l7"]
    pulse("son", c - .05); to("#son_aL", c - .05, "back.out(1.4)", rotation=70, duration=.4)       # an open arm: after you
    st("#visOut", c + .3, opacity=0); st("#vis", c + .3, opacity=1)
    walk("vis", c + .35, 1.5, 700, robe=True)
    to("#vis", c + .35, "power2.inOut", scale=1.06, duration=1.5)
    to("#son_aL", c + 1.4, "power2.inOut", rotation=0, duration=.5)
    cam((640, 900, 1.0), c + .1, 1.0, "power2.inOut")
    # close the door
    cl = L["l8"]
    T(f'tl.to("#son_aL", {{rotation:62, duration:.35, ease:"power2.out"}}, {cl + .2:.3f});')
    shut = cl + g("l8") * .6
    to("#leaf", shut, "power2.in", scaleX=1, duration=.7)
    to("#spill", shut, "power2.in", opacity=0, duration=.7)
    to("#son_aL", shut, "power2.in", rotation=26, duration=.7)
    snd("thud.wav", shut + .62, .9); snd("click.wav", shut + .72, .45)
    T(f'tl.to("#leaf", {{x:-4, duration:.05, ease:"power2.out"}}, {shut + .7:.3f}); tl.to("#leaf", {{x:0, duration:.4, ease:"elastic.out(1,0.35)"}}, {shut + .75:.3f});')
    shake(shut + .7, 7)
    to("#son_aL", shut + .75, "power2.inOut", rotation=0, duration=.5)
    # into the living room
    z = L["l9"]
    pulse("son", z - .05, 3)
    to("#son_aR", z, "back.out(1.4)", rotation=-80, duration=.4)                                   # an arm sweeps towards the living room
    cam((1670, 960, 1.0), z + .35, 1.8, "power2.inOut")
    walk("son", z + .45, 1.9, 1240)
    walk("vis", z + .6, 2.1, 1790, robe=True)
    to("#son_aR", z + 1.6, "power2.inOut", rotation=0, duration=.6)
    sit = SIT
    to("#vis", sit, "power2.inOut", y=1250, duration=.45)                                           # sits down on the sofa
    st("#vis", sit + .3, opacity=0); st("#vsG", sit + .3, opacity=1)
    to("#vsG", sit + .3, "power2.out", opacity=1, duration=.01)
    snd("whoosh.wav", sit + .1, .18)
    to("#fa_aL", sit + .3, "back.out(1.4)", rotation=40, duration=.4); to("#fa_aL", sit + 1.1, "power2.inOut", rotation=4, duration=.5)

    cam((1700, 900, 1.1), SIT, END - SIT, "power2.inOut")
    T(f'tl.set({{}}, {{}}, {END});')

    snd("bed.mp3", 0, .07, END, track=20)

    css = f"""
@font-face {{ font-family:"AN"; src:url("assets/anton-latin-400-normal.woff2"); }}
@font-face {{ font-family:"KA"; src:url("assets/karla-latin-500-normal.woff2"); font-weight:500; }}
@font-face {{ font-family:"KA"; src:url("assets/karla-latin-700-normal.woff2"); font-weight:700; }}
@font-face {{ font-family:"AR"; src:url("assets/ibm-plex-sans-arabic-arabic-700-normal.woff2"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; background:{CREAM}; overflow:hidden; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:{CREAM}; }}
#camwrap {{ position:absolute; inset:0; overflow:hidden; }}
#cam {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:0 0; }}
#world {{ position:absolute; left:-500px; top:-400px; width:3200px; height:2320px; }}
#hook {{ position:absolute; left:0; right:0; top:62px; text-align:center; font-family:AN; font-size:88px; line-height:1.02; color:{INK}; letter-spacing:.01em; }}
.hw {{ display:inline-block; }} .hw:not(#hw0) {{ opacity:0; }} #hook b {{ font-weight:400; color:{RED}; }}
.kn {{ position:absolute; left:0; right:0; text-align:center; font-family:AN; font-size:210px; line-height:1; opacity:0; text-shadow:0 8px 0 rgba(0,0,0,.35); }}
.card {{ position:absolute; left:56px; width:968px; bottom:64px; padding:30px 36px 34px; border-radius:42px; background:{CREAM}; text-align:center; opacity:0;
  box-shadow:0 20px 56px rgba(0,0,0,.3), 0 0 0 3px {INK}; }}
.who {{ display:inline-flex; align-items:center; gap:12px; font:700 27px KA; letter-spacing:.16em; text-transform:uppercase; color:{INK}; margin-bottom:6px; }}
.who i {{ width:20px; height:20px; border-radius:50%; display:block; box-shadow:0 0 0 3px {INK}; }}
.ar {{ direction:rtl; font:700 88px/1.5 AR; color:{INK}; }}
.w {{ display:inline-block; color:rgba(23,38,43,.3); margin:0 .1em; }}
.tr {{ font:500 37px/1.4 KA; color:rgba(23,38,43,.34); margin-top:2px; }}
.t {{ display:inline-block; margin:0 .22em; }}
.en {{ font:700 45px/1.25 KA; color:{INK}; margin-top:10px; }}
#end {{ position:absolute; left:56px; width:968px; bottom:64px; padding:40px 40px 40px; border-radius:46px; background:{CREAM}; text-align:center; opacity:0; box-shadow:0 20px 56px rgba(0,0,0,.3), 0 0 0 3px {INK}; }}
#end .e1 {{ font-family:AN; font-size:84px; line-height:1.05; color:{INK}; }} #end .e1 b {{ font-weight:400; color:{RED}; }}
#end .e2 {{ font:700 40px/1.3 KA; color:{INK}; margin-top:16px; }}
#end .e3 {{ display:inline-flex; align-items:center; gap:18px; margin-top:20px; padding:12px 28px; border-radius:99px; background:{DEEP}; color:{CREAM}; font:700 34px KA; }}
#end .e3 span.a {{ font:700 54px/1.3 AR; color:{GOLD2}; direction:rtl; }}
#end .e4 {{ margin-top:22px; font:700 36px/1.35 KA; color:{INK}; }} #end .e4 u {{ text-decoration:none; color:{RED}; }}
"""
    hookhtml = "".join(("<br>" if w in ("ARABIC", "AND") else "") + f'<span class="hw" id="hw{i}">{("<b>" + w + "</b>") if w in ("ARABIC", "CONVERSATION") else w}</span> ' for i, (w, _) in enumerate(HOOK))
    body = f"""
<div id="camwrap"><div id="cam"><svg id="world" viewBox="-500 -400 3200 2320" xmlns="http://www.w3.org/2000/svg">{world}</svg></div></div>
<div id="hook">{hookhtml}</div>
<div class="kn" id="kn0" style="top:520px;color:{CREAM}">KNOCK</div><div class="kn" id="kn1" style="top:760px;color:{GOLD2}">KNOCK</div>
{chr(10).join(cards)}
"""
    # the knocker needs an id to swing
    body = body.replace('<circle cx="540" cy="700" r="30" fill="none"', '<circle id="knk" cx="540" cy="700" r="30" fill="none"')
    open(os.path.join(out, "index.html"), "w").write(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><title>door scene</title>
<script src="assets/gsap.min.js"></script><style>{css}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{END}">
{body}
{chr(10).join(au)}
</div><script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;</script></body></html>
""")
    print("built", END, "s,", len(au), "sounds;", {k: round(v, 2) for k, v in L.items()}, "offset", OFF)


if __name__ == "__main__":
    build()
