#!/usr/bin/env python3
"""The four videos for the week of 19 Dec 2026 (#402), all in the every-video standard (FORMATS.md), built like build_nov21.py:
Callum's spoken hook with one shouted word slammed on, a background that fits the hook's words, a click on every count, Rafiq's
Arabic level with Callum, the closing ask heard in full, the fountain bed, the cream page (never the pastel one).

  w10-ibad      The tashahhud's "peace be upon us and upon the righteous servants of Allah", word by word, and why it reaches every
                righteous servant in the heavens and the earth (al-Bukhārī 831); your turn: عَلَيْكُمْ
  g16-didnt     "I didn't…": ما in front of the past (rule_quiz, g6's hook, as g13-not)
  g17-hal       Questions: هَلْ in front (rule_quiz with its own hook: ONE tiny word)
  l6-read       Read the word, each one harder (the weekly ladder): باب, قَلَم, مَسْجِد, مَدْرَسَة, then الصّالِحِينَ

  python3 brag-quiz/build_dec19.py [id ...]          then  python3 brag-quiz/framecap.py brag-quiz/out/<id>/composition brag-quiz/out/<id>/<id>.mp4
  python3 brag-quiz/build_dec19.py --level [id ...]
Voices: brag-quiz/voice/dec19-lines.json (one ElevenLabs run); word timings from align_words.py (pocketsphinx)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_formula as BF, build_teach as T, build_social as SO
from build_formula import clip, say_up, hook_in, count_down, cap, cap_out, whip_in, whip_out
from build_ten import cnt, reveal
from build_nov21 import letters_bg

V = "brag-quiz/voice/dec19/"
CLICK = "brag-quiz/sfx/ref/click.wav"

# ------------------------------------------------------------------------------------------------ w10-ibad
LINE = "السَّلامُ عَلَيْنا وَعَلى عِبادِ اللَّهِ الصّالِحِينَ"
ROWS = [(["السَّلامُ"], "m1", "Peace"), (["عَلَيْنا"], "m2", "be upon us"),
        (["وَعَلى", "عِبادِ", "اللَّهِ"], "m3", "and upon the servants of Allah"), (["الصّالِحِينَ"], "m4", "the righteous")]
def w10():
    """A salah line word by word in the standard (w9's shape): Callum's hook (EVERY shouted; the counter clicks to 5 prayers a day),
    the line said whole (the app's recording), row by row (Rafiq says the words, Callum the meaning), the hadith (al-Bukhārī 831:
    "when you say it, it reaches every righteous servant of Allah in the heavens and the earth"), your turn عَلَيْكُمْ, the ask.
    Meanings: salah-data.js."""
    c = SO.vcomp("w10-ibad", "SALAH WORD BY WORD"); c.bed = True; body = []
    t = hook_in(c, body, ("EVERY time you sit in salah, you send peace to every righteous servant of Allah, in the heavens and the earth.".split(),
                          {0: "loud", 8: "red", 11: "circle"}, V + "w10-h1.mp3"),
                bg=letters_bg(["السَّلامُ", "عَلَيْنا", "عِبادِ", "اللَّهِ", "سَلام", "عَلى", "السَّلامُ", "عِبادِ", "سَلام", "اللَّهِ", "عَلَيْنا", "سَلام"],
                              "PRAYERS A DAY", 5, red=("سَلام",)))
    c.css += (".cc { position:absolute; left:70px; right:70px; text-align:center; font-weight:700; font-size:58px; line-height:1.2; color:var(--ink); }"
              ".cw { display:inline-block; opacity:0; } .cw.r { color:var(--rubric); } .cw.g { color:var(--verdigris); }"
              ".lbg { font-size:96px !important; }"
              ".w9line { position:absolute; left:60px; right:60px; text-align:center; direction:rtl; font-family:var(--ar); font-weight:700; line-height:1.7; color:var(--ink); }"
              ".w9rows { position:absolute; left:60px; right:60px; top:410px; display:flex; flex-direction:column; gap:22px; }"
              ".w9row { display:flex; align-items:center; justify-content:space-between; min-height:170px; padding:6px 36px; background:var(--card); "
              "border:4px solid rgba(23,38,43,.12); border-radius:30px; box-shadow:0 12px 26px -16px rgba(23,38,43,.35); }"
              ".w9row .en { font-weight:700; font-size:42px; color:var(--ink); max-width:440px; text-align:left; line-height:1.15; }"
              ".w9row .ar { font-family:var(--ar); font-weight:700; font-size:84px; line-height:1.5; direction:rtl; }"
              ".w9row .ar span { display:inline-block; }"
              ".hq { position:absolute; left:80px; right:80px; top:1330px; padding:30px 40px; text-align:center; background:var(--card); border-radius:30px; "
              "border:4px solid #E9B949; box-shadow:0 18px 40px -18px rgba(23,38,43,.4); font-size:44px; line-height:1.3; color:var(--ink); }"
              ".hq small { display:block; margin-top:10px; font-size:32px; color:var(--ink-soft); }"
              ".w9q { position:absolute; left:0; right:0; text-align:center; font-family:var(--ar); font-weight:700; font-size:220px; line-height:1.3; color:var(--ink); }"
              ".w9ops { position:absolute; left:90px; right:90px; top:1010px; display:flex; flex-direction:column; gap:22px; }"
              ".w9ops .op { height:120px; display:flex; align-items:center; justify-content:center; border-radius:28px; background:var(--card); "
              "border:4px solid rgba(23,38,43,.13); } .w9ops .op b { font-size:56px; font-weight:700; color:var(--ink); }")
    # 1. the line, said whole
    body.append(f'<div class="sec" id="ln"><div class="q2" style="top:300px">IN EVERY TASHAHHUD</div>'
                f'<div class="w9line" id="lnar" style="top:470px;font-size:100px">{LINE}</div></div>')
    whip_in(c, "ln", t)
    dl = clip(c, V + "w10-l1.mp3", t + 0.1); body.append(cap(c, "c0", V + "w10-l1.mp3", t + 0.1, (("salah", "g"), ("prophet", "g"))))
    c.css += "#c0 { top:1250px; }"
    c.t(f'tl.fromTo("#lnar", {{opacity:0, scale:0.95}}, {{opacity:1, scale:1, duration:0.5, ease:"power3.out"}}, {t + 0.2:.2f});')
    u = t + 0.1 + dl + 0.25; cap_out(c, "c0", u)
    d = say_up(c, LINE, u)
    c.t(f'tl.fromTo("#lnar", {{scale:1}}, {{scale:1.03, duration:{d:.2f}, ease:"none", immediateRender:false}}, {u:.2f});')
    t = whip_out(c, "ln", u + d + 0.4)
    # 2. word by word
    rows = "".join(f'<div class="w9row" id="wr{k}"><div class="en" id="wr{k}e">{en}</div><div class="ar">'
                   + " ".join(f'<span id="wr{k}a{j}">{w}</span>' for j, w in enumerate(ws)) + '</div></div>'
                   for k, (ws, _, en) in enumerate(ROWS))
    body.append(f'<div class="sec" id="wb"><div class="q2" style="top:300px">WORD BY WORD</div><div class="w9rows">{rows}</div>'
                '<div class="hq" id="hq">“…it reaches <b>every righteous servant of Allah</b> in the heavens and the earth.”<small>The Prophet, peace be upon him · al-Bukhārī 831</small></div></div>')
    c.css += ".hq small { font-family:var(--la), var(--ar); }"
    whip_in(c, "wb", t); t += 0.25
    for k, (ws, m, en) in enumerate(ROWS):
        c.inn(f"#wr{k}", t, 30); c.t(f'tl.set("#wr{k}e", {{opacity:0}}, 0);')
        for j, w in enumerate(ws):
            c.t(f'tl.fromTo("#wr{k}a{j}", {{opacity:0.25}}, {{opacity:1, duration:0.2}}, {t + 0.1:.2f});')
            dw = say_up(c, w, t + 0.1); c.sfx("tap", t + 0.1); t += dw + 0.05
        mp3 = V + f"w10-{m}.mp3"; dm = clip(c, mp3, t + 0.1)
        c.t(f'tl.fromTo("#wr{k}e", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:0.35, ease:"power3.out"}}, {t + 0.12:.2f});')
        t += 0.1 + dm + 0.35
    # 3. why it matters: the hadith
    mp3 = V + "w10-rule.mp3"; dr = clip(c, mp3, t + 0.1)
    c.t(f'tl.set("#hq", {{opacity:0}}, 0);')
    c.t(f'tl.fromTo("#hq", {{opacity:0, y:40, scale:0.96}}, {{opacity:1, y:0, scale:1, duration:0.45, ease:"back.out(1.6)"}}, {t + 0.3:.2f});')
    hit = t + 0.1 + BF.key_at(mp3, "every", 2.5)
    c.t(f'tl.to(["#wr2", "#wr3"], {{borderColor:"#E9B949", scale:1.03, duration:0.25, ease:"power2.out"}}, {hit:.2f});'); clip(c, CLICK, hit, 0.8)
    c.t(f'tl.fromTo("#hq b", {{color:"#17262B"}}, {{color:"#B4322A", duration:0.25}}, {hit:.2f});')
    t = whip_out(c, "wb", t + 0.1 + dr + 0.6)
    # 4. your turn: عَلَيْكُمْ
    body.append('<div class="sec" id="yq"><div class="q2" style="top:300px">YOUR TURN</div>'
                '<div class="w9q" id="yqa" style="top:400px">عَلَيْكُمْ</div>' + cnt("yqc", 790) + '<div class="w9ops">'
                + "".join(f'<div class="op" id="yo{i}"><b>{o}</b></div>' for i, o in enumerate(["upon us", "upon you all", "upon them"])) + '</div></div>')
    whip_in(c, "yq", t)
    da = clip(c, V + "w10-q1a.mp3", t + 0.1); c.t(f'tl.fromTo("#yqa", {{opacity:0, scale:0.9}}, {{opacity:1, scale:1, duration:0.4, ease:"power3.out"}}, {t + 0.2:.2f});')
    dq = say_up(c, "عَلَيْكُمْ", t + 0.1 + da + 0.1)
    tb = t + 0.1 + da + 0.1 + dq + 0.15; db = clip(c, V + "w10-q1b.mp3", tb)
    for i in range(3): c.inn(f"#yo{i}", tb + BF.key_at(V + "w10-q1b.mp3", ["us", "all", "them"][i], 0.4 + i * 0.7) - 0.05)
    done = count_down(c, "yqc", tb + db + 0.25)
    reveal(c, "#yo1", ["#yo0", "#yo2"], done); c.sfx("correct", done)
    d2 = say_up(c, "عَلَيْكُمْ", done + 0.3)
    t = done + 0.3 + d2 + 1.4; c.out_("#yq", t); t += 0.4
    end = clip(c, V + "w10-end.mp3", t + 0.4)
    body.append(c.end(t, "Which line comes straight after it? Comment it 👇 and send this to someone you pray with"))
    c.write("\n".join("      " + b for b in body), round(t + 0.4 + end + 0.9, 2))

# ------------------------------------------------------------------------------------------------ g16-didnt
def g16():
    """rule_quiz (g6's shape and hook, as g13-not): ذَهَبْتُ I went → ما ذَهَبْتُ I didn't go → ما ذَهَبْنا we didn't go; ما in front of the
    past, the verb unchanged. Quiz: شَرِبَ → he didn't drink? (traps لا يَشْرَبُ he doesn't drink, ما شَرِبَتْ she didn't drink);
    كَتَبْتُ → I didn't write? (traps لا أَكْتُبُ I don't write, ما كَتَبَ he didn't write)."""
    W = V + "g16-"
    BF.rule_quiz("g16-didnt", W,
        [("ذَهَبْتُ", 'ذَهَبْتُ', "I went", "", W + "t1"), ("ما ذَهَبْتُ", '<em>ما</em> ذَهَبْتُ', "I didn’t go", "", W + "t2"),
         ("ما ذَهَبْنا", '<em>ما</em> ذَهَبْنا', "we didn’t go", "", W + "t3")],
        'one word in front of the past: <bdi lang="ar" dir="rtl">ما</bdi> = didn’t',
        ('didn’t = <span class="ar" lang="ar"><em>ما</em></span> in front', 'and the past verb stays exactly the same'),
        [("شَرِبَ", "he drank", "he didn’t drink", ["لا يَشْرَبُ", "ما شَرِبَ", "ما شَرِبَتْ"], 1, '<bdi lang="ar"><em>ما</em></bdi> + the past = didn’t'),
         ("كَتَبْتُ", "I wrote", "I didn’t write", ["ما كَتَبْتُ", "لا أَكْتُبُ", "ما كَتَبَ"], 0, '<bdi lang="ar"><em>ما</em></bdi> + the past = didn’t')],
        "How many did you get? 0, 1 or 2? Comment below 👇 and send this to your Arabic study buddy",
        words={"ما ذَهَبْتُ": W + "ma-dhahabtu.mp3", "ما ذَهَبْنا": W + "ma-dhahabna.mp3", "ما شَرِبَ": W + "ma-shariba.mp3", "ما كَتَبْتُ": W + "ma-katabtu.mp3"})

# ------------------------------------------------------------------------------------------------ g17-hal
def g17():
    """rule_quiz with its own hook (ONE shouted; question marks drift round the page, the counter clicks to 1 word): تَعْرِفُ you know →
    هَلْ تَعْرِفُ؟ do you know? → هَلْ ذَهَبْنا؟ did we go?; هَلْ in front, nothing else changes. Quiz: يَشْرَبُ → does he drink?
    (traps لا يَشْرَبُ, ما شَرِبَ); كَتَبْتَ you wrote → did you write? (traps ما كَتَبْتَ, هَلْ كَتَبْتُ did I write: g9's ـتُ / ـتَ)."""
    W = V + "g17-"
    BF.rule_quiz("g17-hal", W,
        [("تَعْرِفُ", 'تَعْرِفُ', "you know", "", W + "t1"), ("هَلْ تَعْرِفُ؟", '<em>هَلْ</em> تَعْرِفُ؟', "do you know?", "", W + "t2"),
         ("هَلْ ذَهَبْنا؟", '<em>هَلْ</em> ذَهَبْنا؟', "did we go?", "", W + "t3")],
        'one word in front: <bdi lang="ar" dir="rtl">هَلْ</bdi> = a question',
        ('a question = <span class="ar" lang="ar"><em>هَلْ</em></span> in front', 'and nothing else changes'),
        [("يَشْرَبُ", "he drinks", "does he drink?", ["هَلْ يَشْرَبُ؟", "لا يَشْرَبُ", "ما شَرِبَ"], 0, '<bdi lang="ar"><em>هَلْ</em></bdi> in front = a question'),
         ("كَتَبْتَ", "you wrote", "did you write?", ["ما كَتَبْتَ", "هَلْ كَتَبْتُ؟", "هَلْ كَتَبْتَ؟"], 2, '<bdi lang="ar"><em>هَلْ</em></bdi> in front = a question')],
        "How many did you get? 0, 1 or 2? Comment below 👇 and send this to your Arabic study buddy",
        words={"هَلْ تَعْرِفُ؟": W + "hal-tarifu.mp3", "هَلْ ذَهَبْنا؟": W + "hal-dhahabna.mp3", "هَلْ يَشْرَبُ؟": W + "hal-yashrabu.mp3",
               "هَلْ كَتَبْتَ؟": W + "hal-katabta.mp3", "هَلْ كَتَبْتُ؟": W + "hal-katabta.mp3"},
        hook=("ONE tiny word turns anything into a question in Arabic. Most learners never notice it.".split(), {0: "loud", 2: "red", 7: "circle"}, W + "h1.mp3"),
        bg=letters_bg(["؟", "هَلْ", "؟", "?", "هَلْ", "؟", "?", "هَلْ", "؟", "?", "؟", "هَلْ"], "WORD", 1, red=("هَلْ",)))

# ------------------------------------------------------------------------------------------------ l6-read
def l6():
    """The weekly ladder #6: read the word, each one harder. Rafiq says each word (the app's recordings). The percentages are a game
    device, as on l5. The final boss الصّالِحِينَ is from the tashahhud (said in every salah)."""
    A = lambda w, sz=170: f'<span class="ar" lang="ar" style="font-size:{sz}px">{w}</span>'
    BF.ladder("l6-read", [
        (90, "Easy one first. Can you read it?", A("باب"), "<b>bāb · door</b>", "باب", "ans", ""),
        (70, "Next one. What does it say?", A("قَلَم"), "<b>qalam · pen</b>", "قَلَم", "ans", ""),
        (45, "A bit longer. Read it out loud:", A("مَسْجِد"), "<b>masjid · mosque</b>", "مَسْجِد", "ans", ""),
        (20, "Harder. Can you read this one?", A("مَدْرَسَة"), "<b>madrasah · school</b>", "مَدْرَسَة", "ans", "Got this far? Comment below 👇"),
        (3, "The final boss 😈 You say it in every salah:", A("الصّالِحِينَ", 140), "<b>aṣ-ṣāliḥīn · the righteous</b>", "الصّالِحِينَ", "ans", ""),
    ], "How far did you get? Comment your level 👇 and send this to someone learning to read Arabic",
        kicker="QUIZ · READ ARABIC",
        hook=("FIVE Arabic words. The last one stops most beginners. How far can you read?".split(), {0: "loud", 4: "red", 8: "circle"}, V + "l6-h1.mp3"),
        vo=[V + f"l6-q{k}.mp3" for k in range(1, 6)], end=V + "l6-end.mp3",
        bg=letters_bg(["باب", "قَلَم", "مَسْجِد", "ب", "ق", "م", "س", "ج", "د", "ر", "ص", "ح"], "WORDS", 5, red=("مَسْجِد",)))

ALL = {"w10-ibad": w10, "g16-didnt": g16, "g17-hal": g17, "l6-read": l6}
if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("--")]
    T.LUFS.update({v: -16.0 for v in ALL})
    for vid, fn in ALL.items():
        if ids and vid not in ids: continue
        T.level(vid) if "--level" in sys.argv else fn()
