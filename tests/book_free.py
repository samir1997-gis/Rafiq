"""The book's free access until Eid (ramadan.html, where every printed code in "Understand Your Salah" goes):
  signed out it offers an account, and the sign-up carries the book; signed in it's claimed once and Day N's lines play
  (all 30 days); after Eid it asks for a plan, and a new scan gives only the ordinary week; the Quran is only ever the reciter; the wording says Eid, not week.

  python3 .claude/skills/webapp-testing/scripts/with_server.py \
    --server "python3 -m http.server 8765 >/dev/null 2>&1" --port 8765 -- python3 tests/book_free.py
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8765/"
CHROME = "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"
# a stand-in Supabase: the billing row lives in localStorage, claim_book works as in backend.sql, and sign-ups are recorded
FAKE = """
window.supabase = { createClient: () => {
  const L = localStorage, get = k => JSON.parse(L.getItem(k) || 'null'), inn = () => L.getItem('t_in') === '1';
  const session = { access_token: 't', expires_at: Date.now() / 1000 + 3600, user: { id: 'u1', email: 't@example.com', user_metadata: { source: {} }, last_sign_in_at: new Date().toISOString() } };
  const from = t => { const o = new Proxy(function(){}, { get: (_, k) => k === 'then' ? (res => Promise.resolve({ data: t === 'billing' ? get('t_row') : t === 'profiles' ? { onboarded: true } : null, error: null }).then(res)) : () => o }); return o; };
  return { from, rpc: async n => { if (n !== 'claim_book') return { data: null, error: null };
      if (L.getItem('t_down')) return { data: null, error: { message: 'down' } };
      L.setItem('t_claims', 1 + +(L.getItem('t_claims') || 0)); const r = get('t_row');
      if (!r.book_claimed_at) { r.book_claimed_at = new Date().toISOString(); r.trial_ends_at = '2027-03-10T23:59:00Z'; L.setItem('t_row', JSON.stringify(r)); } return { data: r.trial_ends_at, error: null }; },
    auth: { getSession: async () => ({ data: { session: inn() ? session : null } }), getUser: async () => ({ data: { user: inn() ? session.user : null } }),
      signUp: async a => { L.setItem('t_signup', JSON.stringify(a)); return { data: { session: null, user: {} }, error: null }; },
      signInWithPassword: async () => { L.setItem('t_in', '1'); return { data: { session }, error: null }; },
      onAuthStateChange: () => ({ data: { subscription: { unsubscribe() {} } } }), signOut: async () => ({}), updateUser: async () => ({}), resend: async () => ({}) } };
} };
"""

def main():
    ok = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None, args=["--autoplay-policy=no-user-gesture-required"])
        errs = []
        def visitor(signed=False, left=5, book=False, **kw):
            c = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block", **kw)
            c.route("**/@supabase/**", lambda r: r.fulfill(status=200, content_type="application/javascript", body=FAKE))
            c.route("https://fonts.**", lambda r: r.abort())
            c.route("**/functions/v1/**", lambda r: r.abort())
            c.add_init_script("""if(!localStorage.getItem('t_set')){ localStorage.setItem('t_set','1'); localStorage.setItem('rafiq_onboarded','u1');
              localStorage.setItem('t_row', JSON.stringify({ plan:null, status:null, trial_ends_at:new Date(Date.parse('2027-01-25T10:00:00Z')+%s*864e5).toISOString(), book_claimed_at:%s }));
              if(%s) localStorage.setItem('t_in','1'); }""" % (left, "'2027-01-01'" if book else "null", "true" if signed else "false"))
            p = c.new_page(); p.clock.install(time="2027-01-25T10:00:00Z"); p.on("pageerror", lambda e: errs.append(str(e))); return p
        ls = lambda p, k: p.evaluate("k=>localStorage.getItem(k)", k)
        # signed out
        p = visitor(); p.goto(BASE + "ramadan.html?day=3"); p.wait_for_selector("text=Create my free account")
        ok.append(("signed out: an account first, for Day 3, no lines", "Day 3" in p.inner_text("#book") and not p.query_selector(".ln")))
        shot = os.environ.get("SHOTS")
        if shot: p.screenshot(path=shot + "/r1.png")
        p.click("text=Create my free account"); p.wait_for_selector("#authForm")
        ok.append(("sign-up says free until Eid", "Free until Eid with your book" in p.inner_text(".freewk")))
        if shot: p.wait_for_timeout(900); p.screenshot(path=shot + "/r2.png")
        p.fill("#nm", "Test"); p.fill("input[type=email]", "t@example.com")
        for f in p.query_selector_all("input[type=password]"): f.is_visible() and f.fill("Str0ng!passw0rd-x")
        p.click("#authForm button[type=submit]"); p.wait_for_timeout(1500)
        ok.append(("…and the new account carries the book, and where it came from", '"book":true' in (ls(p, "t_signup") or "") and '"src":"book"' in (ls(p, "t_signup") or "")))
        # a sign-up with no book doesn't carry it
        q = visitor(); q.goto(BASE + "login.html?mode=signup"); q.wait_for_selector("#authForm")
        ok.append(("ordinary sign-up: still 7 days", "Free for 7 days" in q.inner_text(".freewk")))
        # an existing account whose week is over signs in: free until Eid, then back to Day 3
        p = visitor(left=-90); p.goto(BASE + "ramadan.html?day=3"); p.click("text=I already have an account"); p.wait_for_selector("#authForm")
        p.fill("input[type=email]", "t@example.com"); p.fill("input[type=password]", "Str0ng!passw0rd-x"); p.click("#authForm button[type=submit]")
        p.wait_for_url("**/ramadan.html?day=3"); p.wait_for_selector(".ln")
        t = p.inner_text("#book")
        ok.append(("an old account signs in: back to Day 3, free until Eid, 10 March", "Day 3" in t and "free for you until Eid, 10 March" in t and "سُبْحانَ رَبِّيَ الْأَعْلى" in t))
        if shot: p.screenshot(path=shot + "/r3.png")
        p.evaluate("(()=>{const o=RQ.speak; window.__s=[]; RQ.speak=(t,e,a,x)=>{__s.push([t,(x||{}).src||null]); }})()")
        p.click(".ln .go"); ok.append(("Play says the line, from a recording", p.evaluate("__s.length===1 && !!RQ.clipId(__s[0][0])")))
        p.goto(BASE + "dashboard.html"); p.wait_for_selector(".pstrip")
        ok.append(("Home says Free until Eid " + repr(p.inner_text(".pstrip span")), "Free until Eid" in p.inner_text(".pstrip")))
        p.goto(BASE + "ramadan.html?day=4"); p.wait_for_selector(".ln")
        ok.append(("claimed once, not at every scan", ls(p, "t_claims") == "1"))
        # all 30 days
        p.on("dialog", lambda d: d.dismiss()); bad = []; quiet = []
        for d in range(1, 31):
            p.goto(BASE + f"ramadan.html?day={d}"); p.wait_for_selector("#book h1"); n = len(p.query_selector_all(".ln"))
            if (n == 0) != (d == 30) or f"Day {d}" not in p.inner_text("#book h1"): bad.append((d, n))
            quiet += p.evaluate("fetch('audio/index.json').then(r=>r.json()).then(()=>new Promise(r=>setTimeout(r,60))).then(()=>[...DAYS[day]||[]].flatMap(([p,a,b])=>S.part(p).lines.slice(a,b+1)).filter(l=>!l.ref&&!RQ.clipId(l.ar)).map(l=>l.ar))")
        ok.append((f"all 30 days open with their lines {bad}", not bad))
        ok.append((f"every line that isn't Quran has a recording {quiet}", not quiet))
        # the Quran: no reciter, no voice
        p.goto(BASE + "ramadan.html?day=10"); p.wait_for_selector(".ln")
        p.evaluate("(()=>{window.__s=[]; RQ.speak=(t,e,a,x)=>__s.push((x||{}).src||null)})()"); p.click(".ln .go"); p.wait_for_timeout(400)
        ok.append(("Al-Fatiha with the reciter out of reach: says so, no other voice", p.evaluate("__s.length===0") and "can’t be reached" in p.inner_text(".ln")))
        p.evaluate("S.recitation=()=>({url:'https://x/1.mp3'})"); p.evaluate("S.needsRecitation=()=>false"); p.click(".ln .go"); p.wait_for_timeout(100)
        ok.append(("…with it, the reciter's own file", p.evaluate("__s[0]==='https://x/1.mp3'")))
        # after the month
        p = visitor(signed=True, left=-1, book=True); p.goto(BASE + "ramadan.html?day=3"); p.wait_for_selector("text=See plans")
        ok.append(("after Eid: choose a plan, no lines", "free Ramadan access has ended" in p.inner_text("#book") and not p.query_selector(".ln")))
        p.goto(BASE + "plans.html"); p.wait_for_timeout(800)
        ok.append(("…and Plans says it too", "free Ramadan access has ended" in p.inner_text("body")))
        # the server can't be reached: kept and claimed on the next page
        p = visitor(signed=True, left=5); p.goto(BASE + "terms.html"); p.evaluate("localStorage.setItem('t_down','1')"); p.goto(BASE + "ramadan.html?day=1"); p.wait_for_selector(".ln")
        waiting = ls(p, "rafiq_book"); p.evaluate("localStorage.removeItem('t_down')"); p.goto(BASE + "dashboard.html"); p.wait_for_timeout(1200)
        ok.append(("claim failed: tried again on the next page", waiting is not None and ls(p, "rafiq_book") is None and ls(p, "t_claims") == "1"))
        p = visitor(signed=True, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)"); p.goto(BASE + "ramadan.html"); p.wait_for_selector("text=Get the iPhone app")
        ok.append(("iPhone: the app is offered once the account is free", ls(p, "t_claims") == "1"))
        # after Eid (the clock moved on): the ordinary week, nothing claimed
        p = visitor(); p.clock.set_fixed_time("2027-04-01T10:00:00Z"); p.goto(BASE + "ramadan.html?day=3"); p.wait_for_selector("text=Create my free account")
        ok.append(("a new scan after Eid: the ordinary 7 days, no Eid offer", "free for 7 days" in p.inner_text("#book") and "Eid" not in p.inner_text("#book") and ls(p, "rafiq_book") is None))
        b.close()
    ok.append((f"no page errors {errs[:3]}", not errs))
    for n, g in ok: print(("ok   " if g else "FAIL ") + n)
    sys.exit(0 if all(g for _, g in ok) else 1)

if __name__ == "__main__":
    main()
