# Six square pictures for the TikTok Shop listing (#419). No scan codes in them. Usage: python3 book/shop_images.py <folder with ukcover/h10/h11/t5/t67 jpgs and the fonts, from reels/salah-book/build.py assets and pdftoppm> <out folder>
import sys
from playwright.sync_api import sync_playwright
A,O=sys.argv[1:3]
B='<div class="bk" style="--w:%dpx;transform:%s"><i></i><img src="ukcover.jpg"></div>'
P={
"1-cover":('<div class="pg" style="background:#fff"><div class="c" style="inset:0;display:grid;place-items:center">'+B%(930,"none")+'</div></div>'),
"2-what-you-get":('<div class="pg d"><h1>Understand every line<br><em>of your salah</em></h1><div class="c" style="left:110px;top:500px">'+B%(620,"perspective(2600px) rotateY(16deg)")+'</div><div class="l"><p><b>30</b>days, one line<br>most days</p><p><b>10</b>minutes a day</p><p><b>74</b>full-colour pages</p><p><b>0</b>Arabic needed<br>to start</p></div></div>'),
"3-every-word":('<div class="pg p"><h1>Every word <em>explained</em></h1><div class="sheet" style="top:330px;left:170px;width:1260px;height:1340px"><img src="h10.jpg" style="width:1260px"></div></div>'),
"4-write-it":('<div class="pg d"><h1>Trace it. Write it.<br><em>Remember it.</em></h1><div class="sheet" style="top:470px;left:190px;width:1220px;height:1230px"><img src="h11.jpg" style="width:1220px"></div></div>'),
"5-the-30-days":('<div class="pg p"><h1 style="font-size:104px">Your whole prayer <em>in 30 days</em></h1><div class="sheet" style="top:310px;left:210px;width:1180px;height:1188px"><img src="t5.jpg" style="width:1180px;margin-top:-100px"></div></div>'),
"6-certificate":('<div class="pg d"><h1>Finish it, and<br><em>see how far you’ve come</em></h1><div class="sheet" style="top:470px;left:330px;width:940px;height:1400px"><img src="t67.jpg" style="width:940px"></div></div>'),
}
css="""@font-face{font-family:Br;font-weight:800;src:url(bricolage-grotesque-latin-800-normal.woff2)}@font-face{font-family:Br;font-weight:600;src:url(bricolage-grotesque-latin-600-normal.woff2)}*{margin:0;box-sizing:border-box}
.pg{position:relative;width:1600px;height:1600px;overflow:hidden;font-family:Br;font-weight:800;color:#17262b}.d{background:radial-gradient(1200px 1200px at 50% 55%,#2f7566,#1b4a42 55%,#0f2b29);color:#fbf4e2}.p{background:#f1ece0}
h1{position:absolute;left:60px;right:60px;top:110px;text-align:center;font-size:122px;line-height:1.05;letter-spacing:-.03em}.p h1{font-size:112px}em{font-style:normal;color:#f7cf6b}.p em{color:#1f6355}
.c{position:absolute}.bk{position:relative;width:var(--w);filter:drop-shadow(0 40px 50px rgba(10,30,28,.45))}.bk img{width:100%;display:block;border-radius:3px 8px 8px 3px}.bk i{position:absolute;right:-9px;top:7px;bottom:7px;width:12px;background:#ece5d6;border-radius:0 4px 4px 0}
.l{position:absolute;left:890px;top:520px;width:640px}.l p{display:flex;align-items:center;gap:36px;font-weight:600;font-size:56px;line-height:1.12;height:215px}.l b{font-weight:800;font-size:170px;color:#f7cf6b;min-width:215px;text-align:right;letter-spacing:-.04em}
.sheet{position:absolute;overflow:hidden;border-radius:14px;background:#fff;box-shadow:0 40px 90px rgba(8,26,24,.4)}.sheet img{display:block}"""
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={"width":1600,"height":1600})
    for n,h in P.items():
        open(f"{A}/shop.html","w").write(f"<meta charset=utf-8><style>{css}</style>{h}"); g.goto(f"file://{A}/shop.html"); g.wait_for_timeout(350); g.screenshot(path=f"{O}/{n}.jpg",type="jpeg",quality=93)
    b.close()
