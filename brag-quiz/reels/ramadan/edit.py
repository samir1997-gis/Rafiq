#!/usr/bin/env python3
"""Two talking-head Ramadan reels (owner, 15 Dec 2026; Drive folders "Ramadan 1" and "Ramadan 2"). The owner's brief: colour grade; SOFT
edits ("no crazy animations or swooshes"): only relevant things on screen, quotes and references in a box with nice text like h3-lisan's
cards, a soft whoosh in and out; dynamic captions coming in and out; the white noise removed; silences cut; mistakes and retakes out
(always the last take). Ramadan 2 a little more: the three things as 1 2 3 bubbles, each ticking when he says it.

  python3 edit.py r1|r2 WORK cut       join his clips, pick the takes, cut by the audio, grade, denoise → WORK/cut.mp4 (+ cutwords.json)
  python3 edit.py r1|r2 WORK page      the overlay page over cut.mp4 → WORK/v/index.html
  cd WORK/v && npx -y hyperframes@0.8.153 render -o ../raw.mp4
  python3 edit.py r1|r2 WORK finish    level the sound (two-pass loudnorm, -14 LUFS) → WORK/<id>.mp4

Takes (SPANS: [clip, from, to] in that clip's own seconds, from its words): cut points are never the transcript's word times (they clip
the last word: the Dajjāl video, 2 Nov 2026); speech is measured against the room as reels/dajjal-video/edit.py does, a word kept whole if it
begins inside a span, cuts only in real gaps (0.08 s before a word, 0.20 s after it).
"""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
V6 = os.path.join(ROOT, "brag-output-v6/composition/assets")
INK, CREAM, GOLD, TEAL, RED = "#17262B", "#F6EBD3", "#F2C46B", "#2E7263", "#B4322A"

VIDEOS = {
 "r1": dict(id="ramadan-1", clips=["1e0mcIBnjsd4_sL7VxIHKYOl_MbQimG7B", "1ftd-rEy8pn_ZwzfT_0K-ru2WbAdq9JNW"],   # DJI 0147, 0148
   spans=[(0, 0.0, 12.65),      # (Ramadan is) less than 100 days away … making a difference in your life
          (0, 22.2, 33.0),      # but here's the thing, change doesn't happen overnight … six months in advance  (his 4th take; "now if you" trails off)
          (1, 0.9, 5.6),        # So if you want to have the best Ramadan … start preparing now.
          (1, 24.5, 27.17, "hard"),   # the best thing you can do that will have a significant impact  (4th take, from "the": his drawn-out "And…" made a 0.6 s pause; "not only on your—" runs on from "impact")
          (1, 28.5, 34.9),      # not only on your Ramadan but your entire life is learning the Arabic language. You only need to learn Arabic once.  (he restarts "not only on…" at 28.6)
          (1, 37.1, 39.2),      # And you carry it for the rest of your life.
          (1, 43.0, 76.0)],     # Now if learning the whole Arabic language is a big task … comment Ramadan down below and I will help you get started.  (2nd take)
   fix={"rafeegh": "Rafiq", "sahabah": "ṣaḥābah", "salah": "salah", "salah.": "salah.", "surahs.": "sūrahs."},
   snap=[(0, 0.0, 40.0), (1, 0.0, 28.55)]),     # the first 30 s of the cut made snappy (owner: "everything after 30 seconds is fine")
 "r2": dict(id="ramadan-2", clips=["1tCZDFZVE2nnApk88KnK0Gx8OF_4vTdY7", "18Zn5sgYFOhoUrLSW8ov4HO6U3p3T27Wb"],   # DJI 0149, 0150
   spans=[(0, 6.2, 8.8),        # Ramadan is around the corner  (his 3rd take)
          (1, 0.0, 15.2),       # You've got about two months … Ramadan's already over.
          (1, 19.2, 28.58, "hard"),   # Start reading the Quran and also the translation … You only have to learn Arabic once  (then "and it—" runs on: a slip)
          (1, 30.0, 49.2),      # and it's for life. And Arabic is the key … your relationship with your deen.
          (1, 60.5, 66.0)],     # So if you want to get started, click the link in my bio and download Rafiq, 7-day free trial.  (replaces "send me a DM…")
   fix={"rafeegh": "Rafiq", "nafal": "nafl", "qutba,": "khuṭbah,", "7": "7-day", "-day": ""}),
 "r3": dict(id="ramadan-3", clips=["1oLYKyJDyijlNvzngMqQrE3tTX3KCWscp"],                                       # DJI 0157, folder "Ramadan 3"
   spans=[(0, 4.2, 40.05),      # Here's the thing, Ramadan comes and goes (2nd take) … so now is the perfect time
          (0, 44.4, 58.6),      # Now is the time for you to start praying salah with khushūʿ … unlocks everything for you  (his aside "well it's not the perfect time…" out)
          (0, 61.1, 76.5),      # instead of just performing actions … a conversation with your Lord … So now is the time.  ("You'll be able to understand what, you know" out)
          (0, 87.6, 97.3),      # Listen guys, sign up to rafiq-arabic.com … start learning the words that you say in your salah.
          (0, 98.9, 104.1),     # you can track your progress, you get a salah map … that you've learned.  ("You can track it," out)
          (0, 109.2, 114.9)],   # Sign up to rafiq-arabic.com or click the link in my bio and download the app.  ("over 60%" sentence out: the app's count is 56%)
   fix={}, crop=(1557, 2768, 0, 109)),   # 90% of the 1728 x 3072 source from its left edge: his head (774 px in) in the middle
 "taunt": dict(id="taunt", clips=["151LMZmI4XllczBYDImm_W-8WbveilEvh"],                                        # DJI 0155, folder "Taunt"
   spans=[(0, 0.5, 34.0),       # How are you telling me that you are Muslim? … 7-day free trial.
          (0, 36.6, 39.6)],     # What are you waiting for?  ("We are now on the App Store" out until the app is live)
   fix={}),
 "life": dict(id="arabic-is-for-life", clips=["14h9KGsJpPlJBW15-XVK8rcHpLoPjJsMf"],                            # DJI 0156, folder "Aarbic is for life"
   spans=[(0, 1.0, 77.2),       # Islam is a lot harder … and you can connect with it
          (0, 80.2, 85.6),      # you can go away from the Friday prayer feeling closer and connected with your deen.  (his 2nd go)
          (0, 86.6, 93.9),      # Guys, if you want to learn the Arabic language … download Rafiq, you get a seven-day free trial
          (0, 107.2, 111.5),    # within those seven days you will start actually understanding the Arabic language.  (the tangled "guarantee" takes out)
          (0, 113.0, 118.5)],   # Guys, it's time for you to invest in yourself … in your religion.
   fix={}),
}
V = VIDEOS[sys.argv[1]]; W = sys.argv[2]; CMD = sys.argv[3]
os.makedirs(W, exist_ok=True); os.chdir(W)
sh = lambda *a: subprocess.run(list(a), check=True)
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

# The grade (VIDEO-STYLE.md: rich colour, warm skin, slightly cool shadows, gentle vignette, a little sharpening; never darken the face):
# his footage is flat and bright, so a little contrast and warmth, the highlights (the white ceiling and wall) brought down a touch.
GRADE = ("scale=1080:1920:flags=lanczos,eq=contrast=1.08:saturation=1.12:gamma=0.97,"
         "colorbalance=rs=-0.02:bs=0.03:rm=0.04:bm=-0.03:rh=0.02:bh=-0.02,"
         "curves=master='0/0 0.25/0.22 0.75/0.74 1/0.94',vignette=PI/5.5,unsharp=5:5:0.4")
# The white noise out (afftdn learns the room's hiss), a gentle high-pass for rumble, nothing else to his voice.
CLEAN = "highpass=f=70,afftdn=nr=14:nf=-60:tn=1,lowpass=f=15000"

if CMD == "cut":
    for i, c in enumerate(V["clips"]):
        if not os.path.exists(f"c{i}.mp4"):
            sh("curl", "-sSL", "-o", f"c{i}.mp4", f"https://drive.usercontent.google.com/download?id={c}&export=download&confirm=t")
        if not os.path.exists(f"c{i}.wav"): sh("ffmpeg", "-v", "error", "-y", "-i", f"c{i}.mp4", "-vn", "-ac", "1", "-ar", "16000", f"c{i}.wav")
    chunks = []
    for ci in range(len(V["clips"])):
        spans = [(sp[1], sp[2]) for sp in V["spans"] if sp[0] == ci]
        hard = [sp[2] for sp in V["spans"] if sp[0] == ci and len(sp) > 3]   # "hard": the take ends exactly here (a slip runs on from the
                                                                              # last good word with no silence, so the audio can't split them)
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"c{ci}.wav", "-f", "s16le", "-"], capture_output=True).stdout, np.int16) / 32768
        e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, "same"))[::160] + 1e-9)
        runs, cur = [], None
        for k, v in enumerate(np.append(e > -46, False)):
            if v and cur is None: cur = k
            if not v and cur is not None:
                if runs and cur / 100 - runs[-1][1] < 0.06: runs[-1] = (runs[-1][0], k / 100)
                else: runs.append((cur / 100, k / 100))
                cur = None
        runs = [r for r in runs if r[1] - r[0] >= 0.04]
        keep = [i for i, (s0, s1) in enumerate(runs) if any(a <= (s0 + s1) / 2 <= b or a <= s0 <= b for a, b in spans)]
        groups = []
        for i in keep:
            gap = (runs[i - 1][1], runs[i][0]) if i else (0, 0)
            soft = 0 < gap[1] - gap[0] < 1.2 and (e[int(gap[0] * 100):int(gap[1] * 100)] > -52).sum() >= 8
            same = any(a <= runs[i - 1][0] <= b and a <= runs[i][0] <= b for a, b in spans) if i else False   # never join across two spans
            if groups and groups[-1][-1] == i - 1 and same and (gap[1] - gap[0] < 0.30 or soft): groups[-1].append(i)
            else: groups.append([i])
        for g in groups:
            s0, s1 = runs[g[0]][0], runs[g[-1]][1]
            pre = runs[g[0] - 1][1] if g[0] else 0.0; nxt = runs[g[-1] + 1][0] if g[-1] + 1 < len(runs) else s1 + 1
            c0, c1 = round(max(0, s0 - min(0.08, (s0 - pre) / 2)), 3), round(s1 + min(0.20, (nxt - s1) / 2), 3)
            for h in hard:
                if c0 < h < c1: c1 = h
            # snappy (owner on Ramadan 1, 15 Dec: "a few pauses… cut it down, make it a bit more snappy… flowy"): inside V["snap"], a
            # breath splits a pause into short gaps the rule above keeps; there anything under -36 dB (breath, room) for 0.18 s+ comes
            # out, leaving 0.08 s after the word and 0.04 s before the next (0.10 s kept after a word, 0.12 s before the next: soft starts and endings sit under -36)
            sn = [(a, b) for k, a, b in V.get("snap", []) if k == ci and a <= c0 < b]
            if sn:
                hi = np.where(e[int(c0 * 100):int(c1 * 100)] >= -36)[0]         # the piece's own edges: 0.04 s before its first word, 0.08 s after its last
                if len(hi): c0, c1 = round(c0 + max(0, hi[0] / 100 - 0.12), 3), round(min(c1, c0 + hi[-1] / 100 + 0.10), 3)   # 0.12 s lead-in:
                                                                        # a soft start (the "pr" of preparing, "the") sits under -36 (0.04 clipped them)
                lo = np.append(e[int(c0 * 100):int(c1 * 100)] < -36, False); k0 = None; cuts = []
                for k, v in enumerate(lo):
                    if v and k0 is None: k0 = k
                    if not v and k0 is not None:
                        if k - k0 >= 24 and k0 > 0 and k < len(lo) - 1: cuts.append((c0 + k0 / 100 + 0.10, c0 + k / 100 - 0.12))
                        k0 = None
                for a, b in cuts: chunks.append((ci, c0, round(a, 3))); c0 = round(b, 3)
            chunks.append((ci, c0, c1))
    json.dump(chunks, open("chunks.json", "w"))
    print(len(chunks), "pieces,", round(sum(b - a for _, a, b in chunks), 1), "s")
    # one piece at a time (ten 4K chains in one filter graph ran out of memory), each frame-accurate, then joined; the clean-up runs on
    # the joined sound so the noise filter hears the room continuously
    for i, (c, a, b) in enumerate(chunks):
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-i", f"c{c}.mp4", "-t", f"{b - a:.3f}", "-vf", f"fps=30,{'crop=%d:%d:%d:%d,' % V['crop'] if V.get('crop') else ''}{GRADE}",
           "-af", f"afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.3f}:d=0.03", "-ar", "48000", "-ac", "1",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", f"p{i:02d}.mov")
    open("parts.txt", "w").write("".join(f"file 'p{i:02d}.mov'\n" for i in range(len(chunks))))
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "parts.txt", "-c:v", "copy", "-af", CLEAN, "-c:a", "aac", "-b:a", "192k", "cut.mp4")
    for i in range(len(chunks)): os.remove(f"p{i:02d}.mov")
    sh("ffmpeg", "-v", "error", "-y", "-i", "cut.mp4", "-vn", "-ac", "1", "-ar", "16000", "cut.wav")
    from faster_whisper import WhisperModel
    m = WhisperModel("medium.en", device="cpu", compute_type="int8")
    ws = [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for s in m.transcribe("cut.wav", word_timestamps=True)[0] for w in s.words]
    json.dump(ws, open("cutwords.json", "w"))
    print(round(dur("cut.mp4"), 1), "s:", " ".join(w for w, s, e in ws))

# ---------------------------------------------------------------- the overlay: soft cards, captions, (r2) the three bubbles
# Cards sit over his chest, below his face (his face fills 30-55% of the height); captions under them; titles above his head.
# Each item: (word to time it on, which time that word is said (1 = first), seconds on screen, the card's HTML).
AR = lambda s: f'<div class="aa">{s}</div>'
EN = lambda s: f'<div class="ee">{s}</div>'
REF = lambda s: f'<small>{s}</small>'
Y122 = AR("إِنَّا أَنزَلْنَاهُ قُرْآنًا عَرَبِيًّا لَّعَلَّكُمْ تَعْقِلُونَ") + EN("“Indeed, We have sent it down as an Arabic Qurʾān so that you may understand.”") + REF("Yūsuf 12:2")
FIXR = {"rafiharabic": "rafiq-arabic", "rafihirabic": "rafiq-arabic", "rafih": "Rafiq", "rafih,": "Rafiq,", "rafeegh": "Rafiq", "khutba": "khuṭbah", "khutba.": "khuṭbah.",
   "khatib": "khaṭīb", "khushoo,": "khushūʿ,", "sahaba": "ṣaḥābah", "taraweeh": "tarāwīḥ", "lord": "Lord", "quran": "Qurʾān", "quran,": "Qurʾān,", "quran.": "Qurʾān."}
PAGE = {
 "r1": dict(
   title=None,
   hook=("RAMADAN IS LESS THAN<br><b>100 DAYS</b> AWAY", 0.0, 3.2),     # owner: "a lot more emphasis… yellow and more bubbly… a warning… pulsate"
   cards=[("six", 1, 6.5, EN("“They would ask Allah for six months to let them reach Ramaḍān, then for six months to accept it from them.”")
                        + REF("Muʿallā ibn al-Faḍl, on the salaf · Ibn Rajab, Laṭāʾif al-Maʿārif")),
          ("arabic", 1, 6.0, Y122),
          ("20", 1, 5.5, EN('<b style="font-size:96px;color:#2E7263">56%</b><br>of everything you say in a four-rakʿah prayer is just <b>20 words</b>')
                        + REF("Rafiq’s count of the prayer")),
          ("conversation", 1, 6.5, EN("“I have divided the prayer between Myself and My servant… When he says ‘All praise is for Allah, Lord of the worlds’, Allah says: ‘My servant has praised Me.’”")
                        + REF("Ṣaḥīḥ Muslim 395 · a ḥadīth qudsī")),
          ("comment", 1, 5.0, '<div class="pillc">comment “RAMADAN” 👇</div>')],
   gold={"ramadan", "change", "overnight", "six", "months", "arabic", "once", "life.", "20", "salah", "salah.", "surahs", "conversation", "lord", "lord."},
   fix={"sahabah": "ṣaḥābah", "sahaba": "ṣaḥābah", "lord": "Lord", "surahs": "sūrahs", "100": "100", "a": "a"}),
 "r2": dict(
   title=None,
   bubbles=[("things", 1), ("one", 1), ("reading", 1), ("three", 1)],     # the row appears on "things"; ticks on 1, 2 ("start reading the Quran"), 3
   labels=["sunnah &amp; nafl", "Qurʾān + translation", "Arabic"],
   cards=[("habit", 1, 6.0, EN("“The most beloved deeds to Allah are the most consistent, even if they are few.”") + REF("al-Bukhārī 6464 · Muslim 783")),
          ("translation", 1, 5.5, AR("شَهْرُ رَمَضَانَ الَّذِي أُنزِلَ فِيهِ الْقُرْآنُ") + EN("“The month of Ramaḍān, in which the Qurʾān was revealed”") + REF("al-Baqarah 2:185")),
          ("key", 1, 6.0, Y122),
          ("click", 1, 6.0, '<div class="pillc">link in bio · Rafiq · free week ✅</div>')],
   gold={"ramadan", "corner.", "two", "months", "habit", "quran", "translation", "arabic", "once", "life.", "key", "salah,", "quran,", "everything.", "allah", "rafiq"},
   fix={"nafal": "nafl", "qutba,": "khuṭbah,", "rafiq's": "Rafiq,", "seven": "7-day", "day": "", "quran": "Qurʾān", "quran,": "Qurʾān,"}),
 "r3": dict(
   title=None,
   cards=[("100", 1, 3.5, '<div class="pillc">less than 100 days to Ramaḍān</div>'),
          ("six", 1, 6.5, EN("“They would ask Allah for six months to let them reach Ramaḍān, then for six months to accept it from them.”")
                        + REF("Muʿallā ibn al-Faḍl, on the salaf · Ibn Rajab, Laṭāʾif al-Maʿārif")),
          ("khushoo", 1, 6.0, AR("قَدْ أَفْلَحَ الْمُؤْمِنُونَ ۝ الَّذِينَ هُمْ فِي صَلَاتِهِمْ خَاشِعُونَ") + EN("“Successful indeed are the believers: those who are humble in their prayer.”") + REF("al-Muʾminūn 23:1–2")),
          ("conversation", 1, 6.5, EN("“I have divided the prayer between Myself and My servant… When he says ‘All praise is for Allah, Lord of the worlds’, Allah says: ‘My servant has praised Me.’”")
                        + REF("Ṣaḥīḥ Muslim 395 · a ḥadīth qudsī")),
          ("map", 1, 4.5, '<div class="pillc">🗺️ your salah map: every word you’ve learnt</div>'),
          ("sign", 2, 5.0, '<div class="pillc">rafiq-arabic.com · link in bio</div>')],
   gold={"ramadan", "chest", "prepare", "advance", "six", "months", "time", "khushoo,", "arabic", "everything", "conversation", "lord", "allah", "connected", "map"},
   fix=FIXR,
   # owner, 17 Dec 2026 (a reference reel, "MrBeast zooms in every 3 to 5 seconds"): the slow zoom loop, glowing hand-drawn doodles on the
   # words they mean, the frame darker with the background blurred and the light on him (the spot step)
   spot=True, drift=True,
   doodles=[("chest", 1, "heart", 720, 1180, 190, 2.4),          # (word, which time, shape, centre x, centre y, size, seconds)
            ("yourself", 1, "think", 790, 300, 300, 2.6),
            ("why", 1, "qs", 0, 0, 0, 1.8),
            ("change", 1, "spark", 0, 0, 0, 1.6),
            ("time", 1, "clock", 830, 560, 220, 1.8),
            ("unlocks", 1, "lock", 830, 560, 220, 2.2),
            ("connected", 1, "heart", 830, 600, 200, 2.2),
            ("understanding", 1, "bulb", 500, 250, 240, 2.4),
            ("huge", 1, "burst", 520, 650, 980, 1.4),
            ("progress", 1, "chart", 820, 560, 240, 1.8)]),
 "taunt": dict(
   title=None,
   cards=[("arabic", 1, 6.0, Y122),
          ("click", 1, 5.0, '<div class="pillc">link in bio · Rafiq · free week ✅</div>')],
   gold={"muslim?", "pray,", "quran,", "jummah", "understand", "salah.", "reading.", "muslim.", "arabic", "waiting"},
   fix=FIXR),
 "life": dict(
   title=None,
   cards=[("quran", 1, 5.5, Y122),
          ("reward", 1, 6.0, EN("“Whoever takes a path to seek knowledge, Allah will make easy for him a path to Paradise.”") + REF("Ṣaḥīḥ Muslim 2699")),
          ("once", 1, 4.0, '<div class="pillc">learn it once · use it for life</div>'),
          ("click", 1, 5.0, '<div class="pillc">link in bio · Rafiq · free week ✅</div>')],
   gold={"harder", "arabic", "fact", "barrier,", "opportunity", "reward", "advantage", "once,", "life,", "taraweeh", "understand", "closer", "deen.", "invest", "religion."},
   fix=FIXR),
}

if CMD == "spot":                    # him cut out of every frame (rembg), the room behind blurred and darker, a soft light on him → spot.mp4
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs("spot/frames", exist_ok=True); os.makedirs("spot/mask", exist_ok=True)
    if not os.listdir("spot/frames"): sh("ffmpeg", "-v", "error", "-y", "-i", "cut.mp4", "-vf", "scale=540:960", "-q:v", "3", "spot/frames/%05d.jpg")
    def run(part):
        from rembg import remove, new_session
        from PIL import Image
        s = new_session("u2net_human_seg")
        for f in sorted(os.listdir("spot/frames"))[part::3]:
            out = "spot/mask/" + f.replace(".jpg", ".png")
            if not os.path.exists(out): remove(Image.open("spot/frames/" + f), session=s, only_mask=True).save(out)
    with ProcessPoolExecutor(3) as ex: list(ex.map(run, range(3)))
    from PIL import Image                # the light: full on his face and chest, falling to 62% at the corners
    yy, xx = np.mgrid[0:1920, 0:1080]; r = np.sqrt(((xx - 520) / 620) ** 2 + ((yy - 820) / 900) ** 2)
    Image.fromarray((255 * (0.62 + 0.38 * np.clip(1.25 - r, 0, 1) ** 1.4 / 1.25 ** 1.4)).astype(np.uint8)).convert("RGB").save("spot/light.png")
    sh("ffmpeg", "-v", "error", "-y", "-i", "cut.mp4", "-framerate", "30", "-i", "spot/mask/%05d.png", "-loop", "1", "-framerate", "30", "-i", "spot/light.png",
       "-filter_complex", "[0:v]format=gbrp,split=2[a][fg];[a]gblur=sigma=14,colorchannelmixer=rr=0.62:gg=0.62:bb=0.66[bg];"   # in RGB: a multiply in YUV turned him green
       "[1:v]scale=1080:1920,format=gray,tmix=frames=3,gblur=sigma=3,format=gbrp[m];[bg][fg][m]maskedmerge[c];[2:v]format=gbrp[l];"
       "[c][l]blend=all_mode=multiply:shortest=1,format=yuv420p[v]",
       "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-r", "30", "-c:a", "copy", "-shortest", "spot.mp4")
    print("spot.mp4", round(dur("spot.mp4"), 2), "s")

# the doodles (owner's reference reel, 17 Dec 2026): glowing yellow lines drawn on as he says the word, a little sway, then gone
DOODLE = {
 "heart": ['M100 170 C40 122 8 84 38 46 C62 18 94 32 100 60 C106 32 138 18 162 46 C192 84 160 122 100 170 Z'],
 "think": ['M70 120 C40 122 36 84 66 82 C64 50 108 44 120 68 C134 42 178 54 168 86 C194 92 188 128 156 126 C150 146 96 148 90 126 C84 130 74 128 70 120 Z',
           'M54 160 a9 9 0 1 0 0.1 0', 'M30 186 a5 5 0 1 0 0.1 0', 'M92 100 h2', 'M118 100 h2', 'M144 100 h2'],
 "q": ['M62 66 C60 26 140 22 140 62 C140 92 100 96 100 126', 'M100 162 a5 5 0 1 0 0.1 0'],
 "star": ['M100 18 Q108 92 182 100 Q108 108 100 182 Q92 108 18 100 Q92 92 100 18 Z'],
 "clock": ['M100 22 a78 78 0 1 0 0.1 0', 'M100 100 L100 52', 'M100 100 L132 116', 'M100 30 v8', 'M170 100 h-8', 'M100 170 v-8', 'M30 100 h8'],
 "lock": ['M48 96 H152 V178 H48 Z', 'M100 124 V148', 'M70 96 V66 C70 30 130 30 130 66 V96'],
 "bulb": ['M100 34 C62 34 46 72 66 100 C78 118 80 126 80 140 H120 C120 126 122 118 134 100 C154 72 138 34 100 34 Z', 'M84 156 H116', 'M88 170 H112',
          'M100 6 V18', 'M34 34 L44 44', 'M166 34 L156 44', 'M16 92 H30', 'M184 92 H170'],
 "chart": ['M20 172 L68 124 L104 144 L172 62', 'M138 60 H174 V96'],
}

if CMD == "page":
    import shutil
    P = PAGE[sys.argv[1]]
    ws = json.load(open("cutwords.json")); END = round(dur("cut.mp4"), 2)
    def at(key, occ=1):
        NUM = {"one": "1", "two": "2", "three": "3", "six": "6", "seven": "7", "ten": "10", "twenty": "20", "hundred": "100"}   # the transcriber
        alt = {key, NUM.get(key, key), {v: k for k, v in NUM.items()}.get(key, key)}                                      # writes either
        hits = [s for w, s, e in ws if re.sub(r"[^a-z0-9]", "", w.lower()) in alt]
        assert len(hits) >= occ, (key, occ, len(hits)); return hits[occ - 1]
    out = "v"; a = os.path.join(out, "assets")
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(a)
    # a keyframe every second for the renderer (it seeks the footage frame by frame: sparse keyframes freeze it)
    sh("ffmpeg", "-v", "error", "-y", "-i", "spot.mp4" if P.get("spot") else "cut.mp4", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-r", "30", "-g", "30", "-keyint_min", "30",
       "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", os.path.join(a, "cut.mp4"))
    for f in ("cinzel-latin-700-normal.woff2", "anton-latin-400-normal.woff2", "fredoka-latin-700-normal.woff2"): shutil.copy(os.path.join(ROOT, "brag-quiz/fonts", f), a)
    shutil.copy(os.path.join(V6, "fonts", "karla-latin-700-normal.woff2"), a)
    shutil.copy(os.path.join(ROOT, "brag-quiz/reels/umrah-vlog/fonts/NotoNaskhArabic-Bold.ttf"), a)
    shutil.copy(os.path.join(V6, "lib/gsap.min.js"), a)
    for f in ("whoosh.wav", "tick-lo.wav"): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/soft", f), a)
    for f in ("tap.wav",): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/ref", f), a)
    for f in ("scratch.wav", "shimmer.wav", "tick.wav"): shutil.copy(os.path.join(ROOT, "brag-quiz/sfx/soft", f), a)
    au = [f'<audio id="voice" src="assets/cut.mp4" data-start="0" data-duration="{END}" data-volume="1" data-track-index="1"></audio>']
    def snd(name, t0, vol):
        d = dur(os.path.join(a, name)); au.append(f'<audio id="s{len(au)}" src="assets/{name}" data-start="{max(0, t0):.3f}" data-duration="{d:.3f}" data-volume="{vol}" data-track-index="{3 + len(au)}"></audio>')
    js = []; T = js.append
    # cards: in from below with a soft whoosh, out downwards with another (the owner: "when it comes in, and when it goes out, swoosh")
    html = ""; busy = []
    P["cards"] = sorted(P["cards"], key=lambda c: at(c[0], c[1]))          # in the order they're said (the next-card rule below needs it)
    for i, (key, occ, d, inner) in enumerate(P["cards"]):
        t0 = at(key, occ) - 0.2; t1 = min(t0 + d, END - 0.2)
        if i + 1 < len(P["cards"]): t1 = min(t1, at(*P["cards"][i + 1][:2]) - 0.2 - 0.45)   # gone before the next one comes in (Taunt: two stacked)
        html += f'<div class="card" id="cd{i}">{inner}</div>'
        T(f'tl.fromTo("#cd{i}", {{opacity:0, y:90, scale:0.96}}, {{opacity:1, y:0, scale:1, duration:0.55, ease:"power3.out"}}, {t0:.2f});'); snd("whoosh.wav", t0 - 0.05, 0.22)
        T(f'tl.to("#cd{i}", {{opacity:0, y:90, duration:0.4, ease:"power2.in"}}, {t1:.2f});'); snd("whoosh.wav", t1 - 0.05, 0.16)
        busy.append((t0, t1 + 0.4))
    if P.get("title"):
        txt, t0, t1 = P["title"]
        html += f'<div class="ttl" id="ttl">{txt}</div>'
        T(f'tl.fromTo("#ttl", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out"}}, {t0:.2f});')
        T(f'tl.to("#ttl", {{opacity:0, y:-30, duration:0.35, ease:"power2.in"}}, {t1:.2f});')
    if P.get("hook"):
        txt, t0, t1 = P["hook"]
        html += f'<div id="hook"><div class="warn">⚠️</div><div class="hk">{txt}</div></div>'
        T(f'tl.fromTo("#hook", {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.5, ease:"back.out(2)"}}, {t0:.2f});')
        T(f'tl.fromTo("#hook", {{scale:1}}, {{scale:1.07, duration:0.32, yoyo:true, repeat:{max(1, int((t1 - t0 - 0.6) / 0.32) // 2 * 2 - 1)}, ease:"sine.inOut", immediateRender:false}}, {t0 + 0.5:.2f});')
        T(f'tl.fromTo("#hook .warn", {{rotation:-10}}, {{rotation:10, duration:0.16, yoyo:true, repeat:{int((t1 - t0) / 0.16) // 2 * 2 - 1}, ease:"sine.inOut"}}, {t0 + 0.3:.2f});')
        T(f'tl.to("#hook", {{opacity:0, scale:0.85, duration:0.35, ease:"power2.in"}}, {t1:.2f});')
        snd("tick-lo.wav", t0 + 0.05, 0.5)
    if P.get("bubbles"):
        (k0, o0), *ticks = P["bubbles"]; tb = at(k0, o0)
        html += '<div id="bub">' + "".join(f'<div class="bb" id="bb{i}"><span class="n">{i + 1}</span><span class="tk">✓</span><em>{l}</em></div>'
                                          for i, l in enumerate(P["labels"])) + "</div>"
        T(f'tl.fromTo(".bb", {{opacity:0, y:30, scale:0.8}}, {{opacity:1, y:0, scale:1, duration:0.45, stagger:0.15, ease:"back.out(1.6)"}}, {tb - 0.1:.2f});')
        for k in range(3): snd("tap.wav", tb + k * 0.15, 0.25)
        for i, (k, o) in enumerate(ticks):
            tt = at(k, o)
            T(f'tl.to("#bb{i}", {{backgroundColor:"{TEAL}", borderColor:"{GOLD}", scale:1.08, duration:0.3, ease:"back.out(1.8)"}}, {tt:.2f});')
            T(f'tl.to("#bb{i}", {{scale:1, duration:0.25, ease:"power2.out"}}, {tt + 0.35:.2f});')
            T(f'tl.to("#bb{i} .n", {{opacity:0, scale:0.4, duration:0.2, ease:"power2.in"}}, {tt:.2f});')
            T(f'tl.fromTo("#bb{i} .tk", {{opacity:0, scale:0.3}}, {{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}}, {tt + 0.1:.2f});')
            T(f'tl.to("#bb{i} em", {{color:"{GOLD}", duration:0.3, ease:"power2.out"}}, {tt:.2f});')
            snd("tick-lo.wav", tt + 0.1, 0.4)
        T(f'tl.to("#bub", {{opacity:0, y:-30, duration:0.4, ease:"power2.in"}}, {at("click") - 0.6:.2f});')
    if P.get("drift"):                   # the reference reel measured frame by frame (17 Dec): not the slow 2 s drift its caption says, but ~10%
        # moves in under a second, held a few seconds; ours at 105% over 2 s was there (measured) but the owner could barely see it. So: on a
        # sentence's first word, at least 3.5 s since the last move, in to 110% or back out, 0.9 s eased, on his face
        T('gsap.set("#bg", {transformOrigin:"50% 36%"});')
        last, inn = -9, False
        for i, (w, s0, e0) in enumerate(ws):
            brk = i == 0 or ws[i - 1][0][-1] in ".?!," or s0 - ws[i - 1][2] > 0.3       # a sentence, a comma or a pause; never more than 5.5 s still
            if ((brk and s0 - last >= 3.5) or s0 - last >= 5.5) and s0 < END - 2:
                inn = not inn; last = s0
                T(f'tl.to("#bg", {{scale:{1.1 if inn else 1}, duration:0.9, ease:"power2.inOut"}}, {max(0.4, s0 - 0.15):.2f});')
    def svg(kind, x, y, size, rot=0, did=""):
        paths = "".join(f'<path d="{d}"/><path class="echo" d="{d}"/>' for d in DOODLE[kind])
        return (f'<svg class="dd{" " + did if did else ""}" viewBox="0 0 200 200" style="left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size}px;height:{size}px;'
                f'transform:rotate({rot}deg)">{paths}</svg>')
    for i, (key, occ, kind, x, y, size, hold) in enumerate(P.get("doodles", [])):
        t0 = at(key, occ) - 0.05; g = f"dg{i}"
        if kind == "qs": parts = [("q", 180, 500, 220, -16), ("q", 890, 400, 240, 12), ("q", 900, 800, 160, 22)]
        elif kind == "spark": parts = [("star", 220, 470, 120, 0), ("star", 850, 380, 150, 10), ("star", 870, 820, 90, -8)]
        elif kind == "burst": parts = None
        else: parts = [(kind, x, y, size, 6 if x > 540 else -6)]
        if parts: html += f'<div class="dg" id="{g}">' + "".join(svg(k, px, py, ps, pr) for k, px, py, ps, pr in parts) + "</div>"
        else:                            # lines bursting out around his head
            import math
            ds = " ".join(f"M{100 + 80 * math.cos(math.radians(a)):.1f} {100 + 80 * math.sin(math.radians(a)):.1f} L{100 + 97 * math.cos(math.radians(a)):.1f} {100 + 97 * math.sin(math.radians(a)):.1f}"
                          for a in range(0, 360, 30))
            DOODLE["burst"] = [ds]; html += f'<div class="dg" id="{g}">{svg("burst", x, y, size)}</div>'
        T(f'tl.set("#{g}", {{opacity:1}}, {t0:.2f});')
        T(f'tl.fromTo("#{g} path", {{strokeDashoffset:(i, el) => el.__len}}, {{strokeDashoffset:0, duration:0.5, stagger:0.04, ease:"power2.out"}}, {t0:.2f});')
        T(f'tl.fromTo("#{g} svg", {{scale:0.7}}, {{scale:1, duration:0.5, stagger:0.12, ease:"back.out(2)"}}, {t0:.2f});')
        T(f'tl.to("#{g} svg", {{y:-8, duration:{hold / 2:.2f}, yoyo:true, repeat:1, ease:"sine.inOut"}}, {t0 + 0.5:.2f});')
        if kind == "heart": T(f'tl.to("#{g} svg", {{scale:1.12, duration:0.25, yoyo:true, repeat:3, ease:"sine.inOut"}}, {t0 + 0.55:.2f});')
        if kind == "clock": T(f'tl.to("#{g} path:nth-child(n+3):nth-child(-n+6)", {{rotation:360, svgOrigin:"100 100", duration:{hold:.2f}, ease:"power1.inOut"}}, {t0 + 0.4:.2f});')
        if kind == "lock": T(f'tl.to("#{g} path:nth-child(5), #{g} path:nth-child(6)", {{y:-22, rotation:-18, svgOrigin:"130 96", duration:0.45, ease:"back.out(2)"}}, {t0 + 0.6:.2f});')
        T(f'tl.to("#{g}", {{opacity:0, scale:0.9, duration:0.3, ease:"power2.in"}}, {t0 + 0.5 + hold:.2f});')
        snd("scratch.wav", t0, 0.18); snd("shimmer.wav", t0 + 0.1, 0.12) if kind in ("spark", "bulb", "lock", "burst") else None
        if kind == "clock": snd("tick.wav", t0 + 0.5, 0.25)
    # captions: up to four words a line, each rising in on its word, key words in gold; the line slides away as the next comes in
    fix = P["fix"]; caps = ""; k = 0; chunk = []
    for i, (w, s, e) in enumerate(ws):
        lw = w.lower(); w = fix.get(lw, w)
        if not w: continue
        if chunk and re.match(r"^[.%-]", w):                    # ".com", "%", "-day": part of the word before
            chunk[-1] = (chunk[-1][0] + w, chunk[-1][1], chunk[-1][2]); continue
        chunk.append((w, s, lw in P["gold"] or re.sub(r"[^a-z0-9]", "", lw) in P["gold"]))
        nxt = ws[i + 1][1] if i + 1 < len(ws) else e + 0.6
        if w[-1] in ",.?!" or len(chunk) >= 4 or nxt - e > 0.5 or i + 1 == len(ws):
            caps += f'<div class="cap" id="cp{k}">' + " ".join(f'<span id="cp{k}w{j}"{" class=g" if g else ""}>{x}</span>' for j, (x, _, g) in enumerate(chunk)) + "</div>"
            T(f'tl.set("#cp{k}", {{opacity:1}}, {chunk[0][1] - 0.03:.2f});')
            for j, (x, s0, g) in enumerate(chunk):
                T(f'tl.fromTo("#cp{k}w{j}", {{opacity:0, y:22, scale:{0.8 if g else 1}}}, {{opacity:1, y:0, scale:1, duration:0.22, ease:"{"back.out(2)" if g else "power3.out"}"}}, {s0:.2f});')
            T(f'tl.to("#cp{k}", {{opacity:0, y:-16, duration:0.12, ease:"power2.in"}}, {min(nxt - 0.16, e + 0.48):.2f});')
            k += 1; chunk = []
    css = f"""
@font-face {{ font-family:"CZ"; src:url("assets/cinzel-latin-700-normal.woff2"); }}
@font-face {{ font-family:"AN"; src:url("assets/anton-latin-400-normal.woff2"); }}
@font-face {{ font-family:"AM"; src:url("assets/NotoNaskhArabic-Bold.ttf"); }}
@font-face {{ font-family:"KA"; src:url("assets/karla-latin-700-normal.woff2"); }}
@font-face {{ font-family:"FR"; src:url("assets/fredoka-latin-700-normal.woff2"); }}
#hook {{ position:absolute; left:50px; right:50px; top:150px; text-align:center; opacity:0; transform-origin:50% 50%; }}
#hook .warn {{ font-size:110px; line-height:1; margin-bottom:6px; }}
#hook .hk {{ font-family:FR; font-size:86px; line-height:1.05; color:#FFD23F; text-transform:uppercase; -webkit-text-stroke:3px #3a2a00;
  text-shadow:0 7px 0 #b8860b, 0 14px 30px rgba(0,0,0,.45); }} #hook .hk b {{ font-size:140px; color:#FFE45C; }}
* {{ margin:0; box-sizing:border-box; }} html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
#bg {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
.card {{ position:absolute; left:90px; right:90px; top:1110px; padding:28px 34px 22px; border-radius:22px; background:rgba(246,238,219,.97); color:{INK}; text-align:center; opacity:0;
  box-shadow:0 24px 50px rgba(0,0,0,.35), inset 0 0 0 6px #e7d6ab, inset 0 0 0 9px {TEAL}; }}
.card .aa {{ font-family:AM; font-size:58px; direction:rtl; line-height:1.6; color:{INK}; }}
.card .ee {{ font-family:CZ; font-size:38px; line-height:1.3; color:{INK}; }} .card .ee b {{ color:{TEAL}; }}
.card small {{ display:block; font-family:KA; font-size:26px; color:#5d6b66; margin-top:12px; }}
.pillc {{ display:inline-block; font-family:KA; font-size:48px; color:{INK}; }}
.ttl {{ position:absolute; left:0; right:0; top:250px; text-align:center; font-family:AN; font-size:120px; letter-spacing:.02em; color:#fff; opacity:0; text-shadow:0 6px 24px rgba(0,0,0,.45); }}
.cap {{ position:absolute; left:60px; right:60px; top:1560px; text-align:center; font-family:AN; font-size:76px; line-height:1.1; text-transform:uppercase; color:#fff; opacity:0;
  text-shadow:0 4px 0 rgba(0,0,0,.55), 0 0 24px rgba(0,0,0,.45); }}
.cap span {{ display:inline-block; opacity:0; margin:0 6px; }} .cap .g {{ color:{GOLD}; }}
#bub {{ position:absolute; left:0; right:0; top:170px; display:flex; justify-content:center; gap:46px; }}
.bb {{ position:relative; width:150px; height:150px; border-radius:50%; background:rgba(246,238,219,.95); border:6px solid {TEAL}; display:grid; place-items:center; opacity:0; box-shadow:0 16px 34px rgba(0,0,0,.35); }}
.bb .n {{ font-family:CZ; font-size:76px; color:{TEAL}; }} .bb .tk {{ position:absolute; font-family:KA; font-size:84px; color:{CREAM}; opacity:0; }}
.dg {{ position:absolute; inset:0; opacity:0; pointer-events:none; }}
.dd {{ position:absolute; overflow:visible; filter:drop-shadow(0 0 5px #FFD21F) drop-shadow(0 0 16px rgba(255,184,0,.8)); }}
.dd path {{ fill:none; stroke:#FFE45C; stroke-width:8; stroke-linecap:round; stroke-linejoin:round; }}
.dd path.echo {{ stroke-width:3; opacity:.75; transform:translate(4px,3px) rotate(1.5deg); }}
.bb em {{ position:absolute; top:164px; left:-40px; right:-40px; text-align:center; font-style:normal; font-family:KA; font-size:30px; color:#fff; text-shadow:0 2px 10px rgba(0,0,0,.6); }}
"""
    open(os.path.join(out, "index.html"), "w").write(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><title>{V["id"]}</title>
<script src="assets/gsap.min.js"></script><style>{css}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{END}">
<video id="bg" src="assets/cut.mp4" data-start="0" data-duration="{END}" data-track-index="2" muted playsinline></video>
{html}{caps}
{chr(10).join(au)}
</div><script>
document.querySelectorAll(".dd path").forEach(p => {{ const L = p.getTotalLength() + 2; p.__len = L; p.style.strokeDasharray = L; p.style.strokeDashoffset = L; }});
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;</script></body></html>
""")
    print("page", END, "s,", k, "caption lines,", len(P["cards"]), "cards")

if CMD == "finish":                                     # two-pass loudnorm to -14 LUFS (VIDEO-STYLE: about -14.5, true peak under -0.5)
    J = subprocess.run(["ffmpeg", "-i", "raw.mp4", "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(J[J.rindex("{"):J.rindex("}") + 1])
    sh("ffmpeg", "-v", "error", "-y", "-i", "raw.mp4", "-c:v", "copy", "-af",
       f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.84:level=false,aresample=48000",   # never over -1.5 dB (Arabic is for life peaked at +0.2)
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", V["id"] + ".mp4")
    r = subprocess.run(["ffmpeg", "-i", V["id"] + ".mp4", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    print(V["id"], round(dur(V["id"] + ".mp4"), 1), "s;", " ".join(re.findall(r"(I:\s+-?[\d.]+ LUFS|Peak:\s+-?[\d.]+ dBFS)", r[r.rindex("Summary"):])))

if CMD == "check":
    from faster_whisper import WhisperModel
    m = WhisperModel("medium.en", device="cpu", compute_type="int8")
    chunks = json.load(open("chunks.json")); t = 0.0
    for i, (c, a, b) in enumerate(chunks[:-1]):
        t += b - a
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t - 1.8):.2f}", "-t", "3.6", "-i", "cut.wav", "join.wav")
        txt = " ".join(w.word.strip() for s in m.transcribe("join.wav", word_timestamps=True, initial_prompt="Um, uh, and, and the, I, I")[0] for w in s.words)
        print(f"join {i + 1:2d} at {t:6.2f}: …{txt}…")
    ws = [re.sub(r"[^a-z0-9']", "", w.lower()) for w, s, e in json.load(open("cutwords.json"))]
    for n in (4, 3, 2):
        for i in range(len(ws) - 2 * n + 1):
            if ws[i:i + n] == ws[i + n:i + 2 * n] and ws[i]: print("REPEAT:", " ".join(ws[i:i + 2 * n]))
