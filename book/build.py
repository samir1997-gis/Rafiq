#!/usr/bin/env python3
""""Understand Your Salah", the 30-day Ramadan workbook (owner, 30 Dec 2026): A5 pages from content.py and the app's salah-data.js.
So far: the cover, the front pages (how it works, Get Rafiq, the first quiz, the 30 days), Days 1-7 and their answers.

  python3 -m pip install segno && python3 book/build.py      ->  book/out/understand-your-salah.pdf  (sample: trim size, no bleed)
"""
import json, os, subprocess, segno
from content import A, DAYS, SHARE, QUIZ, PLAN
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
SITE = "https://rafiq-arabic.com"
GET = SITE + "/app/?utm_source=book"                               # iPhone → the App Store, everything else → the website
DAY_URL = SITE + "/salah.html?utm_source=book&day={}"              # needs sign-in and the free week or Complete: change here if the book gets its own audio page
PARTS = {p["id"]: p for p in json.loads(subprocess.check_output(["node", "-e",
    'eval(require("fs").readFileSync("salah-data.js","utf8").replace("const SALAH","global.SALAH"));console.log(JSON.stringify(SALAH.parts))'], cwd=ROOT))}
qr = lambda u: segno.make(u, error="m", micro=False).svg_inline(border=0, dark="#17262B", omitsize=True)
LOGO = '<span class="logo"><i>ر</i><em></em></span>'
pages = []
def page(html, cls="", foot=True):
    n = len(pages)
    pages.append(f'<section class="pg {cls} {"L" if n % 2 == 0 else "R"}">{html}' + (f'<div class="ft"><span>30-day Ramadan challenge</span><b>{n}</b></div>' if foot and n else "") + "</section>")

# ---- cover
page(f'''<div class="arch"></div><div class="cb">{LOGO}<span>Rafiq Arabic</span></div>
<div class="c30"><b>30</b><div><span>DAY</span></div></div><div class="crib">Ramadan Challenge</div>
<h1>Understand<br>Your Salah</h1>
<div class="cl" dir="rtl"><div><b lang="ar">سُبْحانَ</b><span dir="ltr">glory be to</span></div><div><b lang="ar">رَبِّيَ</b><span dir="ltr">my Lord</span></div><div><b lang="ar">الْأَعْلى</b><span dir="ltr">the Most High</span></div></div>
<p class="cs">One line a day. 10 minutes a day.<br>Know what you&rsquo;re saying to Allah.</p>''', "cover", False)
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
page(f'''<div class="k">Before Day 1</div><h2>Get Rafiq, <i>so you can hear every line</i></h2>
<p>Rafiq is the Arabic app that goes with this book. You&rsquo;ll hear each line said clearly, practise the words and see how much of your salah you understand.</p>
<div class="get"><div class="qr">{qr(GET)}</div><div><div class="gk">Scan with your phone&rsquo;s camera</div><p>It opens the right place for your phone.</p><p class="or">or type</p><div class="url">rafiq-arabic.com</div></div></div>
<div class="ways"><div><h4>iPhone or iPad</h4><p>The code opens the App Store. Tap <b>Get</b>. You can also search the App Store for <b>Rafiq Arabic</b>.</p></div>
<div><h4>Android</h4><p>Use Rafiq in your browser. Open the site in Chrome, tap the menu <b>&#8942;</b>, then <b>Add to Home screen</b>.</p></div>
<div><h4>Computer</h4><p>Go to <b>rafiq-arabic.com</b> and use the same account as on your phone.</p></div></div>
<h3>Set it up in two minutes</h3>
<ol class="steps two"><li><b>Try the first lesson.</b></li><li><b>Create your account</b> with your email.</li><li><b>Open &ldquo;Your salah&rdquo;.</b></li><li><b>Stay signed in,</b> so each day&rsquo;s code opens straight away.</li></ol>
<div class="tip"><b>Your first 7 days are free.</b> After that, a plan keeps the full salah section open. This book works on its own too.</div>''')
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
page(f'<div class="k">The 30-day Ramadan challenge</div><h2>Colour in each day <i>as you finish it</i></h2>{H}'
     '<div class="goal"><div><b>45%</b><span>after Day 7</span></div><div><b>75%</b><span>after Day 15</span></div><div><b>100%</b><span>after Day 24</span></div></div>'
     '<p class="fine">How much of what you say in a four-rak&lsquo;ah prayer you&rsquo;ll have learnt, by Rafiq&rsquo;s count of 425 words. It doesn&rsquo;t include the surah after Al-Fatiha.</p>')
# ---- days 1-6: learn (left), do (right)
bar = lambda n: f'<div class="bar"><div><i style="width:{SHARE[n]}%"></i></div><span><b>{SHARE[n]}%</b> of your prayer&rsquo;s words learnt</span></div>'
salah5 = '<div class="five">' + "".join(f"<span><i></i>{p}</span>" for p in ("Fajr", "Dhuhr", "Asr", "Maghrib", "Isha")) + "</div>"
for D in DAYS:
    L = PARTS[D["part"]]["lines"][D["line"]]; W = L["words"]; n = D["n"]
    page(f'''<div class="dh"><div class="dn"><small>Day</small>{n}</div><div><h2>{D["name"]}</h2><p>{D["when"]}</p></div></div>
<div class="line"><div class="ar" lang="ar" dir="rtl">{L["ar"]}</div><div class="tr">{D["say"]}</div><div class="en">{L["en"]}</div></div>
<h3>Word by word</h3><div class="ww" dir="rtl">{"".join(f'<div><b lang="ar">{w["ar"]}</b><span dir="ltr">{w["en"]}</span></div>' for w in W)}</div>
<div class="note"><h3>{D["look"]}</h3><p>{D["note"]}</p></div>
<div class="aloud"><b>Say it out loud five times</b><span>{"<i></i>" * 5}</span></div>
<div class="base"><div class="cnt"><b>{D["times"]}</b><span>{D["times_note"]}</span></div><div class="hear"><div class="qr">{qr(DAY_URL.format(n))}</div><span><b>Hear it</b>Scan to listen<br>in Rafiq</span></div></div>''', "day")
    m = D["match"]; en = [m[i][1] for i in ((1, 2, 0) if n % 2 else (2, 0, 1))]
    rec = ""
    if D["recall"]: rec = f'<h3>Bring it back <small>{D["recall"][0]} what does it mean?</small></h3><div class="rc">' + "".join(f'<div><b lang="ar" dir="rtl">{a}</b><i></i></div>' for a, _ in D["recall"][1]) + "</div>"
    long = len(L["ar"]) > 28
    page(f'''<h3 class="first">Trace it</h3><div class="trace {"long" if long else ""}" lang="ar" dir="rtl"><span>{L["ar"]}</span>{"" if long else f"<span>{L['ar']}</span>" if len(W) < 3 else ""}</div>
<h3>Now write it yourself <small>right to left</small></h3><div class="wl"></div><div class="wl"></div>
<h3>Draw a line to the meaning</h3><div class="mt"><div>{"".join(f"<span>{x}<i></i></span>" for x in en)}</div><div dir="rtl">{"".join(f'<span lang="ar">{a}<i></i></span>' for a, _ in m)}</div></div>{rec}
<div class="tn"><h4>Take it into your salah</h4><p>{D["tonight"]}</p></div>
<h3>I thought about it in</h3>{salah5}<div class="rf"><label>One thing I noticed</label><div class="ln"></div><div class="ln"></div></div>{bar(n)}''', "do")
# ---- day 7: review
R = [(PARTS[D["part"]]["lines"][D["line"]]["ar"], D) for D in DAYS]
page(f'''<div class="dh"><div class="dn"><small>Day</small>7</div><div><h2>Review: your first six lines</h2><p>Cover the days before. What does each line mean?</p></div></div>
<div class="qz rvw">{"".join(f'<div><b>{i}</b><span lang="ar" dir="rtl">{a}</span><i></i></div>' for i, (a, _) in enumerate(R, 1))}</div>
<div class="note"><h3>Three small endings you now know</h3><div class="ends"><div><b lang="ar" dir="rtl">ـي</b><span>my, me</span></div><div><b lang="ar" dir="rtl">ـنا</b><span>our</span></div><div><b lang="ar" dir="rtl">ـهُ</b><span>him</span></div></div>
<p>You&rsquo;ll see these all through your salah and the Qur&rsquo;an.</p></div>''', "day")
gaps = [("سُبْحانَ رَبِّيَ ______", "in sujud"), ("سُبْحانَ رَبِّيَ ______", "in ruku"), ("رَبِّ ______ لِي", "between the two sujuds"), ("______ وَلَكَ الْحَمْدُ", "standing after ruku")]
page(f'''<h3 class="first">Fill in the missing word</h3><div class="gp">{"".join(f'<div><span lang="ar" dir="rtl">{a.replace("______", "<u></u>")}</span><small>{t}</small></div>' for a, t in gaps)}</div>
<div class="bank" dir="rtl" lang="ar"><span>اغْفِرْ</span><span>الْأَعْلى</span><span>رَبَّنا</span><span>الْعَظِيم</span></div>
<h3>Which line has stayed with you most, and why?</h3><div class="ln"></div><div class="ln"></div><div class="ln"></div><div class="ln"></div>
<div class="score"><span>This week I got</span><b></b><span>out of 10</span></div>
<div class="tn"><h4>Take it into your salah</h4><p>Pray two rak&lsquo;ahs a little slower than usual. Notice every line you now understand.</p></div>{bar(7)}''', "do")
# ---- answers
page('<div class="k">Answers</div><h2>Week 1</h2><div class="ans">' + "".join(
    f'<div><h4>Day {D["n"]}</h4><p>' + " &middot; ".join(f"{A(a)} {b}" for a, b in D["match"] + (D["recall"][1] if D["recall"] else [])) + "</p></div>" for D in DAYS)
    + '<div><h4>Day 7: the lines</h4><p>' + "<br>".join(f"<b>{i}</b> {PARTS[D['part']]['lines'][D['line']]['en']}" for i, D in enumerate(DAYS, 1))
    + f'</p></div><div><h4>Day 7: the missing words</h4><p>{A("الْأَعْلى")} in sujud &middot; {A("الْعَظِيم")} in ruku &middot; {A("اغْفِرْ")} between the two sujuds &middot; {A("رَبَّنا")} standing after ruku</p></div></div>'
    '<div class="tip"><b>Next: Al-Fatiha.</b> You say it in every rak&lsquo;ah. By Day 15 you&rsquo;ll understand every word of it.</div>')

face = lambda fam, f, w=400, st="normal": f'@font-face{{font-family:"{fam}";src:url("file://{HERE}/fonts/{f}");font-weight:{w};font-style:{st}}}'
css = "".join([face("F", "fredoka-latin-600-normal.woff2", 600), face("F", "fredoka-latin-700-normal.woff2", 700), face("K", "karla-latin-400-normal.woff2"), face("K", "karla-latin-500-normal.woff2", 500), face("K", "karla-latin-700-normal.woff2", 700), face("S", "instrument-serif-latin-400-normal.woff2"),
    face("S", "instrument-serif-latin-400-italic.woff2", 400, "italic"), face("N", "noto-naskh-arabic-arabic-500-normal.woff2", 500), face("N", "noto-naskh-arabic-arabic-700-normal.woff2", 700), face("P", "ibm-plex-sans-arabic-arabic-700-normal.woff2", 700)]) + open(os.path.join(HERE, "book.css")).read()
open(os.path.join(OUT, "book.html"), "w").write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Understand Your Salah</title><style>{css}</style>{"".join(pages)}</html>')
JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://%s/book.html');await p.evaluate(()=>document.fonts.ready);
const bad=await p.evaluate(()=>[...document.querySelectorAll('.pg')].map((s,i)=>{const r=s.getBoundingClientRect(),f=s.querySelector('.ft'),g=s.querySelector('.bar,.base'),lim=(g||f)?(g||f).getBoundingClientRect().top-6:r.bottom+99;let m=0,w='';s.querySelectorAll('*').forEach(e=>{if(e.closest('.ft,.bar,.base')||e.closest('svg')||e.classList.contains('arch'))return;const q=e.getBoundingClientRect();if(q.bottom>m)m=q.bottom;if(q.right>r.right-20||q.left<r.left+20)w=e.className||e.tagName});return [i,Math.round(lim-m),w]}).filter(x=>x[1]<0||x[2]));
console.log('overflow [page, px spare, too wide]:',JSON.stringify(bad));await p.pdf({path:'%s/understand-your-salah.pdf',width:'148mm',height:'210mm',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});await b.close()})()""" % (OUT, OUT)
subprocess.run(["node", "-e", JS], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); print(len(pages), "pages")
