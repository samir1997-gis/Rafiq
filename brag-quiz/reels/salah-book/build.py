#!/usr/bin/env python3
"""Launch video for the workbook "Understand Your Salah" (owner, 31 Dec 2026, #417). The cover's doors, shut, with the sujud line on them, swing open onto its
meaning; that doorway becomes the real cover; then the real pages, the app, and "Comment SALAH". 1080x1920, about 33 s, Callum (brag-quiz/voice/salah-book).
The look is the book's own (its type, green and gold), so the video and the book are one thing.

  python3 book/build.py; python3 brag-quiz/reels/salah-book/build.py assets | html | still 0 3.2 9 ... | render
Work folder: $SB (default /tmp/salah-book).
"""
import json, os, re, shutil, subprocess, sys
from math import cos, sin, pi, sqrt
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../..")); W = os.environ.get("SB", "/tmp/salah-book"); A = os.path.join(W, "a")
VO = os.path.join(ROOT, "brag-quiz/voice/salah-book"); sh = lambda *a: subprocess.run(a, check=True)
FPS, SR = 30, 48000
HOOK, TRY, AR, MEANS, BOOK, READ, HEAR, HEARD, TRACE, TAKE, NONE, END, TOTAL = 0, 5.25, 8.3, 10.55, 13.95, 18.45, 19.65, 20.15, 21.3, 22.4, 24.05, 29.15, 32.4
w = lambda k: json.load(open(f"{VO}/{k}.words.json"))
FLIPS = [11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51, 55, 59, 63]            # right-hand pages that flick past, Day 3 to the last days
LAST = 65

def assets():
    os.makedirs(A, exist_ok=True); from PIL import Image
    pdf = lambda n: os.path.join(ROOT, "book/out", n + ".pdf")
    sh("pdftoppm", "-r", "300", "-png", "-singlefile", pdf("print-cover-amazon"), f"{W}/cov")
    im = Image.open(f"{W}/cov.png").convert("RGB"); k = 300 / 25.4; tw = 148.08
    im.crop([round(v * k) for v in (306.63 - 3.2 - tw, 3.2, 306.63 - 3.2, 213.2)]).resize((1353, 1920), Image.LANCZOS).save(f"{A}/cover.jpg", quality=95)
    def pg(n, wd, name): sh("pdftoppm", "-f", str(n), "-l", str(n), "-scale-to-x", str(wd), "-scale-to-y", "-1", "-jpeg", "-jpegopt", "quality=93", "-singlefile", pdf("print-inside"), f"{A}/{name}")
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a: pg(*a), [(n, 760, f"p{n}") for n in sorted({9, 10, LAST} | {x for f in FLIPS for x in (f, f + 1)})] + [(10, 2100, "h10"), (11, 2100, "h11")]))
    import cv2                                                            # the codes are real and give Rafiq free until Eid: scrambled here, so nobody scans one off the video
    for f in sorted(os.listdir(A)):
        if not re.match(r"[ph]\d+\.jpg", f): continue
        im = cv2.imread(f"{A}/{f}"); ok, P = cv2.QRCodeDetector().detect(im)
        if not ok: continue
        x0, y0 = P[0].min(0).astype(int); x1, y1 = P[0].max(0).astype(int); m = (x1 - x0) / 33; k = [(i, j) for i in range(8, 32, 2) for j in range(1, 32, 2)]; src = im.copy()
        for (i, j), q in zip(k, np.random.default_rng(1).permutation(len(k))):
            a, b = k[q]; d = int(2 * m); X, Y, U, V = (int(v) for v in (x0 + j * m, y0 + i * m, x0 + b * m, y0 + a * m)); im[Y:Y + d, X:X + d] = src[V:V + d, U:U + d]
        assert not cv2.QRCodeDetector().detectAndDecode(im)[0], f; cv2.imwrite(f"{A}/{f}", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    t = Image.open(f"{A}/h11.jpg").convert("L"); wd, ht = t.size; box = [round(v) for v in (.1 * wd, .085 * ht, .92 * wd, .169 * ht)]   # the grey tracing line, as ink
    a = np.asarray(t.crop(box)).astype(float); al = np.clip((250 - a) / 45, 0, 1); al[(a < 120)] = 0
    o = np.zeros((*a.shape, 4), np.uint8); o[..., :3] = (23, 90, 78); o[..., 3] = al * 255; Image.fromarray(o).save(f"{A}/ink.png")
    rng = np.random.default_rng(3); n = rng.normal(128, 26, (480, 480)); n = (n + np.roll(n, 1, 0) + np.roll(n, 2, 0) + np.roll(n, 3, 0)) / 4                 # brushed grain
    Image.fromarray(n.clip(0, 255).astype(np.uint8)).save(f"{A}/grain.png")
    for f in os.listdir(os.path.join(ROOT, "book/fonts")): shutil.copy(os.path.join(ROOT, "book/fonts", f), A)
    shutil.copy(os.path.join(ROOT, "brag-output-v6/composition/assets/lib/gsap.min.js"), A)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8799"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(); g = b.new_page(viewport={"width": 390, "height": 780}, device_scale_factor=2)
            for _ in range(20):
                try: g.goto("http://localhost:8799/ramadan.html?day=3"); break
                except Exception: g.wait_for_timeout(200)
            g.wait_for_timeout(2000); g.screenshot(path=f"{A}/phone.png"); b.close()
    finally: srv.terminate()

# ---------------------------------------------------------------- the doorway, from book/door.py's own measurements (mm on the A5 cover)
L, R, TOP, SPR, FLOOR, HOR = 26, 122, 29, 77, 187, 112; HW = 48; K = 1920 / 210; X0 = (1080 - 148 * K) / 2
px = lambda x: X0 + x * K
def leaf(side):
    top = lambda u: SPR - HW * sqrt(max(0, 1 - (1 - u) ** 2))
    q = lambda u, y: ((u if side < 0 else 1 - u) * HW, y - TOP)
    pts = lambda P: " ".join(f"{x:.2f},{y:.2f}" for x, y in P)
    def edge(a=0.0, m=0.0):
        us = [a + (1 - 2 * a) * i / 50 for i in range(51)]; return pts([q(u, top(u) + m) for u in us] + [q(1 - a, FLOOR - m), q(a, FLOOR - m)])
    o, c = [], HW / 3
    for i in range(3):
        for j in range(10):
            cx, cy = (i + .5) * c, FLOOR - 7 - (j + .5) * c; r = c * .4
            for t in (0, pi / 4): o.append(f'<polygon points="{pts([q((cx + r * cos(t + k * pi / 2)) / HW, cy + r * sin(t + k * pi / 2)) for k in range(4)])}"/>')
            for dx, dy in ((r, 0), (0, r)):
                if dx and i == 2: continue
                o.append(f'<polyline points="{pts([q((cx + dx) / HW, cy + dy), q((cx + (c - r if dx else 0)) / HW, cy + (c - r if dy else 0))])}"/>')
    n = "l" if side < 0 else "r"; kx, ky = q(.86, 122); s = "".join(o)
    return (f'<svg viewBox="0 0 {HW} {FLOOR - TOP}"><defs><linearGradient id="g{n}" x1="{0 if side < 0 else 1}" x2="{1 if side < 0 else 0}" y1="0" y2=".25"><stop offset="0" stop-color="#1b5147"/><stop offset=".55" stop-color="#2f7a6b"/><stop offset="1" stop-color="#1d5a4e"/></linearGradient>'
            f'<clipPath id="k{n}"><polygon points="{edge(.07, 4)}"/></clipPath><clipPath id="o{n}"><polygon points="{edge()}"/></clipPath></defs>'
            f'<polygon points="{edge()}" fill="url(#g{n})"/><g clip-path="url(#o{n})"><image href="a/grain.png" width="60" height="60" opacity=".16" style="mix-blend-mode:overlay"/><image href="a/grain.png" y="60" width="60" height="60" opacity=".16" style="mix-blend-mode:overlay"/><image href="a/grain.png" y="120" width="60" height="60" opacity=".16" style="mix-blend-mode:overlay"/></g>'
            f'<g clip-path="url(#k{n})" fill="none" stroke-linejoin="round"><g stroke="#07211d" stroke-width=".62" opacity=".55" transform="translate(.22 .32)">{s}</g><g stroke="#e3be66" stroke-width=".42">{s}</g><g stroke="#fff0bf" stroke-width=".12" opacity=".7" transform="translate(-.1 -.12)">{s}</g></g>'
            f'<polygon points="{edge(.07, 4)}" fill="none" stroke="#07211d" stroke-width=".9" opacity=".5" transform="translate(.2 .3)"/><polygon points="{edge(.07, 4)}" fill="none" stroke="#e3be66" stroke-width=".55"/><polygon points="{edge(.012, .5)}" fill="none" stroke="#e9c46a" stroke-width=".7"/>'
            f'<circle cx="{kx:.2f}" cy="{ky:.2f}" r="2.3" fill="none" stroke="#07211d" stroke-width="1.1" opacity=".5" transform="translate(.25 .4)"/><circle cx="{kx:.2f}" cy="{ky:.2f}" r="2.3" fill="none" stroke="#f0cd78" stroke-width="1"/><circle cx="{kx:.2f}" cy="{ky - 2.3:.2f}" r=".9" fill="#f6dc98"/></svg>')
def lamps():                                                              # 30 lamps round the arch, one for each day
    r = HW + 5.2; up = 62; arc = pi * r; tot = 2 * up + arc; o = []
    for i in range(30):
        s = tot * (i + .5) / 30
        if s < up: x, y = 74 - r, SPR + up - s
        elif s < up + arc: a = pi - (s - up) / r; x, y = 74 + r * cos(a), SPR - r * sin(a)
        else: x, y = 74 + r, SPR + (s - up - arc)
        o.append(f'<i class="lamp" id="lp{i}" style="left:{px(x):.1f}px;top:{y * K:.1f}px"></i>')
    return "".join(o)

LINE = [("سُبْحانَ", "Glory be to", "Subhana", 800), ("رَبِّيَ", "my Lord", "rabbiyal", 527), ("الْأَعْلى", "the Most High", "a‘la", 290)]
CSS = """
@font-face{font-family:Br;font-weight:800;src:url(a/bricolage-grotesque-latin-800-normal.woff2)}@font-face{font-family:Br;font-weight:600;src:url(a/bricolage-grotesque-latin-600-normal.woff2)}
@font-face{font-family:Ka;font-weight:700;src:url(a/karla-latin-700-normal.woff2)}@font-face{font-family:Na;font-weight:700;src:url(a/noto-naskh-arabic-arabic-700-normal.woff2)}
*{box-sizing:border-box;margin:0;padding:0}body{background:#0b2220}#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b2220;font-family:Br;font-weight:800;color:#fbf4e2}
.f{position:absolute;inset:0}svg{display:block;width:100%;height:100%;overflow:visible}
#cam{transform-origin:540px 1020px}
.lamp{position:absolute;width:26px;height:26px;margin:-13px;border-radius:50%;background:#28544b;border:3px solid #7b6b3c}
.lamp b{position:absolute;inset:-3px}
.lon{position:absolute;inset:-3px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#fffdf0,#ffd976 55%,#e9a93a);box-shadow:0 0 26px 9px rgba(255,207,104,.65)}
.hin{position:absolute;top:PTOPpx;width:LWpx;height:LHpx;perspective:3560px;perspective-origin:0 HOpx}.hin>div{position:absolute;inset:0;will-change:transform}
#hl{left:LXpx}#hr{left:RXpx;perspective-origin:100% HOpx}#dl{transform-origin:0 50%}#dr{transform-origin:100% 50%}
.shade{position:absolute;inset:0;background:#04110f;opacity:0}
#rays,#srays{position:absolute;left:50%;top:50%;width:2600px;height:2600px;margin:-1300px;background:repeating-conic-gradient(from 0deg,rgba(255,255,255,.55) 0 5deg,rgba(255,255,255,0) 9deg 17deg,rgba(255,255,255,.3) 20deg 22deg,rgba(255,255,255,0) 27deg 36deg);-webkit-mask:radial-gradient(circle,#000 0,transparent 62%);mask:radial-gradient(circle,#000 0,transparent 62%)}
.scr{position:absolute;left:-60px;right:-60px;top:380px;height:1130px;background:radial-gradient(closest-side,rgba(4,20,18,.9),rgba(4,20,18,.72) 55%,rgba(4,20,18,0))}
.c{position:absolute;left:0;right:0;text-align:center;letter-spacing:-.025em;line-height:1.06}
.c span,.wd{display:inline-block;will-change:transform}
#thirty{top:520px;font-size:282px;line-height:1;color:#f7cf6b;letter-spacing:-.045em}
.sh{text-shadow:0 5px 0 rgba(3,16,14,.55),0 16px 40px rgba(3,16,14,.6)}
#day{top:1262px;font-size:58px}#day b{display:inline-block;background:#f0c766;color:#122b27;border-radius:99px;padding:14px 44px 18px;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.aw{position:absolute;width:0;height:0;font-family:Na;font-weight:700;font-size:120px}.aw>div{position:absolute;left:0;transform:translate(-50%,-50%);white-space:nowrap;line-height:1.5}
.dim{color:#f3e6c0;opacity:.42}.lit{color:#ffe39a;text-shadow:0 0 44px rgba(255,205,96,.85),0 6px 14px rgba(0,0,0,.5)}.inkd{color:#122b27}
.tl{position:absolute;width:0;font-family:Br;font-weight:600;font-size:50px;top:1062px}.tl div{position:absolute;transform:translateX(-50%);white-space:nowrap}
.en{color:#1f6355;font-size:84px}
#stage{background:radial-gradient(900px 1000px at 50% 50%,#3b8272,#1b4a42 52%,#0d2825 100%)}#srays{opacity:.13}
.mote{position:absolute;border-radius:50%;background:#ffe7ac}
#persp{perspective:9000px;perspective-origin:50% 45%}
#book{position:absolute;left:-136.5px;top:0;width:1353px;height:1920px;transform-style:preserve-3d}
.lf{position:absolute;inset:0;transform-origin:0 50%;transform-style:preserve-3d}.fc{position:absolute;inset:0;backface-visibility:hidden;background:#fff center/100% 100%;overflow:hidden}
.bk{transform:rotateY(180deg)}.fc:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(20,40,36,.34),rgba(20,40,36,.05) 9%,transparent 22%)}.bk:after{background:linear-gradient(270deg,rgba(20,40,36,.34),rgba(20,40,36,.05) 9%,transparent 22%)}
#cv .fc:not(.bk):after{background:linear-gradient(90deg,rgba(255,255,255,.2),rgba(0,0,0,.22) 1.4%,transparent 4%)}
.edge{position:absolute;top:6px;bottom:6px;right:0;width:74px;transform-origin:100% 50%;transform:rotateY(90deg);background:repeating-linear-gradient(90deg,#f4efe2 0 3px,#d8d0bd 3px 4px)}
.shd{transform:translateZ(-60px);position:absolute;left:4%;right:-3%;top:4%;bottom:-3%;background:rgba(2,14,12,.62);filter:blur(60px)}
#sp{position:absolute;left:0;top:0;width:4200px;height:2979px;transform-origin:0 0;display:flex;box-shadow:0 60px 140px rgba(2,14,12,.6)}#sp>img{width:2100px;height:2979px}
#sp:after{content:"";position:absolute;left:1900px;width:400px;top:0;bottom:0;background:linear-gradient(90deg,transparent,rgba(20,40,36,.24) 50%,transparent)}
.box{position:absolute;overflow:visible}.box path,.box rect{fill:none;stroke:#e2a52e;stroke-width:16;stroke-linecap:round}
#sp>#ink{height:auto;position:absolute;left:2310px;top:253px;width:1722px}
#hlt{position:absolute;left:752px;top:934px;width:522px;height:66px;border-radius:12px;background:#ffd05a;mix-blend-mode:multiply;transform-origin:0 50%}
.top{position:absolute;left:0;right:0;top:0;height:740px;background:linear-gradient(#0b2220 68%,rgba(11,34,32,0))}
.st{top:250px;font-size:150px}.st em{font-style:normal;color:#f7cf6b}
.ring{position:absolute;left:1400px;top:2590px;width:420px;height:420px;margin:-210px;border-radius:60px;border:14px solid #e2a52e}
#ph{position:absolute;left:270px;top:610px;width:540px;height:1080px;border-radius:70px;background:#0a1513;padding:18px;box-shadow:0 60px 120px rgba(2,14,12,.7),inset 0 0 0 3px #4a5b57}#ph img{width:504px;height:1044px;object-fit:cover;object-position:top;border-radius:54px;display:block}
.g{color:#f7cf6b}#persp,#stage,#zoom,#pw,#fin,.rest{visibility:hidden;opacity:0}#fl{background:radial-gradient(760px 1250px at 50% 52%,#fff3cf,rgba(240,190,88,.55) 55%,rgba(240,190,88,.12));mix-blend-mode:screen;opacity:0;pointer-events:none}
"""
def build():
    js, au = [], []; t = js.append
    kw = dict(PTOP=TOP * K, LW=HW * K, LH=(FLOOR - TOP) * K, HO=(HOR - TOP) * K, LX=px(L), RX=px(74)); css = CSS
    for k in sorted(kw, key=len, reverse=True): css = re.sub(rf"(?<![A-Za-z]){k}(?=px)", f"{kw[k]:.2f}", css)
    fx = lambda n, at, v=.5: au.append((os.path.join(ROOT, "brag-quiz/sfx", n + ".wav"), at, v, 0, None))
    say = lambda k, at, a=0, b=None: au.append((f"{VO}/{k}.mp3", at, 1.0, a, b))
    ft = lambda s, a, b, at, d, e="power3.out", x="": t(f'tl.fromTo("{s}",{{{a}}},{{{b},duration:{d},ease:"{e}"{x}}},{at:.3f});')
    to = lambda s, b, at, d, e="power2.in": t(f'tl.to("{s}",{{{b},duration:{d},ease:"{e}"}},{at:.3f});')
    hide = lambda s, at: t(f'tl.set("{s}",{{autoAlpha:0}},{at:.3f});'); show = lambda s, at: t(f'tl.set("{s}",{{autoAlpha:1}},{at:.3f});')
    def words(i, txt, times, cls="", style="", gold=()):                  # a line whose words arrive one at a time, each on its spoken word
        tok = [x for x in txt.split() if x != "|"]; brk = {txt.split()[:j].count("|") * -1 + j for j, x in enumerate(txt.split()) if x == "|"}; assert len(tok) == len(times), (txt, len(times))
        for n, at in enumerate(times): ft(f"#{i} span:nth-of-type({n + 1})", f'opacity:0,x:{-70 if n % 2 else 70},y:26,filter:"blur(14px)"', 'opacity:1,x:0,y:0,filter:"blur(0px)"', at - .06, .34)
        return f'<div class="c {cls}" id="{i}" style="{style}">' + " ".join(f'{"<br>" if n in brk else ""}<span{" class=g" if n in gold else ""}>{x}</span>' for n, x in enumerate(tok)) + "</div>"
    # 1. the hook: doors shut, THIRTY slams, 30 lamps light round the arch
    say("hook", HOOK); H = [a for _, a in w("hook")]
    ft("#thirty", "scale:1.06,rotation:-2.5", "scale:1,rotation:0", .1, .22, "back.out(2.6)"); fx("crash", .12, .42); fx("soft/impact", .12, .5)
    t('tl.fromTo("#cam",{x:0,y:0},{keyframes:[{x:-20,y:12},{x:16,y:-10},{x:-10,y:-6},{x:6,y:4},{x:0,y:0}],duration:.42,ease:"power2.out"},.14);')
    t('tl.fromTo("#fl",{opacity:0},{keyframes:[{opacity:.5,duration:.05},{opacity:0,duration:.3}],ease:"power2.out"},.13);')
    for n, at in enumerate(H[1:]): t(f'tl.to("#h{n}",{{keyframes:[{{y:-16,scale:1.05,color:"#f7cf6b",duration:.13}},{{y:0,scale:1,duration:.24}}],ease:"power2.out"}},{at:.3f});')
    for i in range(30):
        at = .5 + 4.35 * (i / 29) ** .9; ft(f"#lp{i} .lon", "scale:0,opacity:0", "scale:1,opacity:1", at, .25, "back.out(1.7)"); fx("ref/click", at, .2); t(f'tl.set("#dn",{{textContent:"Day {i + 1}"}},{at:.3f});')
    t('tl.fromTo("#day b",{scale:1},{keyframes:[{scale:1.16,duration:.14},{scale:1,duration:.25}],ease:"power2.out"},4.86);')
    ft("#cam", "scale:1", "scale:1.05", .6, 4.6, "sine.inOut", ",immediateRender:false")
    to("#hook", 'y:-120,opacity:0,filter:"blur(12px)"', TRY - .12, .3); fx("ref/swoosh", TRY - .15, .3)
    # 2. the line on the doors
    say("try", TRY); T = [TRY + a for _, a in w("try")]
    cap = words("try1", "Try one line.", T[:3], "sh", "top:560px;font-size:128px", (1,)) + words("try2", "You say it in every | single sujood.", T[3:], "sh", "top:1190px;font-size:78px")
    for n, (_, _, _, x) in enumerate(LINE):
        ft(f"#a{n}", "opacity:0,scale:.8", "opacity:1,scale:1", TRY + .75 + n * .13, .45, "back.out(1.4)")
        at = AR + (.05, .78, 1.2)[n]; ft(f"#a{n} .lit", "opacity:0", "opacity:1", at, .22); t(f'tl.fromTo("#a{n}",{{scale:1}},{{keyframes:[{{scale:1.13,duration:.16}},{{scale:1,duration:.3}}],ease:"power2.out",immediateRender:false}},{at:.3f});')
        ft(f"#t{n}", "opacity:0,y:20", "opacity:1,y:0", at, .3); fx("soft/tick", at, .22)
    au.append(("AR", AR, 1.0, 0, None)); to("#try1,#try2,#tls", "opacity:0,y:-40", MEANS - .42, .28)
    # 3. the doors open: light, and what it means
    O = MEANS - .3; fx("soft/creak", O - .15, .4); fx("soft/rumble", O, .3); fx("soft/whoosh", O + .1, .4); fx("soft/shimmer", O + .45, .45)
    for s, g in (("#dl", -1), ("#dr", 1)):
        t(f'tl.fromTo("{s}",{{rotationY:0}},{{keyframes:[{{rotationY:{g * 7},duration:.28,ease:"power2.out"}},{{rotationY:{g * 111},duration:1.5,ease:"power3.inOut"}}]}},{O - .05:.3f});')
        ft(s + " .shade", "opacity:0", "opacity:.2", O + .3, 1.2, "power2.inOut")
    ft("#lig", "opacity:.55", "opacity:1", O, 1.2, "power2.out"); ft("#spill", "opacity:0,scaleX:.12", "opacity:1,scaleX:1", O, 1.45, "power3.inOut"); ft("#rays", "rotation:0", "rotation:26", O, 4.5, "sine.out")
    t(f'tl.fromTo("#fl",{{opacity:0}},{{keyframes:[{{opacity:.55,duration:.3,ease:"power2.in"}},{{opacity:0,duration:.7,ease:"power2.out"}}],immediateRender:false}},{O + .35:.3f});'); to("#scr2", "opacity:0", O, .5)
    M = [MEANS + w("means")[i][1] for i in (0, 3, 5)]; en = ""
    for n, (_, e, _, x) in enumerate(LINE):
        y = 560 + n * 330; t(f'tl.to("#a{n}",{{x:{540 - x},y:{y - 905},scale:1.4,duration:.7,ease:"power3.inOut"}},{O + .1 + n * .07:.3f});')
        t(f'tl.to("#a{n} .lit,#a{n} .dim",{{opacity:0,duration:.35,ease:"power2.inOut"}},{O + .4:.3f});'); ft(f"#a{n} .inkd", "opacity:0", "opacity:1", O + .4, .35, "power2.inOut")
        ft(f"#e{n}", 'opacity:0,scale:1.5,filter:"blur(16px)"', 'opacity:1,scale:1,filter:"blur(0px)"', max(M[n], O + .55) - .04, .34); fx("soft/tick-lo", max(M[n], O + .55), .4); en += f'<div class="c en" id="e{n}" style="top:{y + 92}px">{e}</div>'
    say("means", MEANS)
    # 4. the doorway becomes the cover, the cover becomes the book
    C = BOOK - .42; to("#mean", "opacity:0,scale:.94", C - .12, .25); show("#stage", C + .2); show("#persp", C); ft("#cv .front", "opacity:0", "opacity:1", C, .24, "power2.inOut"); hide("#cam", C + .26)
    show(".rest", C + .26); fx("ref/swoosh", C + .1, .4); say("book", BOOK); B = [BOOK + a for _, a in w("book")]
    t(f'tl.fromTo("#book",{{x:0,y:0,scale:1,rotationY:0,rotationX:0}},{{scale:.56,y:60,rotationY:-24,rotationX:7,duration:.8,ease:"power3.inOut",immediateRender:false}},{C + .24:.3f});')
    s = .37; op = B[2] + .28; t(f'tl.to("#book",{{scale:{s},x:{1353 / 2 * s:.1f},y:110,rotationY:0,rotationX:14,duration:.75,ease:"power3.inOut"}},{op:.3f});')
    t(f'tl.fromTo("#cv",{{rotationY:0,z:3}},{{rotationY:-180,z:-3,duration:.75,ease:"power2.inOut",immediateRender:false}},{op:.3f});'); t(f'tl.fromTo("#lf0",{{rotationY:0,z:2}},{{rotationY:-180,z:1,duration:.7,ease:"power2.inOut",immediateRender:false}},{op + .14:.3f});'); fx("soft/flip", op + .1, .6)
    cap2 = words("bk1", "One page of this book", [B[1], B[2], B[3], B[4], B[5]], "sh", "top:250px;font-size:92px", (0, 1)); to("#bk1", "opacity:0,y:-50", B[6] - .3, .26)
    cap2 += words("bk2", "One line a day", B[6:10], "sh", "top:235px;font-size:128px", (1,)) + words("bk3", "for 30 days", B[10:], "sh", "top:380px;font-size:128px", (1,))
    leaves, F0, F1 = "", B[6], B[12] + .35; n = len(FLIPS)
    for i, p in enumerate(FLIPS):
        at = F0 + (F1 - F0) * (i / n) ** .85; leaves += f'<div class="lf rest" id="lf{i + 1}" style="transform:translateZ({1 - i * .5}px)"><div class="fc" style="background-image:url(a/p{p}.jpg)"></div><div class="fc bk" style="background-image:url(a/p{p + 1}.jpg)"></div></div>'
        t(f'tl.fromTo("#lf{i + 1}",{{rotationY:0,z:{1 - i * .5}}},{{rotationY:-180,z:{1.5 + i * .5},duration:.42,ease:"power2.inOut",immediateRender:false}},{at:.3f});'); fx("soft/flip", at + .05, .3)
        d = 3 + round(27 * (i + 1) / n); t(f'tl.set("#dc",{{textContent:"Day {d}"}},{at + .2:.3f});')
    ft("#dcw", "opacity:0,scale:.6", "opacity:1,scale:1", F0 - .05, .35, "back.out(1.5)"); t(f'tl.to("#dcw",{{keyframes:[{{scale:1.2,duration:.14}},{{scale:1,duration:.26}}],ease:"power2.out"}},{F1 + .1:.3f});'); fx("ref/click", F1 + .1, .5)
    # 5. inside a day: read, hear, trace, take it into the salah
    Z = READ - .28; to("#persp,#cap2", "x:-1300", Z, .34, "power3.in"); show("#zoom", Z + .18); ft("#zin", 'x:1300,filter:"blur(18px)"', 'x:0,filter:"blur(0px)"', Z + .18, .42); fx("ref/swoosh", Z, .4)
    def foc(pg, x, y, z): s = z * 1080 / 2100; return f"scale:{s:.4f},x:{540 - (pg * 2100 + x * 2100) * s:.1f},y:{1060 - y * 2979 * s:.1f}"
    V = [(READ, foc(0, .483, .31, 1.12)), (HEAR, foc(0, .667, .868, 2.0)), (TRACE, foc(1, .515, .14, 1.15)), (TAKE, foc(1, .515, .64, 1.12)), (NONE, foc(0, .483, .322, 1.75))]
    t(f'tl.set("#sp",{{{V[0][1]}}},0);'); prev = V[0][1]
    for at, v in V[1:]: t(f'tl.to("#sp",{{{v},duration:.6,ease:"power3.inOut"}},{at - .4:.3f});'); fx("ref/swoosh-low", at - .35, .22)
    say("steps", READ, 0, .66); say("steps", HEAR - .8, .74, 1.29); say("steps", TRACE - 1.36, 1.31, 2.05); say("steps", TAKE - 2.16, 2.1, None); au.append(("WORD", HEARD, 1.0, 0, None))
    steps = ""
    for i, (at, x, gone) in enumerate(((READ, "<em>Read</em> it.", HEAR), (HEAR, "<em>Hear</em> it.", TRACE), (TRACE, "<em>Trace</em> it.", TAKE))):
        steps += f'<div class="c st sh" id="s{i}">{x}</div>'; ft(f"#s{i}", 'opacity:0,scale:1.5,filter:"blur(16px)"', 'opacity:1,scale:1,filter:"blur(0px)"', at - .04, .3); to(f"#s{i}", "opacity:0,y:-60", gone - .24, .2); fx("ref/tap", at, .4)
    S = [a for _, a in w("steps")][6:]; steps += words("s3", "Then take it | into your salah.", [TAKE - 2.16 + a for a in S], "sh", "top:225px;font-size:118px", (6,)); to("#s3", "opacity:0,y:-60", NONE - .26, .22)
    dr = lambda s, at: ft(s, "strokeDashoffset:1", "strokeDashoffset:0", at, .55, "power2.inOut"); dr("#b0", READ + .1); dr("#b3", TAKE + .25); to("#b0", "opacity:0", HEAR, .3)
    for i in range(3): ft(f"#rg{i}", "opacity:0,scale:.9", "opacity:0,scale:1.75", HEARD + i * .22, .9, "power2.out", ""); t(f'tl.fromTo("#rg{i}",{{opacity:0}},{{keyframes:[{{opacity:1,duration:.12}},{{opacity:0,duration:.75}}],ease:"power2.out"}},{HEARD + i * .22:.3f});')
    ft("#ink", 'clipPath:"inset(0% 0% 0% 100%)"', 'clipPath:"inset(0% 0% 0% 0%)"', TRACE + .02, .95, "power1.inOut"); fx("soft/scratch", TRACE + .05, .3)
    # 6. no Arabic needed; Rafiq free until Eid
    say("none", NONE); N = [NONE + a for _, a in w("none")]; cap3 = words("n1", "You don’t need | any Arabic.", N[:5], "sh", "top:225px;font-size:118px", (3, 4)); ft("#hlt", "scaleX:0", "scaleX:1", N[3], .5, "power2.inOut"); fx("ref/tap", N[3], .4)
    P = N[5]; to("#n1", "opacity:0,y:-60", P - .22, .2); to("#zoom", "opacity:0", P - .1, .3, "power2.inOut"); hide("#persp", P - .15)
    show("#pw", P - .1); ft("#ph", "y:1400,rotation:9", "y:0,rotation:0", P - .05, .7, "back.out(1.2)"); fx("soft/whoosh", P - .05, .4)
    cap3 += words("r1", "It comes with Rafiq", N[6:10], "sh", "top:230px;font-size:98px", (3,)) + words("r2", "free until Eid", N[10:], "g sh", "top:350px;font-size:140px"); fx("soft/shimmer", N[12], .35); fx("soft/thump", N[12], .5)
    t(f'tl.to("#ph",{{scale:1.05,duration:2.2,ease:"sine.inOut"}},{P + .75:.3f});'); t(f'tl.fromTo("#fl",{{opacity:0}},{{keyframes:[{{opacity:.3,duration:.06}},{{opacity:0,duration:.4}}],immediateRender:false,ease:"power2.out"}},{N[12]:.3f});')
    # 7. the ask
    X = END - .3; to("#pw", "y:1500", X - .1, .35, "power3.in"); to("#r1,#r2", "opacity:0,y:-60", X - .1, .25); show("#fin", X + .1); fx("ref/swoosh", X - .05, .4)
    ft("#fb", "y:1500,rotationY:-70,rotationX:8", "y:0,rotationY:-20,rotationX:5", X + .1, .85); t(f'tl.to("#fb",{{rotationY:-9,duration:3,ease:"sine.inOut"}},{X + .95:.3f});'); say("end", END); Q = [END + a for _, a in w("end")]
    cap4 = words("c1", "Comment", Q[:1], "sh", "top:215px;font-size:112px") + '<div class="c g sh" id="c2" style="top:320px;font-size:236px;line-height:1">SALAH</div>' + words("c3", "and we’ll send you the link", Q[2:], "sh", "top:572px;font-size:66px")
    ft("#c2", 'opacity:0,scale:2,filter:"blur(18px)"', 'opacity:1,scale:1,filter:"blur(0px)"', Q[1] - .08, .3, "back.out(1.6)"); fx("soft/impact", Q[1], .5); t(f'tl.to("#c2",{{keyframes:[{{scale:1.06,duration:.25}},{{scale:1,duration:.35}}],ease:"sine.inOut",repeat:1}},{Q[-1] + .3:.3f});')
    for g in ("#srays", "#frays"): t(f'tl.fromTo("{g}",{{rotation:0}},{{rotation:50,duration:{TOTAL},ease:"sine.inOut"}},0);')
    rng = np.random.default_rng(7); motes = ""
    for i in range(34):
        x, y, z = rng.uniform(0, 1080), rng.uniform(200, 1900), rng.uniform(4, 12); motes += f'<i class="mote" id="m{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{z:.0f}px;height:{z:.0f}px;opacity:{rng.uniform(.15, .55):.2f};filter:blur({rng.uniform(0, 2.5):.1f}px)"></i>'
        t(f'tl.fromTo("#m{i}",{{x:0,y:0}},{{x:{rng.uniform(-160, 160):.0f},y:{-rng.uniform(200, 700):.0f},duration:{TOTAL},ease:"sine.inOut"}},0);')
    arch = lambda g: f"M{L - g} {FLOOR}V{SPR}A{HW + g} {HW + g} 0 0 1 {R + g} {SPR}V{FLOOR}"
    vb = f'viewBox="{-X0 / K:.3f} 0 {1080 / K:.3f} 210"'
    wall = (f'<svg class="f" {vb}><defs><radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="74" cy="95" r="118"><stop offset="0" stop-color="#3B8272"/><stop offset=".55" stop-color="#1C4A43"/><stop offset="1" stop-color="#0F2B29"/></radialGradient><linearGradient id="sl" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FBE3A6"/><stop offset="1" stop-color="#C99F45"/></linearGradient></defs>'
            f'<rect x="-6" y="-4" width="160" height="218" fill="url(#halo)"/><image href="a/grain.png" x="0" y="0" width="148" height="210" preserveAspectRatio="xMidYMid slice" opacity=".1" style="mix-blend-mode:overlay"/><rect x="-6" y="{FLOOR}" width="160" height="27" fill="#0B2220"/>'
            f'<polygon id="spill" points="{L},{FLOOR} {R},{FLOOR} 141.7,214 6.3,214" fill="url(#sl)" style="transform-origin:74px 187px"/><path d="{arch(2.6)}" fill="none" stroke="#E9C46A" stroke-width=".5" opacity=".7"/></svg>')
    clip = f'clip-path:path(\'M{px(L):.1f} {FLOOR * K:.1f}V{SPR * K:.1f}A{HW * K:.1f} {HW * K:.1f} 0 0 1 {px(R):.1f} {SPR * K:.1f}V{FLOOR * K:.1f}Z\')'
    light = f'<div class="f" style="{clip}"><div class="f" id="lig" style="background:radial-gradient(841px 841px at 540px 1024px,#FFFBF0,#FFF1CC 55%,#F2CE7E)"><div id="rays"></div></div></div><svg class="f" {vb}><path d="{arch(0)}" fill="none" stroke="#E9C46A" stroke-width="1.3"/></svg>'
    aw = "".join(f'<div class="aw" id="a{n}" lang="ar" dir="rtl" style="left:{x}px;top:905px"><div class="dim">{a}</div><div class="lit">{a}</div><div class="inkd">{a}</div></div>' for n, (a, _, _, x) in enumerate(LINE))
    tls = "".join(f'<div class="tl sh" id="t{n}" style="left:{(330, 560, 745)[n]}px"><div>{l}</div></div>' for n, (_, _, l, _) in enumerate(LINE))   # read left to right, under Arabic read right to left
    hk = lambda a, b: " ".join(f'<span id="h{i}">{x}</span>' for i, x in list(enumerate("days from now you could understand your whole salah".split()))[a:b])
    bx = lambda i, x, y, wd, h, r: f'<svg class="box" style="left:{x}px;top:{y}px;width:{wd}px;height:{h}px" viewBox="0 0 {wd} {h}"><rect id="{i}" width="{wd}" height="{h}" rx="{r}" pathLength="1" stroke-dasharray="1"/></svg>'
    lampdiv = re.sub(r"></i>", '><u class="lon"></u></i>', lamps())
    html = f"""<!doctype html><html><head><meta charset="utf-8"><script src="a/gsap.min.js"></script><style>{css}</style></head><body><div id="root" data-composition-id="main" data-duration="{TOTAL}">
<div class="f" id="stage"><div id="srays"></div></div>
<div class="f" id="cam">{wall}{light}{lampdiv}<div class="hin" id="hl"><div id="dl">{leaf(-1)}</div></div><div class="hin" id="hr"><div id="dr">{leaf(1)}</div></div>
<div class="scr" id="scr2"></div><div class="f" id="mean"><div class="f" id="tls">{tls}</div>{aw}{en}</div>{cap}
<div class="f" id="hook"><div class="c sh" id="thirty">THIRTY</div><div class="c sh" style="top:812px;font-size:104px">{hk(0, 3)}</div><div class="c sh" style="top:940px;font-size:92px">{hk(3, 6)}</div><div class="c sh" style="top:1064px;font-size:122px">{hk(6, 9)}</div><div class="c" id="day"><b id="dn">Day 1</b></div></div></div>
<div class="f" id="motes">{motes}</div>
<div class="f" id="persp"><div id="book"><div class="shd rest"></div><div class="lf rest" style="transform:translateZ(-8px)"><div class="fc" style="background-image:url(a/p{LAST}.jpg)"></div></div>{leaves}
<div class="lf rest" id="lf0" style="transform:translateZ(2px)"><div class="fc" style="background-image:url(a/p9.jpg)"></div><div class="fc bk" style="background-image:url(a/p10.jpg)"></div></div>
<div class="lf" id="cv" style="transform:translateZ(3px)"><div class="fc front" style="background-image:url(a/cover.jpg)"></div><div class="fc bk rest" style="background:#16423b"></div></div></div></div>
<div class="f" id="cap2">{cap2}<div class="c" id="dcw" style="top:1500px;font-size:84px"><b id="dc" style="display:inline-block;background:#f0c766;color:#122b27;border-radius:99px;padding:14px 56px 22px">Day 3</b></div></div>
<div class="f" id="zoom" style="background:#123a34"><div class="f" id="zin"><div id="sp"><img src="a/h10.jpg"><img src="a/h11.jpg">{bx("b0", 150, 560, 1730, 700, 60)}{bx("b3", 2260, 1770, 1740, 270, 60)}<img id="ink" src="a/ink.png"><div id="hlt"></div>{"".join(f'<div class="ring" id="rg{i}"></div>' for i in range(3))}</div></div><div class="top"></div>{steps}</div>
<div class="f" id="pw"><div id="ph"><img src="a/phone.png"></div></div>
<div class="f" id="fin" style="perspective:2600px;perspective-origin:50% 60%"><div id="fb" style="position:absolute;left:230px;top:730px;width:620px;height:880px;transform-style:preserve-3d"><div class="shd"></div><div class="edge" style="width:30px"></div><img src="a/cover.jpg" style="position:absolute;inset:0;width:620px;height:880px;border-radius:3px 6px 6px 3px"></div></div>
{cap3}{cap4}<div class="f" id="fl"></div></div>
<script>const tl=gsap.timeline({{paused:true}});{chr(10).join(js)}
window.__timelines={{main:tl}};tl.seek(0);</script></body></html>"""
    open(f"{W}/index.html", "w").write(html); json.dump(au, open(f"{W}/audio.json", "w")); print("html", TOTAL)

def page(p):
    b = p.chromium.launch(args=["--disable-gpu"]); g = b.new_page(viewport={"width": 1080, "height": 1920}); g.on("pageerror", lambda e: print("JS", e)); g.goto(f"file://{W}/index.html"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(1200); return b, g
def frames(a, b, every=1, out=None):                                      # one worker: frames a..b to a video part, or stills
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, g = page(p)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "11", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for k in range(a, b): g.evaluate(f"void window.__timelines.main.seek({k / FPS:.5f},false)"); enc.stdin.write(g.screenshot(type="jpeg", quality=94))
        enc.stdin.close(); enc.wait(); br.close()
def still(ts):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br, g = page(p)
        for x in ts: g.evaluate(f"void window.__timelines.main.seek({x},false)"); g.screenshot(path=f"{W}/st-{float(x):05.2f}.jpg", type="jpeg", quality=88)
        br.close()
def audio():
    n = int(TOTAL * SR); buf = np.zeros((n, 2), np.float32); ids = {"AR": "e33ve1", "WORD": "vn1tzz"}; cache = {}
    dec = lambda f, af: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *(["-af", af] if af else []), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    def lufs(f): return float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "apad=pad_dur=1,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
    for f, at, v, a, b in json.load(open(f"{W}/audio.json")):
        voice = f in ids or "/voice/" in f; f = os.path.join(ROOT, "audio", ids[f] + ".mp3") if f in ids else f
        if f not in cache: cache[f] = dec(f, f"volume={-18 - lufs(f):.1f}dB,alimiter=limit=0.95" if voice else None)
        x = cache[f][int(a * SR):int(b * SR) if b else None].copy(); r = min(400, len(x) // 2); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]
        i = int((at + a) * SR); j = min(n, i + len(x)); buf[i:j] += x[:j - i] * v
    bed = dec(os.path.join(ROOT, "brag-output-v6/composition/assets/sfx-gen/fountain.mp3"), "volume=6dB"); f = 2 * SR; loop = bed.copy(); r = np.linspace(0, 1, f)[:, None]
    while len(loop) < n: loop = np.concatenate([loop[:-f], loop[-f:] * (1 - r) + bed[:f] * r, bed[f:]])
    loop = loop[:n] * .1; loop[-SR:] *= np.linspace(1, .3, SR)[:, None]; buf += loop
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{W}/raw.wav"], input=buf.tobytes(), check=True)
    g = -16 - lufs(f"{W}/raw.wav"); sh("ffmpeg", "-v", "error", "-y", "-i", f"{W}/raw.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=false", f"{W}/mix.wav"); print("LUFS", lufs(f"{W}/mix.wav"))
def render(n=4):
    N = int(TOTAL * FPS); e = [N * i // n for i in range(n + 1)]; audio()
    ps = [subprocess.Popen([sys.executable, __file__, "part", str(e[i]), str(e[i + 1]), f"{W}/part{i}.mp4"]) for i in range(n)]; assert not any(p.wait() for p in ps)
    open(f"{W}/l.txt", "w").write("".join(f"file part{i}.mp4\n" for i in range(n)))
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", f"{W}/l.txt", "-i", f"{W}/mix.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{W}/salah-book.mp4"); print("done")
if __name__ == "__main__":
    c, *r = sys.argv[1:]
    {"assets": assets, "html": build, "audio": audio, "render": render, "still": lambda: still(r), "part": lambda: frames(int(r[0]), int(r[1]), out=r[2])}[c]()
