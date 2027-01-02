#!/usr/bin/env python3
""""Understand Your Salah", the 30-day Ramadan workbook (owner, 30 Dec 2026): A5 pages from content.py and the app's salah-data.js.
The cover, the front pages (how it works, Get Rafiq, the first quiz, the 30 days), Days 1-30, the quiz again, a certificate, two reference pages, answers, what next.

  python3 -m pip install segno && python3 book/build.py      ->  book/out/understand-your-salah.pdf  (sample: trim size, no bleed)
"""
import json, os, re, subprocess, unicodedata, segno
from door import door, wall
from content import A, DAYS, REVIEWS, QUIZ, PLAN, MAP, PIECES
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
SITE = "https://rafiq-arabic.com"
GET = SITE + "/ramadan.html"                                       # create an account: Rafiq free until Eid
DAY_URL = SITE + "/ramadan.html?day={}"                            # that day's line (ramadan.html). Printed: never change these addresses
PARTS = {p["id"]: p for p in json.loads(subprocess.check_output(["node", "-e",
    'eval(require("fs").readFileSync("salah-data.js","utf8").replace("const SALAH","global.SALAH"));console.log(JSON.stringify(SALAH.parts))'], cwd=ROOT))}
qr = lambda u: segno.make(u, error="m", micro=False).svg_inline(border=0, dark="#17262B", omitsize=True)
LOGO = '<span class="logo"><i>ر</i><em></em></span>'
pages = []
def page(html, cls="", foot=True):
    n = len(pages)
    pages.append(f'<section class="pg {cls} {"L" if n % 2 == 0 else "R"}">{html}' + (f'<div class="ft"><span>30-day Ramadan challenge</span><b>{n}</b></div>' if foot and n else "") + "</section>")

# ---- cover
page(f'''{door()}<div class="cb">{LOGO}<span>Rafiq Arabic</span></div>
<div class="c30"><b>30</b><div>Day<br>Ramadan<br>Challenge</div></div>
<h1>Understand<br>Your Salah</h1>
<div class="cl" dir="rtl"><div><b lang="ar">سُبْحانَ</b><span dir="ltr">glory be to</span></div><div><b lang="ar">رَبِّيَ</b><span dir="ltr">my Lord</span></div><div><b lang="ar">الْأَعْلى</b><span dir="ltr">the Most High</span></div></div>
<p class="cs">One line a day. 10 minutes a day.</p><p class="inc">Comes with Rafiq, free until Eid 2027</p><p class="cf">Open the door to your deen</p>''', "cover", False)
# ---- 1: this book belongs to
page(f'''<div class="mid"><div class="bis" lang="ar">بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ</div><p class="soft">In the name of Allah, the Most Gracious, the Most Merciful</p>
<div class="own"><label>This book belongs to</label><div class="ln"></div><label>I started my 30-day challenge on</label><div class="ln"></div><label>I want to understand my salah because</label><div class="ln"></div><div class="ln"></div><div class="ln"></div></div></div>''')
# ---- 2: how it works
page(f'''<div class="k">The 30-day Ramadan challenge</div><h2>You already know the words.<br><i>Now learn what they mean.</i></h2>
<p>You say the same lines in every prayer. This book takes them one at a time, starting with the ones you say most, until you understand the whole salah.</p>
<div class="big3"><div><b>30</b><span>days, one line<br>most days</span></div><div><b>10</b><span>minutes<br>a day</span></div><div><b>0</b><span>grammar books<br>needed</span></div></div>
<h3>Every day has two pages</h3>
<ol class="steps"><li><b>Learn it.</b> Read the line, then what each word means.</li><li><b>Hear it.</b> Scan the code and listen in Rafiq.</li><li><b>Write it.</b> Trace the words, then write them yourself.</li>
<li><b>Bring it back.</b> Remember words from the days before.</li><li><b>Pray it.</b> Take one small thing into your salah.</li></ol>
<div class="tip"><b>Can&rsquo;t read Arabic yet?</b> You can still use this book. The sound of each line is written in English letters, and you can hear every line in Rafiq.</div>
<div class="tip"><b>Missed a day?</b> Carry on from where you stopped. The book works in any month.</div>
<p class="fine">Some lines have more than one authentic wording. If yours is different, keep praying the way you were taught.</p>''')
# ---- 3: get Rafiq
page(f'''<div class="k">Before Day 1</div><h2>Get Rafiq,<br><i>so you can hear every line</i></h2>
<p>Rafiq is the Arabic app that goes with this book. You&rsquo;ll hear each line said clearly, practise the words and see how much of your salah you understand.</p>
<div class="get"><div class="qr">{qr(GET)}</div><div><div class="gk">Scan to get Rafiq free until Eid</div><p>It comes with this book. No card needed.</p><p class="or">or type</p><div class="url">rafiq-arabic.com/ramadan</div></div></div>
<h3>Set it up in two minutes</h3>
<ol class="steps two"><li><b>Scan the code</b> with your phone&rsquo;s camera.</li><li><b>Create your free account</b> on the page that opens.</li><li><b>Add Rafiq to your phone</b> (below).</li><li><b>Stay signed in,</b> so each day&rsquo;s code opens straight away.</li></ol>
<div class="ways"><div><h4>iPhone or iPad</h4><p>Get <b>Rafiq Arabic</b> from the App Store, then sign in with the same account.</p></div>
<div><h4>Android</h4><p>Open the site in Chrome, tap the menu <b>&#8942;</b>, then <b>Add to Home screen</b>.</p></div>
<div><h4>Computer</h4><p>Go to <b>rafiq-arabic.com</b> and sign in with the same account.</p></div></div>
<div class="tip"><b>Everything in Rafiq is free until Eid</b> (10 March 2027), however early you start. After that, choose a plan if you want to carry on. This book works on its own too.</div>''')
# ---- 4: the first quiz
page('<div class="k">Before you begin</div><h2>What do you understand <i>today?</i></h2><p>Write what each line means. Leave it blank if you don&rsquo;t know. You&rsquo;ll do this again on Day 30.</p><div class="qz">'
     + "".join(f'<div><b>{i}</b><span lang="ar" dir="rtl">{a}</span><i></i></div>' for i, (a, _) in enumerate(QUIZ, 1))
     + '</div><div class="score"><span>Today I understood</span><b></b><span>out of 8</span></div>')
# ---- 5: the 30 days
d = 0; H = ""
for w, t, ds in PLAN:
    H += f'<div class="wk"><h4><b>{w}</b> {t}</h4><div>'
    for x in ds: d += 1; H += f'<span class="{"rv" if x in ("Review", "Pray it all") else ""}"><em>{d}</em>{x}</span>'
    H += "</div></div>"
assert d == 30
page(f'<div class="k">The 30-day Ramadan challenge</div><h2>Tick off each day <i>as you finish it</i></h2>{H}'
     '<div class="goal"><div><b>45%</b><span>after Day 7</span></div><div><b>75%</b><span>after Day 15</span></div><div><b>100%</b><span>after Day 24</span></div></div>'
     '<p class="fine">How much of what you say in a four-rak&lsquo;ah prayer you&rsquo;ll have learnt, by Rafiq&rsquo;s count of 425 words. It doesn&rsquo;t include the surah after Al-Fatiha.</p>')
# ---- the days: learn (left), do (right); a review ends each week
TIMES = {"takbir": 22, "opening": 1, "refuge": 1, "fatiha1": 4, "fatiha2": 4, "ruku": 12, "rising": 4, "sujud": (24, 4), "tashahhud": 2, "salawat": 1, "taslim": 2}   # salah.js, REPS
said = lambda p, i: TIMES[p][i] if isinstance(TIMES[p], tuple) else TIMES[p]
ALL = sum(said(p, i) * len(l["words"]) for p in TIMES for i, l in enumerate(PARTS[p]["lines"]))
NF = lambda s: unicodedata.normalize("NFC", s)                       # the same marks in the same order, however they were typed
SKEL = lambda s: re.sub("[\u064b-\u065f\u0670\u0640]", "", s)
SHARE, got = {}, 0
for D in DAYS:
    D["lines"] = D.get("lines") or [(D["part"], D["line"])]; D["say"] = D["say"] if isinstance(D["say"], list) else [D["say"]]
    got += sum(said(p, i) * len(PARTS[p]["lines"][i]["words"]) for p, i in D["lines"] if p in TIMES)
    SHARE[D["n"]] = round(100 * got / ALL)
    # every word to match has been taught by then (Day 1 also teaches "big"), and every word brought back was taught on the days it names
    txt = lambda E: " ".join(SKEL(w["ar"]) for p, i in E.get("lines") or [(E["part"], E["line"])] for w in PARTS[p]["lines"][i]["words"])
    for w, _ in D["match"]: assert any(SKEL(w) in txt(E) for E in DAYS if E["n"] <= D["n"]) or w == "كَبِير", (D["n"], w)
    if D["recall"]:
        days = [int(x) for x in re.findall(r"\d+", D["recall"][0])]
        for w, _ in D["recall"][1]: assert any(SKEL(w) in txt(E) for E in DAYS if E["n"] in days), (D["n"], w)
# every phrase typed in content.py is exactly the app's text, marks and all
TXT = [NF(" ".join(w["ar"] for w in l["words"])) for p in PARTS.values() for l in p["lines"]]
for t in [D["trace"] for D in DAYS if "trace" in D] + [a for a, _ in QUIZ] + [a for _, a in MAP] + [a for R in REVIEWS if R["n"] > 7 for a, _ in R["lines"]] + [a.replace("______", w) for R in REVIEWS for a, _, w in R["gaps"]]:
    if not any(NF(t) in x for x in TXT): print("NOT THE APP'S TEXT:", t)
assert ALL == 425 and [SHARE[n] for n in (1, 2, 3, 4, 5, 6, 14, 23)] == [10, 19, 36, 39, 42, 45, 75, 100]
for n, m in ((7, 6), (15, 14), (24, 23)): SHARE[n] = SHARE[m]
def bar(n):
    if n > 24: return f'<div class="bar"><div><i style="width:{20 * (n - 24)}%"></i></div><span>Surah <b>{n - 24}</b> of 5</span></div>'
    return f'<div class="bar"><div><i style="width:{SHARE[n]}%"></i></div><span><b>{SHARE[n]}%</b> of your prayer&rsquo;s words learnt</span></div>'
salah5 = '<div class="five">' + "".join(f"<span><i></i>{p}</span>" for p in ("Fajr", "Dhuhr", "Asr", "Maghrib", "Isha")) + "</div>"
head = lambda n, t, u: f'<div class="dh"><div class="dn"><small>Day</small>{n}</div><div><h2>{t}</h2><p>{u}</p></div></div>'
hear = lambda n, b="Hear it", t="Scan to listen<br>in Rafiq": f'<div class="hear"><div class="qr">{qr(DAY_URL.format(n))}</div><span><b>{b}</b>{t}</span></div>'
n_surah = lambda D: D["n"] > 24                                       # the surahs' word boxes use the exercise's wording (hearts, not chests)
def learn(D):
    D["en"] = {NF(k): v for k, v in D["match"]} if n_surah(D) else {}; n = D["n"]; L = [PARTS[p]["lines"][i] for p, i in D["lines"]]; W = [w for l in L for w in l["words"]]
    if "words" in D: W = [next(w for w in W if NF(w["ar"]) == NF(x)) for x in D["words"]]
    if len(L) == 1:
        k = len(SKEL(L[0]["ar"])); size = (" s" if k > 40 else " m" if k > 24 else "") + (" e" if len(L[0]["en"]) > 45 else "")
        line = f'<div class="line{size}"><div class="ar" lang="ar" dir="rtl">{L[0]["ar"]}</div><div class="tr">{D["say"][0]}</div><div class="en">{L[0]["en"].rstrip(",")}</div></div>'
    else: line = f'<div class="line many{" v" if len(L) > 2 else ""}">' + "".join(f'<div><div class="ar" lang="ar" dir="rtl">{l["ar"]}</div><div class="te"><div class="tr">{t}</div><div class="en">{l["en"]}</div></div></div>' for l, t in zip(L, D["say"])) + "</div>"
    page(f'''{head(n, D["name"], D["when"])}{line}
<h3>{"Words to know" if "words" in D else "Word by word"}</h3><div class="ww{" g4" if len(W) > 5 else ""}" dir="rtl">{"".join(f'<div><b lang="ar">{w["ar"]}</b><span dir="ltr">{D.get("en", {}).get(NF(w["ar"])) or re.sub(r" [(].*[)]$", "", w["en"]).strip("()")}</span></div>' for w in W)}</div>
<div class="note"><h3>{D["look"]}</h3><p>{D["note"]}</p></div>
{'<div class="aloud"><b>Say it out loud five times</b><span>' + "<i></i>" * 5 + "</span></div>" if n not in (14, 18, 19, 20, 21, 26, 27) else ""}
<div class="base"><div class="cnt"><b>{D["times"]}</b><span>{D["times_note"]}</span></div>{hear(n)}</div>''', "day" + (" tight" if len(L) > 1 or len(W) > 5 else ""))
def do(D):
    n = D["n"]; m = D["match"]; en = [m[i][1] for i in ((1, 2, 0) if n % 2 else (2, 0, 1))]; L = PARTS[D["lines"][0][0]]["lines"][D["lines"][0][1]]; t = D.get("trace") or L["ar"]
    rec = ""
    if D["recall"]: rec = f'<h3>Bring it back <small>{D["recall"][0]} what does it mean?</small></h3><div class="rc">' + "".join(f'<div><b lang="ar" dir="rtl">{a}</b><i></i></div>' for a, _ in D["recall"][1]) + "</div>"
    page(f'''<h3 class="first">Trace it</h3><div class="trace {"long" if len(t) > 28 else ""}" lang="ar" dir="rtl"><span>{t}</span>{f"<span>{t}</span>" if len(t) < 18 else ""}</div>
<h3>Now write it yourself <small>right to left</small></h3><div class="wl"></div><div class="wl"></div>
<h3>Draw a line to the meaning</h3><div class="mt"><div>{"".join(f"<span>{x}<i></i></span>" for x in en)}</div><div dir="rtl">{"".join(f'<span lang="ar">{a}<i></i></span>' for a, _ in m)}</div></div>{rec}
<div class="tn"><h4>Take it into your salah</h4><p>{D["tonight"]}</p></div>
<h3>I thought about it in</h3>{salah5}<div class="rf"><label>One thing I noticed</label><div class="ln"></div><div class="ln"></div></div>{bar(n)}''', "do")
def review(R):
    if R["n"] == 7: R["lines"] = [(PARTS[p]["lines"][i]["ar"], PARTS[p]["lines"][i]["en"]) for _, p, i in R["lines"]]
    ends = '''<div class="note"><h3>Three small endings you now know</h3><div class="ends"><div><b lang="ar" dir="rtl">ـي</b><span>my, me</span></div><div><b lang="ar" dir="rtl">ـنا</b><span>our</span></div><div><b lang="ar" dir="rtl">ـهُ</b><span>him</span></div></div>
<p>You&rsquo;ll see these all through your salah and the Qur&rsquo;an.</p></div>''' if R.get("ends") else f'<div class="base one">{hear(R["n"], "Hear them all", "Scan to listen<br>and check yourself")}</div>'
    page(f'''{head(R["n"], R["name"], "Cover the days before. What does each line mean?")}
<div class="qz rvw">{"".join(f'<div><b>{i}</b><span lang="ar" dir="rtl">{a}</span><i></i></div>' for i, (a, _) in enumerate(R["lines"], 1))}</div>{ends}''', "day")
    g = R["gaps"]
    page(f'''<h3 class="first">Fill in the missing word</h3><div class="gp">{"".join(f'<div><span lang="ar" dir="rtl">{a.replace("______", "<u></u>")}</span><small>{t}</small></div>' for a, t, _ in g)}</div>
<div class="bank" dir="rtl" lang="ar">{"".join(f"<span>{g[i][2]}</span>" for i in (2, 0, 3, 1))}</div>
<h3>{R["ask"]}</h3><div class="ln"></div><div class="ln"></div><div class="ln"></div><div class="ln"></div>
<div class="score"><span>This week I got</span><b></b><span>out of {len(R["lines"]) + len(g)}</span></div>
<div class="tn"><h4>Take it into your salah</h4><p>{R["tonight"]}</p></div>{bar(R["n"])}''', "do")
BY = {D["n"]: D for D in DAYS}; REV = {R["n"]: R for R in REVIEWS}
for n in range(1, 30):
    if n in REV: review(REV[n])
    else: learn(BY[n]); do(BY[n])
# ---- day 30: pray it all
page(f'''{head(30, "Pray it all", "Read down the whole prayer. Tick every line you understand.")}
<div class="map">{"".join(f'<div><small>{w}</small><span lang="ar" dir="rtl">{a}</span><i></i></div>' for w, a in MAP)}</div>
<div class="base one">{hear(30, "Pray along", "Scan to follow the whole<br>prayer, line by line")}</div>''', "day")
page(f'''<h3 class="first">Now pray, and take your time</h3><p>Choose one prayer today. Give yourself a few extra minutes. Then come back to this page.</p>
<h3>Which line meant the most to you?</h3><div class="ln"></div><div class="ln"></div><div class="ln"></div>
<h3>How is your salah different from 30 days ago?</h3><div class="ln"></div><div class="ln"></div><div class="ln"></div><div class="ln"></div>
<h3>One thing I&rsquo;ll keep doing after Ramadan</h3><div class="ln"></div><div class="ln"></div>
<div class="tn"><h4>Teach one line to someone</h4><p>A child, a parent or a friend. Tell them one line of the prayer and what it means.</p></div>''', "do")
# ---- the same quiz again, and the certificate
page('<div class="k">Day 30</div><h2>What do you understand <i>now?</i></h2><p>The same eight lines as before Day 1. Don&rsquo;t look back until you&rsquo;ve finished.</p><div class="qz">'
     + "".join(f'<div><b>{i}</b><span lang="ar" dir="rtl">{a}</span><i></i></div>' for i, (a, _) in enumerate(QUIZ, 1))
     + '</div><div class="score"><span>Before</span><b></b><span>Now</span><b></b><span>out of 8</span></div>')
page(f'''<div class="ct">{LOGO}<div class="k">The 30-day Ramadan challenge</div><h2>I understand<br>my salah</h2><p>This is to say that</p><div class="ln"></div>
<p>finished all 30 days and learnt the meaning<br>of every word of the prayer</p><div class="al" lang="ar" dir="rtl">الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ</div><div class="two"><div><div class="ln"></div><small>Date</small></div><div><div class="ln"></div><small>Signed by someone proud of you</small></div></div></div>''', "cert", False)
# ---- the 20 words said most (salah.js, "common"), and the small pieces
bare = lambda s: re.sub("([\u064b-\u0650\u0652])\u0651", "\u0651\\1", s)
F, FW = {}, {}
for p in TIMES:
    for i, l in enumerate(PARTS[p]["lines"]):
        for w in l["words"]: k = bare(w["ar"]); F[k] = F.get(k, 0) + said(p, i); FW.setdefault(k, w)
top = sorted((k for k in F if FW[k].get("root")), key=lambda k: -F[k])[:20]; pct = round(100 * sum(F[k] for k in top) / ALL)
page(f'<div class="k">Keep these</div><h2>The 20 words <i>you say most</i></h2><p>These alone are about {pct}% of what you say in a four-rak&lsquo;ah prayer. The number is how many times you say each one.</p><div class="top20">'
     + "".join(f'<div><b lang="ar" dir="rtl">{FW[k]["ar"]}</b><span>{FW[k]["en"].replace("(", "").replace(")", "")}</span><em>{F[k]}</em></div>' for k in top) + "</div>")
page('<div class="k">Keep these</div><h2>Small pieces, <i>big difference</i></h2><p>These join on to words all through the Qur&rsquo;an. Spot one and you&rsquo;re already halfway to the meaning.</p><div class="pcs">'
     + "".join(f'<div><b lang="ar" dir="rtl">{a}</b><span>{b}</span><i lang="ar" dir="rtl">{c}</i><span>{d}</span><small>Day {n}</small></div>' for a, b, c, d, n in PIECES) + "</div>")
# ---- answers
def answers(t, days, extra=""):
    H = ""
    for n in days:
        if n in REV:
            R = REV[n]; H += f'<div><h4>Day {n}: the lines</h4><p>' + " &middot; ".join(f"<b>{i}</b> {e.rstrip(',.')}" for i, (_, e) in enumerate(R["lines"], 1)) + f'</p></div><div><h4>Day {n}: the missing words</h4><p>' + " &middot; ".join(f"{A(w)} {t2}" for _, t2, w in R["gaps"]) + "</p></div>"
        else: D = BY[n]; H += f'<div><h4>Day {n}</h4><p>' + " &middot; ".join(f"{A(a)} {b}" for a, b in D["match"] + (D["recall"][1] if D["recall"] else [])) + "</p></div>"
    page(f'<div class="k">Answers</div><h2>{t}</h2><div class="ans">{H}{extra}</div>')
answers("Week 1", range(1, 8)); answers("Week 2", range(8, 16)); answers("Week 3", range(16, 25))
answers("Week 4", range(25, 30), '<div><h4>The quiz before Day 1 and on Day 30</h4><p>' + "<br>".join(f"<b>{i}</b> {e}" for i, (_, e) in enumerate(QUIZ, 1)) + "</p></div>")
# ---- what next
page(f'''<div class="k">After Ramadan</div><h2>You know your salah.<br><i>Now keep going.</i></h2>
<p>The words in this book are all through the Qur&rsquo;an. Keep them, and add a few more each day.</p>
<ol class="steps"><li><b>Keep one line a day.</b> Choose one line of your salah each morning and think about it in all five prayers.</li><li><b>Review your words in Rafiq.</b> They come back just as you&rsquo;re about to forget them.</li>
<li><b>Learn more short surahs.</b> Five more are waiting in Your salah.</li><li><b>Start speaking and reading.</b> The course goes from the first letter to real conversations.</li></ol>
<div class="get"><div class="qr">{qr(GET)}</div><div><div class="gk">Carry on with Rafiq</div><p>Free until Eid 2027 with this book. After that, choose a plan if you want to keep learning. Your progress is saved either way.</p><p class="or">or type</p><div class="url">rafiq-arabic.com/ramadan</div></div></div>
<div class="tip"><b>Did this book help?</b> Tell one person about it, and leave a review where you bought it. It helps someone else understand their salah.</div>
<p class="imp">&copy; 2027 Rafiq Arabic. All rights reserved. Please don&rsquo;t copy or share these pages.<br>Qur&rsquo;an text: Tanzil Project (tanzil.net), Creative Commons Attribution 3.0. The English gives the meaning only and doesn&rsquo;t replace the Arabic.</p>''', "tail")

face = lambda fam, f, w=400, st="normal": f'@font-face{{font-family:"{fam}";src:url("file://{HERE}/fonts/{f}");font-weight:{w};font-style:{st}}}'
css = "".join([face("F", "bricolage-grotesque-latin-600-normal.woff2", 600), face("F", "bricolage-grotesque-latin-800-normal.woff2", 700), face("K", "karla-latin-400-normal.woff2"), face("K", "karla-latin-500-normal.woff2", 500), face("K", "karla-latin-700-normal.woff2", 700), face("S", "instrument-serif-latin-400-normal.woff2"),
    face("S", "instrument-serif-latin-400-italic.woff2", 400, "italic"), face("N", "noto-naskh-arabic-arabic-500-normal.woff2", 500), face("N", "noto-naskh-arabic-arabic-700-normal.woff2", 700), face("P", "ibm-plex-sans-arabic-arabic-700-normal.woff2", 700)]) + open(os.path.join(HERE, "book.css")).read()
doc = lambda body, extra="": f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Understand Your Salah</title><style>{css}{extra}</style>{body}</html>'
# ---- for the printer (Amazon KDP, A5, standard colour on white): the inside without the cover, and the cover in one piece (back, spine, front)
BLEED, SPINE = 3.2, round((len(pages) - 1) * 0.002252 * 25.4, 2)     # KDP: 0.125 in all round; 0.002252 in a page. No words on the spine under 80 pages
CW, CH = round(2 * 148 + SPINE + 2 * BLEED, 2), 210 + 2 * BLEED
mini = lambda n: f'<div class="mini">{pages[n]}</div>'
back = f"""<section class="bk">{wall()}<h2>You say it every day.<br><i>Do you know what it means?</i></h2>
<p>Most of us learnt the words of the prayer long before we learnt their meaning. In 30 days, one line at a time, you&rsquo;ll understand everything you say, from the first Allahu akbar to the salam.</p>
<div class="minis">{mini(10)}{mini(11)}</div>
<ul><li>Every word explained, in plain English</li><li>Trace it, write it and bring it back</li><li>For adults and children</li><li>No Arabic needed: every line is written in English letters too</li></ul>
<div class="bf"><div>{LOGO}<p><b>Comes with Rafiq,<br>free until Eid 2027</b>Scan the codes inside to<br>hear every line.</p></div><div class="bar13"></div></div></section>"""
cover = f'<div class="wrap">{back}<div class="fr">{pages[0]}</div></div>'
# Amazon's: no limited-time offer (its rules for listings), and no white box (it prints its own around the barcode, not quite where ours is)
amazon = cover
for a, b in (('Comes with Rafiq, free until Eid 2027', 'Hear every line in the Rafiq app'), ('Comes with Rafiq,<br>free until Eid 2027', 'Hear every line<br>in the Rafiq app'), ('Scan the codes inside to<br>hear every line.', 'Scan the codes inside<br>to listen.'), ('<div class="bar13"></div>', '')):
    assert a in amazon, a; amazon = amazon.replace(a, b)
COVER_CSS = f"""@page{{size:{CW}mm {CH}mm;margin:0}}.wrap{{position:relative;width:{CW}mm;height:{CH}mm;overflow:hidden;background:#0F2B29}}.fr,.bk{{position:absolute;top:{BLEED}mm;width:148mm;height:210mm}}.bk{{left:{BLEED}mm}}.fr{{left:{round(BLEED + 148 + SPINE, 2)}mm}}
.wrap .pg.cover{{overflow:visible;box-shadow:none;page-break-after:auto}}.door{{overflow:visible}}"""
JOBS = []
for name, html, w, h in (("understand-your-salah", doc("".join(pages)), 148, 210), ("print-inside", doc("".join(pages[1:])), 148, 210), ("print-cover", doc(cover, COVER_CSS), CW, CH), ("print-cover-amazon", doc(amazon, COVER_CSS), CW, CH)):
    open(f"{OUT}/{name}.html", "w").write(html); JOBS.append([name, w, h])
JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();await Promise.all(%s.map(async([n,w,h])=>{const p=await b.newPage();await p.goto('file://%s/'+n+'.html');await p.evaluate(()=>document.fonts.ready);
if(n==='understand-your-salah'){const bad=await p.evaluate(()=>[...document.querySelectorAll('.pg')].map((s,i)=>{const r=s.getBoundingClientRect(),f=s.querySelector('.ft'),g=s.querySelector('.bar,.base'),lim=(g||f)?(g||f).getBoundingClientRect().top-6:r.bottom+99;let m=0,w='';s.querySelectorAll('*').forEach(e=>{if(e.closest('.ft,.bar,.base')||e.closest('svg')||e.closest('.cover'))return;const q=e.getBoundingClientRect();if(q.bottom>m)m=q.bottom;if(q.right>r.right-20||q.left<r.left+20)w=e.className||e.tagName});return [i,Math.round(lim-m),w]}).filter(x=>x[1]<0||x[2]));
console.log('overflow [page, px spare, too wide]:',JSON.stringify(bad));}
await p.pdf({path:'%s/'+n+'.pdf',width:w+'mm',height:h+'mm',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}})}));await b.close()})()""" % (json.dumps(JOBS), OUT, OUT)
subprocess.run(["node", "-e", JS], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); print(len(pages), "pages; cover", CW, "x", CH, "mm, spine", SPINE)
