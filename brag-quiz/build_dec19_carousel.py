#!/usr/bin/env python3
"""Carousels for the week of 19 Dec 2026 (#402), in build_sheet_carousel.py's look (our colours, light or dark, never the pastel page).

  forms    One letter, four shapes: ع ه ك ي alone, at the start, in the middle and at the end (the alphabet series, after dots and join)
  dhikr    After every salah: subḥān Allāh, al-ḥamdu lillāh, Allāhu akbar 33 times each, and the line that makes 100 (Muslim 597)
  nois     Arabic has no word for "is": اللَّهُ أَكْبَرُ, الْحَمْدُ لِلَّهِ, then a "the" trap quiz
  forget   Why you forget the Arabic you learn, and the two fixes (testing yourself, spacing it out); Rafiq does both: link in bio
  ikhlas   Sūrat al-Ikhlāṣ word by word (a third of the Qur'an: al-Bukhārī 5013)
  salawat  Jumuʿah: send ṣalawāt on the Prophet ﷺ, word by word (Abū Dāwūd 1047, Muslim 408)

  python3 brag-quiz/build_dec19_carousel.py [set ...]   ->   brag-quiz/stills/<set>-tiktok/<set>-01.jpg ... (1080 x 1920)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_sheet_carousel as B
from build_sheet_carousel import A, TEAL, INK

def page(theme, kicker, wm, slides):
    B.WM = wm
    return [B.page(theme, kicker, s, i + 1, len(slides)) for i, s in enumerate(slides)]

def chips(ws, size=80):
    return '<div class="chips">' + "".join(f'<div class="chip"><span class="ar g" style="font-size:{size}px">{a}</span><span>{m}</span></div>' for a, m in ws) + '</div>'

# ---------------------------------------------------------------- forms (light)
LETTERS = [  # (letter, name, [(shape, word with the letter in red, transliteration · meaning)] alone, start, middle, end)
    ("ع", "ʿayn", [("ع", 'شارِ<span class="r">ع</span>', "shāriʿ · street"), ("عـ", '<span class="r">عِ</span>لْم', "ʿilm · knowledge"),
                   ("ـعـ", 'نَ<span class="r">عَ</span>م', "naʿam · yes"), ("ـع", 'جامِ<span class="r">ع</span>', "jāmiʿ · mosque")]),
    ("ه", "hāʾ", [("ه", 'مِيا<span class="r">ه</span>', "miyāh · waters"), ("هـ", '<span class="r">هُ</span>وَ', "huwa · he"),
                  ("ـهـ", 'سَ<span class="r">هْ</span>ل', "sahl · easy"), ("ـه", 'وَجْ<span class="r">ه</span>', "wajh · face")]),
    ("ك", "kāf", [("ك", 'مُبارَ<span class="r">ك</span>', "mubārak · blessed"), ("كـ", '<span class="r">كِ</span>تاب', "kitāb · book"),
                  ("ـكـ", 'سُ<span class="r">كَّ</span>ر', "sukkar · sugar"), ("ـك", 'مَلِ<span class="r">ك</span>', "malik · king")]),
    ("ي", "yāʾ", [("ي", 'وادِ<span class="r">ي</span>', "wādī · valley"), ("يـ", '<span class="r">يَ</span>وْم', "yawm · day"),
                  ("ـيـ", 'بَ<span class="r">يْ</span>ت', "bayt · house"), ("ـي", 'عَرَبِ<span class="r">ي</span>', "ʿarabī · Arabic")]),
]
WHERE = ["ALONE", "START", "MIDDLE", "END"]
def grid(shapes, size=150):
    return ('<div class="opts" style="grid-template-columns:1fr 1fr 1fr 1fr;gap:16px;direction:rtl">'
            + "".join(f'<div class="opt" style="font-size:{size}px;padding:8px 0 14px"><span class="ar">{s}</span>'
                      f'<div style="font-family:KA;font-size:26px;font-weight:700;letter-spacing:.12em;color:{TEAL};direction:ltr">{w}</div></div>'
                      for s, w in zip(shapes, WHERE)) + '</div>')
def forms():
    S = ['<div class="k">LEARN TO READ ARABIC</div><div class="t">One letter.<br>Four shapes.</div>'
         + grid(["ع", "عـ", "ـعـ", "ـع"], 170) +
         '<div class="s">Most Arabic letters change shape depending on <b>where they sit</b> in a word. Learn these four and you’ll spot them everywhere.</div>'
         '<div class="swipe">SWIPE →</div>',
         '<div class="k">THE RULE</div><div class="t2">Alone, start,<br>middle, end</div>'
         '<div class="s">A letter <b>joins</b> the letters next to it, so it grows little tails. The core of the shape stays the same.</div>'
         f'<div class="card"><div class="ar" style="font-size:150px"><span class="ar" style="font-size:100px;white-space:nowrap">ب &nbsp;·&nbsp; بـ &nbsp;·&nbsp; ـبـ &nbsp;·&nbsp; ـب</span></div><div class="note">bāʾ keeps its one dot below in every shape</div></div>']
    for l, nm, ws in LETTERS:
        cards = "".join(f'<div class="card" style="flex-direction:row;justify-content:space-between;padding:10px 40px 16px;gap:20px">'
                        f'<div style="text-align:left"><div class="k" style="font-size:26px;color:{TEAL}">{w}</div><div class="note" style="font-size:36px">{tr}</div></div>'
                        f'<div class="ar" style="font-size:104px;line-height:1.45">{word}</div></div>' for w, (_, word, tr) in zip(WHERE, ws))
        S.append(f'<div class="k">{nm.upper()}</div>{grid([s for s, *_ in ws], 120)}{cards}')
    S.append('<div class="k">YOUR TURN</div><div class="t2">Which shape of <span class="ar">ه</span> is in this word?</div>'
             f'<div class="card"><div class="ar" style="font-size:200px">شَهْر</div><div class="note">shahr · month</div></div>'
             '<div class="s"><b>Alone, start, middle or end?</b> Comment it 👇 then swipe.</div>')
    S.append('<div class="k">THE ANSWER</div><div class="t2">The <span class="r">middle</span></div>'
             f'<div class="card"><div class="ar" style="font-size:200px">شَ<span class="r">هْ</span>ر</div><div class="note">{A("ش", "", 60)} joins it on one side, {A("ر", "", 60)} on the other</div></div>'
             '<div class="s">The middle ه looks the least like the letter alone. If you got this, you’re doing well.</div>')
    S.append('<div class="k">SAVE THIS 📌</div><div class="ask">Four shapes.<br>Same letter.</div>'
             f'<div class="ar" style="font-size:120px;letter-spacing:.06em">{A("ع · ه · ك · ي")}</div>'
             '<div class="s">Send it to someone learning to read Arabic 🤍 Which letter should we do next? 👇</div>')
    return page("light", "THE ALPHABET", "ه", S)

# ---------------------------------------------------------------- dhikr (dark)
def dhikr():
    one = lambda n, line, en, ws: (f'<div class="k">×{n}</div><div class="ar glow" style="font-size:150px;line-height:1.5">{line}</div>'
                                    f'<div class="t2" style="font-size:72px">{en}</div>{chips(ws, 90)}')
    LAST = "لا إِلٰهَ إِلَّا اللَّهُ وَحْدَهُ لا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلى كُلِّ شَيْءٍ قَدِيرٌ"
    S = ['<div class="k">AFTER EVERY SALAH</div><div class="t">Your dhikr,<br>word by word</div>'
         f'<div class="ar glow" style="font-size:84px;line-height:1.6">سُبْحانَ اللَّهِ · الْحَمْدُ لِلَّهِ<br>اللَّهُ أَكْبَرُ</div>'
         '<div class="s">Three short lines, <b>33 times each</b>, then one more to make 100. Here’s what you’re saying.</div><div class="swipe">SWIPE →</div>',
         one(33, "سُبْحانَ اللَّهِ", "Glory be to Allah", [("سُبْحانَ", "Glory be to"), ("اللَّهِ", "Allah")]),
         one(33, "الْحَمْدُ لِلَّهِ", "All praise is for Allah", [("الْحَمْدُ", "All praise"), ("لِلَّهِ", "is for Allah")]),
         one(33, "اللَّهُ أَكْبَرُ", "Allah is the Greatest", [("اللَّهُ", "Allah"), ("أَكْبَرُ", "is the Greatest")]),
         f'<div class="k">×1 · THE 100TH</div><div class="ar glow" style="font-size:72px;line-height:1.75">{LAST}</div>'
         '<div class="t2" style="font-size:52px">There is no god but Allah, alone, with no partner. His is the kingdom and His is the praise, and He has power over everything.</div>'
         + chips([("وَحْدَهُ", "alone"), ("لا شَرِيكَ لَهُ", "no partner"), ("الْمُلْكُ", "the kingdom"), ("قَدِيرٌ", "all-powerful")], 62),
         '<div class="k">WHY IT MATTERS</div><div class="t2">33 + 33 + 33 + 1<br>= <span class="g">100</span></div>'
         '<div class="card"><div class="note" style="color:#e9e2cf;font-size:44px">The Prophet, peace be upon him, said whoever says these after every prayer, <b>their sins are forgiven, even if they are like the foam of the sea.</b></div>'
         '<div class="note">Ṣaḥīḥ Muslim 597</div></div>'
         '<div class="note">Another narration has Allāhu akbar 34 times (Muslim 596). Both are from the Sunnah.</div>',
         '<div class="k">YOUR TURN</div><div class="t2">What does<br><span class="ar g">وَحْدَهُ</span><br>mean?</div>'
         f'<div class="s">Without swiping back. <b>Comment it</b> 👇</div>',
         '<div class="k">SAVE THIS 📌</div><div class="ask">Read it once,<br>then say it after<br>your next salah.</div>'
         '<div class="s">Send it to someone you pray with 🤍</div>']
    return page("dark", "YOUR SALAH", "س", S)

# ---------------------------------------------------------------- no "is" (light)
def nois():
    ex = lambda ar, gloss, en: (f'<div class="card"><div class="ar" style="font-size:120px">{ar}</div>'
                                f'<div class="note" style="font-size:38px">{gloss}</div><div class="rule" style="font-size:44px">{en}</div></div>')
    S = ['<div class="k">ARABIC GRAMMAR</div><div class="t">Arabic has<br>no word<br>for “is”</div>'
         f'<div class="ar" style="font-size:150px">{A("اللَّهُ أَكْبَرُ")}</div>'
         '<div class="s">You’ve been saying it all your life without noticing. <b>Swipe.</b></div><div class="swipe">SWIPE →</div>',
         '<div class="k">YOU SAY IT EVERY DAY</div>'
         + ex("اللَّهُ أَكْبَرُ", "Allah · Greatest", "Allah <span class=\"r\">(is)</span> the Greatest")
         + ex("الْحَمْدُ لِلَّهِ", "praise · for Allah", "All praise <span class=\"r\">(is)</span> for Allah")
         + '<div class="s">Two words each. The “is” is <b>understood</b>.</div>',
         '<div class="k">IT WORKS FOR EVERYTHING</div>'
         + ex("أَنا طالِبٌ", "I · a student", "I <span class=\"r\">(am)</span> a student")
         + ex("الْبَيْتُ كَبِيرٌ", "the house · big", "The house <span class=\"r\">(is)</span> big"),
         '<div class="k">BUT WATCH “THE”</div><div class="t2">One little <span class="ar r">ال</span><br>changes everything</div>'
         + ex('الْبَيْتُ كَبِيرٌ', "<span class=\"r\">the</span> house · big", "The house is big · a sentence")
         + ex('الْبَيْتُ <span class="r">الْ</span>كَبِيرُ', "<span class=\"r\">the</span> house · <span class=\"r\">the</span> big", "the big house · not a sentence"),
         '<div class="k">YOUR TURN</div><div class="t2">“The book is new”</div><div class="opts" style="grid-template-columns:1fr">'
         + "".join(f'<div class="opt" style="font-size:96px;padding:10px 0 18px"><b>{i}</b><span class="ar">{w}</span></div>'
                   for i, w in enumerate(["كِتابٌ جَدِيدٌ", "الْكِتابُ جَدِيدٌ", "الْكِتابُ الْجَدِيدُ"], 1))
         + '</div><div class="s">Comment <b>1, 2 or 3</b> 👇 then swipe.</div>',
         '<div class="k">THE ANSWER</div><div class="t2"><span class="r">2</span> · <span class="ar">الْكِتابُ جَدِيدٌ</span></div>'
         '<div class="card"><div class="rule" style="font-size:44px">1 = a new book<br>2 = the book <span class="r">is</span> new ✓<br>3 = the new book</div>'
         '<div class="note">“the” on the first word, none on the second: that makes it a sentence.</div></div>'
         '<div class="s">Did you get it? 👇</div>',
         '<div class="k">SAVE THIS 📌</div><div class="ask">No “is”.<br>No problem.</div>'
         f'<div class="ar" style="font-size:120px">{A("اللَّهُ أَكْبَرُ")}</div>'
         '<div class="s">Send it to your Arabic study buddy 🤍</div>']
    return page("light", "ARABIC GRAMMAR", "ل", S)

# ---------------------------------------------------------------- forget (light; the one post that points to the site)
def forget():
    curve = ('<svg viewBox="0 0 800 380" style="width:100%;height:auto"><line x1="60" y1="330" x2="780" y2="330" stroke="#5C6B6E" stroke-width="3"/>'
             '<line x1="60" y1="20" x2="60" y2="330" stroke="#5C6B6E" stroke-width="3"/>'
             '<path d="M60 40 C 120 230, 220 280, 780 300" fill="none" stroke="#B4322A" stroke-width="9" stroke-linecap="round"/>'
             '<text x="70" y="370" font-family="KA" font-size="26" fill="#5C6B6E">learned</text><text x="600" y="370" font-family="KA" font-size="26" fill="#5C6B6E">a week later</text></svg>')
    spaced = ('<svg viewBox="0 0 800 380" style="width:100%;height:auto"><line x1="60" y1="330" x2="780" y2="330" stroke="#5C6B6E" stroke-width="3"/>'
              '<line x1="60" y1="20" x2="60" y2="330" stroke="#5C6B6E" stroke-width="3"/>'
              '<path d="M60 40 C 90 140, 120 170, 150 180 L150 40 C 200 120, 250 140, 300 150 L300 40 C 380 90, 460 110, 540 115 L540 40 C 640 70, 720 80, 780 85" '
              'fill="none" stroke="#2E7263" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
              + "".join(f'<circle cx="{x}" cy="40" r="13" fill="#E9B949"/>' for x in (150, 300, 540)) +
              '<text x="120" y="370" font-family="KA" font-size="26" fill="#5C6B6E">1 day</text><text x="270" y="370" font-family="KA" font-size="26" fill="#5C6B6E">3 days</text>'
              '<text x="500" y="370" font-family="KA" font-size="26" fill="#5C6B6E">a week</text></svg>')
    S = ['<div class="k">LEARNING ARABIC?</div><div class="t">Why you forget<br>the words<br>you learn</div>'
         '<div class="s">It’s not you. It’s how memory works. And there’s a fix that’s been known for <b>over 100 years.</b></div><div class="swipe">SWIPE →</div>',
         f'<div class="k">THE FORGETTING CURVE</div><div class="card">{curve}</div>'
         '<div class="s">In 1885, Hermann Ebbinghaus tested his own memory and found <b>most of a new list was gone within a day</b> unless he went over it again.</div>',
         '<div class="k">FIX 1 · TEST YOURSELF</div><div class="t2">Don’t re-read.<br>Recall.</div>'
         '<div class="s">Students who <b>tested themselves</b> remembered far more a week later than students who read the same text again.</div>'
         '<div class="note">Roediger &amp; Karpicke, 2006 · “the testing effect”</div>',
         f'<div class="k">FIX 2 · SPACE IT OUT</div><div class="card">{spaced}</div>'
         '<div class="s">Review each word <b>just before you’d forget it</b>, with longer gaps each time. Every review pushes the curve back up.</div>',
         '<div class="k">THE CATCH</div><div class="t2">Nobody can track<br>when every word<br>is due</div>'
         '<div class="s">Hundreds of words, each on its own timetable. That’s where most people give up.</div>',
         '<div class="k">WHY WE BUILT RAFIQ</div><div class="t2">It does the<br>tracking for you</div>'
         '<div class="s">Every word you learn comes back <b>right before you’d forget it</b>, as a quick test, not a re-read. A few minutes a day.</div>'
         f'<div class="ar" style="font-size:150px">{A("رَفِيق")}</div>',
         '<div class="k">TRY IT FREE</div><div class="ask">Stop forgetting<br>the Arabic<br>you learn.</div>'
         '<div class="s"><b>Free for a week, no card.</b><br>Link in bio 🔗</div>']
    return page("light", "HOW MEMORY WORKS", "ذ", S)

# ---------------------------------------------------------------- ikhlas (dark)
IKHLAS = [("قُلْ هُوَ اللَّهُ أَحَدٌ", "Say: He is Allah, One.", [("قُلْ", "Say"), ("هُوَ", "He is"), ("اللَّهُ", "Allah"), ("أَحَدٌ", "One")]),
          ("اللَّهُ الصَّمَدُ", "Allah, the Eternal Refuge.", [("اللَّهُ", "Allah"), ("الصَّمَدُ", "the One everyone turns to")]),
          ("لَمْ يَلِدْ وَلَمْ يُولَدْ", "He did not beget, nor was He born.", [("لَمْ يَلِدْ", "He did not beget"), ("وَلَمْ يُولَدْ", "nor was He born")]),
          ("وَلَمْ يَكُنْ لَهُ كُفُوًا أَحَدٌ", "And there is none equal to Him.", [("وَلَمْ يَكُنْ", "and there is not"), ("لَهُ", "to Him"), ("كُفُوًا", "an equal"), ("أَحَدٌ", "anyone")])]
def ikhlas():
    S = ['<div class="k">AL-IKHLĀṢ · 112</div><div class="t">The sūrah you<br>say most,<br>word by word</div>'
         f'<div class="ar glow" style="font-size:100px;line-height:1.6">قُلْ هُوَ اللَّهُ أَحَدٌ</div>'
         '<div class="s">Four short āyāt. Here’s what each word means.</div><div class="swipe">SWIPE →</div>']
    for k, (ar, en, ws) in enumerate(IKHLAS, 1):
        S.append(f'<div class="k">ĀYAH {k}</div><div class="ar glow" style="font-size:{130 if len(ar) < 22 else 104}px;line-height:1.5">{ar}</div>'
                 f'<div class="t2" style="font-size:66px">{en}</div>{chips(ws, 76 if len(ws) > 2 else 90)}')
    S.append('<div class="k">DID YOU NOTICE?</div><div class="t2">It opens and closes<br>with <span class="g">أَحَدٌ</span></div>'
             f'<div class="card"><div class="ar glow" style="font-size:68px;line-height:1.7;white-space:nowrap">قُلْ هُوَ اللَّهُ <span class="r">أَحَدٌ</span> … كُفُوًا <span class="r">أَحَدٌ</span></div>'
             '<div class="note" style="color:#e9e2cf">“One” at the start, “anyone” at the end: He is One, and no one is like Him.</div></div>'
             '<div class="note">The Prophet, peace be upon him, said it is equal to a third of the Qur’an (al-Bukhārī 5013).</div>')
    S.append('<div class="k">SAVE THIS 📌</div><div class="ask">Think of the meaning<br>next time<br>you recite it.</div>'
             '<div class="s">Which sūrah should we do next, <b>word by word</b>? Comment it 👇</div>')
    return page("dark", "THE QUR’AN", "ق", S)

# ---------------------------------------------------------------- salawat (dark, Friday)
def salawat():
    LINE = "اللَّهُمَّ صَلِّ عَلى مُحَمَّدٍ وَعَلى آلِ مُحَمَّدٍ"
    S = ['<div class="k">JUMUʿAH MUBĀRAK</div><div class="t">Send ṣalawāt<br>this Friday</div>'
         f'<div class="ar glow" style="font-size:92px;line-height:1.7">{LINE}</div>'
         '<div class="s">You say it in every salah. Here it is, <b>word by word.</b></div><div class="swipe">SWIPE →</div>',
         '<div class="k">WORD BY WORD</div>' + chips([("اللَّهُمَّ", "O Allah"), ("صَلِّ", "send blessings"), ("عَلى", "upon"), ("مُحَمَّدٍ", "Muhammad")], 84),
         '<div class="k">AND THEN</div>' + chips([("وَعَلى", "and upon"), ("آلِ", "the family of"), ("مُحَمَّدٍ", "Muhammad")], 90)
         + '<div class="t2" style="font-size:64px">O Allah, send blessings upon Muhammad and upon the family of Muhammad.</div>',
         '<div class="k">WHY FRIDAY?</div><div class="card"><div class="note" style="color:#e9e2cf;font-size:46px">“Send a lot of ṣalawāt upon me on Friday, '
         'for your ṣalawāt are shown to me.”</div><div class="note">Abū Dāwūd 1047</div></div>'
         '<div class="card"><div class="note" style="color:#e9e2cf;font-size:46px">Whoever sends <b>one</b>, Allah sends <b class="g">ten</b> upon them.</div>'
         '<div class="note">Ṣaḥīḥ Muslim 408</div></div>',
         '<div class="k">YOUR TURN</div><div class="t2">What does<br><span class="ar g">آلِ</span><br>mean?</div>'
         '<div class="s">No swiping back. <b>Comment it</b> 👇</div>',
         '<div class="k">SEND THIS 🤍</div><div class="ask">to someone who’ll<br>say it with you today</div>'
         f'<div class="ar glow" style="font-size:84px">صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ</div>'
         '<div class="s">How many will you send this Friday? 👇</div>']
    return page("dark", "JUMUʿAH", "ص", S)

SETS = {"forms": forms, "dhikr": dhikr, "nois": nois, "forget": forget, "ikhlas": ikhlas, "salawat": salawat}
if __name__ == "__main__":
    for name in (sys.argv[1:] or SETS):
        B.render(name, SETS[name]())
