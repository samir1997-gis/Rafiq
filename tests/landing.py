"""The landing page (index.html, #176):
  - "What's inside" is three compact tiles (#210): one under another on a phone, 3 across on a computer; a tap opens one (and closes it)
  - on a computer, hovering a box lifts it, and a tile's detail drops down over the row below (nothing moves)
  - sections fade in as they're scrolled to, and every one ends up visible; the numbers count up to the real values
  - with reduced motion, everything is there at once, nothing moves
  - no sideways scroll on a phone, no page errors
  - "Start your free week" goes to Create account, with "no card" right under it on the first screen; the pricing says it too (#200)
  - on a phone, once the top button has scrolled away, a bar keeps "Start your free week" on screen, except over the
    taster and the pricing box; never on a computer (#210)

  python3 .claude/skills/webapp-testing/scripts/with_server.py \
    --server "python3 -m http.server 8765 >/dev/null 2>&1" --port 8765 -- python3 tests/landing.py
  SHOTS=dir to save screenshots.
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8765/"
CHROME = "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"
SHOTS = os.environ.get("SHOTS")

def page_for(b, errors, **kw):
    c = b.new_context(**kw)
    c.route("**/@supabase/**", lambda r: r.abort()); c.route("https://fonts.googleapis.com/**", lambda r: r.abort())
    p = c.new_page(); p.on("pageerror", lambda e: errors.append(str(e)))
    return c, p

def scroll_through(p):
    h = p.evaluate("document.body.scrollHeight")
    for y in range(0, h + 800, 400):
        p.mouse.wheel(0, 400); p.wait_for_timeout(60)
    p.wait_for_timeout(900)

def main():
    ok, errors = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None)

        # phone
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844}, has_touch=True)
        p.goto(BASE + "index.html"); p.wait_for_timeout(600)
        ok.append(("phone: no sideways scroll", p.evaluate("document.documentElement.scrollWidth") <= 390))
        cta = p.locator(".hero .cta .btn:visible")   # the App Store button shows only on iPhone
        ok.append(("one button at the top, to the first lesson (account at the end)", cta.count() == 1 and cta.get_attribute("href") == "onboarding.html?guest=1"))
        nc = p.evaluate("(() => { const r = document.querySelector('.nocard').getBoundingClientRect(); return [r.bottom, document.querySelector('.nocard').textContent]; })()")
        ok.append(("'no card' right under it, on the first screen of a short in-app browser (bottom %dpx)" % nc[0], nc[0] < 664 and "no card" in nc[1]))
        # the bar that keeps the button in reach (#210)
        on = lambda: p.evaluate("document.getElementById('stick').classList.contains('on')")
        at = lambda sel: (p.evaluate(f"document.querySelector('{sel}').scrollIntoView({{block:'center'}})"), p.wait_for_timeout(500))
        p.evaluate("scrollTo(0,0)"); p.wait_for_timeout(400); top_off = not on()
        at(".steps"); mid_on = on()
        bar = p.evaluate("(() => { const r = document.getElementById('stick').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; })()")
        go = p.get_attribute("#stick .btn", "href")
        at("#taster .tst-card"); taster_off = not on()
        at("#pricing .freeweek"); pricing_off = not on()
        ok.append(("phone: no bar at the top; after scrolling past the button it's there, at the bottom, to Create account (%s)" % bar,
                   top_off and mid_on and abs(bar[1] - bar[2]) < 2 and go == "onboarding.html?guest=1"))
        ok.append(("…and it steps aside over the taster and the pricing box", taster_off and pricing_off))
        p.evaluate("scrollTo(0,0)")
        ok.append(("the pricing starts with the free week, no card", "no card" in p.inner_text("#pricing .freeweek")
                   and p.get_attribute("#pricing .freeweek a", "href") == "onboarding.html?guest=1"))
        hidden = p.evaluate("[...document.querySelectorAll('.reveal')].filter(e => getComputedStyle(e).opacity === '0').length")
        ok.append(("phone: sections further down wait to fade in (%d)" % hidden, hidden > 5))
        cols = p.evaluate("getComputedStyle(document.querySelector('.tiles')).gridTemplateColumns.split(' ').length")
        ok.append(("phone: 3 tiles, one under another", p.locator(".tile").count() == 3 and cols == 1))
        scroll_through(p)
        left = p.evaluate("[...document.querySelectorAll('.reveal')].filter(e => getComputedStyle(e).opacity !== '1').length")
        ok.append(("phone: after scrolling, everything is visible (%d left)" % left, left == 0))
        ok.append(("phone: the numbers count up to 12 and 785", p.evaluate("[...document.querySelectorAll('[data-count]')].map(b => b.textContent).join(',')") == "12,785"))
        t = p.locator(".tile").nth(0); t.scroll_into_view_if_needed()
        closed = t.evaluate("e => e.querySelector('.more > span').getBoundingClientRect().height")
        t.tap(); p.wait_for_timeout(450)
        opened = t.evaluate("e => e.querySelector('.more > span').getBoundingClientRect().height")
        ok.append(("phone: tapping Your salah opens its detail (%d → %dpx)" % (closed, opened), closed < 2 and opened > 30 and t.get_attribute("aria-expanded") == "true"))
        t.tap(); p.wait_for_timeout(450)
        ok.append(("phone: tapping again closes it", t.get_attribute("aria-expanded") == "false"))
        p.locator(".note summary").first.tap(); p.wait_for_timeout(200)
        ok.append(("phone: Good to know folds open", p.evaluate("document.querySelector('.note').open")))
        if SHOTS: p.evaluate("window.scrollTo(0,0)"); p.wait_for_timeout(300); p.screenshot(path=SHOTS + "/landing-phone.png", full_page=True)
        c.close()

        # computer
        c, p = page_for(b, errors, viewport={"width": 1280, "height": 800})
        p.goto(BASE + "index.html"); p.wait_for_timeout(600); scroll_through(p)
        cols = p.evaluate("getComputedStyle(document.querySelector('.tiles')).gridTemplateColumns.split(' ').length")
        ok.append(("computer: 3 tiles across", cols == 3))
        ok.append(("computer: no bar at the bottom (the button is easy to reach)", p.evaluate("getComputedStyle(document.getElementById('stick')).display") == "none"))
        t = p.locator(".tile").nth(1); t.scroll_into_view_if_needed(); p.wait_for_timeout(300)
        box = t.bounding_box(); p.mouse.move(box["x"] + 30, box["y"] + 30); p.wait_for_timeout(500)
        lift = p.evaluate("(() => { const m = getComputedStyle(document.querySelectorAll('.tile')[1]).transform; return m === 'none' ? 0 : new DOMMatrix(m).m42; })()")
        more = t.evaluate("e => e.querySelector('.more').getBoundingClientRect().height")
        below = p.locator("#how-section").bounding_box()["y"]
        p.mouse.move(5, 5); p.wait_for_timeout(450)
        moved = abs(p.locator("#how-section").bounding_box()["y"] - below)
        ok.append(("computer: hovering a tile lifts it (%.1fpx) and shows its detail (%dpx) without moving what's below (%dpx)" % (lift, more, moved),
                   lift < -2 and more > 30 and moved < 1))
        pl = p.locator(".plan.best"); pl.scroll_into_view_if_needed(); bb = pl.bounding_box(); p.mouse.move(bb["x"] + 60, bb["y"] + 60); p.wait_for_timeout(450)
        glow = p.evaluate("getComputedStyle(document.querySelector('.plan.best')).boxShadow")
        ok.append(("computer: hovering a plan lifts it with a glow", glow != "none"))
        if SHOTS:
            p.evaluate("window.scrollTo(0, document.querySelector('.tiles').getBoundingClientRect().top + scrollY - 120)"); p.wait_for_timeout(300)
            t.hover(); p.wait_for_timeout(500); p.screenshot(path=SHOTS + "/landing-desktop.png")
        c.close()

        # reduced motion
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        p.goto(BASE + "index.html"); p.wait_for_timeout(400)
        left = p.evaluate("[...document.querySelectorAll('.reveal')].filter(e => getComputedStyle(e).opacity !== '1').length")
        ok.append(("reduced motion: everything there at once", left == 0 and not p.evaluate("document.documentElement.classList.contains('js-motion')")))
        c.close()

        # where they came from (#186): a tagged link is kept on the first visit and not replaced by later ones
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844})
        p.goto(BASE + "index.html?utm_source=TikTok&utm_campaign=meet-rafiq"); p.wait_for_timeout(200)
        first = p.evaluate("JSON.parse(localStorage.getItem('rafiq_src'))")
        p.goto(BASE + "login.html?utm_source=instagram"); p.wait_for_timeout(200)
        kept = p.evaluate("JSON.parse(localStorage.getItem('rafiq_src'))")
        ok.append(("a tagged link is kept on the first visit (%s), not replaced by a later one" % first,
                   first and first["src"] == "tiktok" and first["campaign"] == "meet-rafiq" and kept == first))
        c.close()
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844})
        p.goto(BASE + "index.html"); p.wait_for_timeout(200)
        ok.append(("no tag and no other site: direct", p.evaluate("JSON.parse(localStorage.getItem('rafiq_src')).src") == "direct"))
        ok.append(("a test copy (here localhost; also raw.githack.com previews) isn't counted: no beacon", p.locator("script[src*='cloudflareinsights']").count() == 0))
        c.close()
        # the real site: rafiq-arabic.com served from this folder
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844})
        c.route("https://rafiq-arabic.com/**", lambda r: r.fulfill(path=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                (r.request.url.split("rafiq-arabic.com/")[1].split("?")[0] or "index.html"))))
        c.route("https://static.cloudflareinsights.com/**", lambda r: r.abort())
        p.goto("https://rafiq-arabic.com/"); p.wait_for_timeout(300)
        ok.append(("an ordinary visitor on rafiq-arabic.com is counted (the beacon loads)", p.locator("script[src*='cloudflareinsights']").count() == 1))
        c.close()
        # the short bio links: rafiq-arabic.com/ig and /tt land on the home page, tagged
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844})
        p.goto(BASE + "tt/?utm_campaign=givenup"); p.wait_for_url("**/?utm_source=tiktok*"); p.wait_for_timeout(200)
        tt = p.evaluate("JSON.parse(localStorage.getItem('rafiq_src'))")
        c.close()
        c, p = page_for(b, errors, viewport={"width": 390, "height": 844})
        p.goto(BASE + "ig/"); p.wait_for_url("**/?utm_source=instagram*"); p.wait_for_timeout(200)
        ig = p.evaluate("JSON.parse(localStorage.getItem('rafiq_src'))")
        ok.append(("short links /ig and /tt land on the home page as instagram and tiktok (%s, %s)" % (ig, tt),
                   ig["src"] == "instagram" and tt["src"] == "tiktok" and tt["campaign"] == "givenup" and p.locator(".tile").count() > 0))
        c.close()
        b.close()
    ok.append(("no page errors " + "; ".join(e[:120] for e in errors[:3]), not errors))
    for name, good in ok: print(("ok   " if good else "FAIL ") + name)
    sys.exit(0 if all(g for _, g in ok) else 1)

if __name__ == "__main__":
    main()
