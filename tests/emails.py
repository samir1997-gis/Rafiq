"""Emails (#177):
  - every email renders: welcome (with the basics and Your salah), "2 days left", "last day", and the new
    "your free week has ended" with the plans (Your salah in Complete), a Choose a plan link and the refund line
  - "thank you for subscribing" (#178) gives the plan, monthly or yearly, the price and when the first payment is
    taken (the end of the free week, or today); the subscription is read the same from Stripe's older and newer formats
  - cancelling (#182): in the free week nothing is charged; within 14 days of the first payment (or a yearly one) it's
    refunded and ends now; a later monthly payment isn't refunded; each case has its email
  - the welcome email is asked for once per account: for a sign-up that arrives already confirmed (Google,
    Apple) as well as one that confirms by email later; never again after that
  The SQL part runs supabase/sql/backend.sql's billing and welcome sections on a throwaway Postgres, with
  pg_net's http_post stood in for by a table that records each call.

  python3 tests/emails.py          (needs Node 22 and Postgres 16: /usr/lib/postgresql/16/bin)
"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(__file__), "..")
BIN = "/usr/lib/postgresql/16/bin"

def render():
    d = tempfile.mkdtemp()
    shutil.copy(os.path.join(ROOT, "supabase/functions/_shared/emails.ts"), d)
    shutil.copy(os.path.join(ROOT, "supabase/functions/_shared/sub-info.ts"), d)
    open(os.path.join(d, "common.ts"), "w").write("export const SITE = 'https://rafiq-arabic.com';\n")
    open(os.path.join(d, "run.ts"), "w").write(
        "import { welcome, bookFree, trialSoon, trialLast, trialEnded, subscribed, cancelled, ownerAlert, text } from './emails.ts';\n"
        "import { subInfo, onCancel } from './sub-info.ts';\n"
        "const end = new Date('2026-10-08T09:00:00Z');\n"
        # a subscription in the free week, older API shape; and one charged at once, newer shape (period on the item)
        "const oldSub = { status: 'trialing', trial_end: Date.parse('2026-10-17T23:00:00Z') / 1000, current_period_end: 1,\n"
        "  items: { data: [{ price: { lookup_key: 'rafiq_essentials_monthly', unit_amount: 699, recurring: { interval: 'month' } } }] } };\n"
        "const newSub = { status: 'active', trial_end: null,\n"
        "  items: { data: [{ current_period_end: 2, price: { lookup_key: 'rafiq_complete_yearly', unit_amount: 7999, recurring: { interval: 'year' } } }] } };\n"
        "const a = subInfo(oldSub), b = subInfo(newSub);\n"
        "const all = { welcome: welcome('Sam Ali', end), soon: trialSoon('Sam', end), last: trialLast(null), ended: trialEnded('Sam'),\n"
        "  bWelcome: welcome('Sam', end, 'x'), bMonth: bookFree('Sam', end), bSoon: trialSoon('Sam', end, 'x'), bLast: trialLast('Sam', 'x'), bEnded: trialEnded('Sam', 'x'),\n"
        "  subTrial: subscribed('Sam', a.plan, a.interval, a.pence, a.firstCharge), subNow: subscribed('Sam', b.plan, b.interval, b.pence, b.firstCharge) };\n"
        # cancelling (#182): invoices paid N days before 'now'
        "const now = Date.parse('2026-11-10T12:00:00Z'), ago = (d) => Math.floor((now - d * 864e5) / 1000);\n"
        "const inv = (id, d, pence, reason = 'subscription_cycle') => ({ id, amount_paid: pence, billing_reason: reason, status_transitions: { paid_at: ago(d) } });\n"
        "const mon = { ...newSub, items: { data: [{ price: { lookup_key: 'rafiq_essentials_monthly', unit_amount: 699, recurring: { interval: 'month' } } }] } };\n"
        "const cancel = {\n"
        "  free: onCancel(oldSub, [inv('i0', 1, 0, 'subscription_create')], now).kind,\n"
        "  firstMonthly: onCancel(mon, [inv('i1', 3, 699)], now),\n"
        "  firstLate: onCancel(mon, [inv('i1', 20, 699)], now).kind,\n"
        "  secondMonthly: onCancel(mon, [inv('i2', 2, 699), inv('i1', 33, 699)], now).kind,\n"
        "  yearlyRenewal: onCancel(newSub, [inv('y2', 5, 7999), inv('y1', 370, 7999)], now),\n"
        "  planChange: onCancel(mon, [inv('u1', 2, 1199, 'subscription_update')], now),\n"
        "  again: onCancel(mon, [inv('i9', 2, 699)], now, true).kind,\n"
        "  withTopUp: onCancel(mon, [inv('u1', 1, 500, 'subscription_update'), inv('i1', 4, 699), inv('i0', 9, 0, 'subscription_create')], now) };\n"
        "Object.assign(all, { cFree: cancelled('Sam', 'essentials', 'free', { until: new Date('2026-10-17T23:00:00Z') }),\n"
        "  cRefund: cancelled('Sam', 'complete', 'refund', { pence: 1199 }),\n"
        "  cKeep: cancelled('Sam', 'essentials', 'keep', { until: new Date('2026-12-03T10:00:00Z'), askRefund: true }) });\n"
        "const who = { email: 'sam<x>@example.com', joined: new Date('2026-10-09T10:00:00Z'), studyDays: 7 };\n"
        "Object.assign(all, { oBuyNow: ownerAlert('bought', who, b.plan, b.interval, b.pence, { firstCharge: b.firstCharge }),\n"
        "  oBuyTrial: ownerAlert('bought', { ...who, studyDays: 1 }, a.plan, a.interval, a.pence, { firstCharge: a.firstCharge }),\n"
        "  oRefund: ownerAlert('cancelled', who, 'complete', 'month', 1199, { kind: 'refund' }),\n"
        "  oKeep: ownerAlert('cancelled', who, 'essentials', 'month', 699, { kind: 'keep', until: new Date('2026-12-03T10:00:00Z') }) });\n"
        "console.error(JSON.stringify({ a, b, cancel }));\n"
        "console.log(JSON.stringify(Object.fromEntries(Object.entries(all).map(([k, m]) => [k, { ...m, text: text(m.html) }]))));\n")
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", os.path.join(d, "run.ts")],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout), json.loads(r.stderr)

def sql_part():
    s = open(os.path.join(ROOT, "supabase/sql/backend.sql")).read()
    s = s[s.index("create table if not exists public.billing"):s.index("-- Free-week reminder emails")]
    return s.replace("create extension if not exists pg_net;", "")

SETUP = """
create schema auth; create schema net;
create role anon; create role authenticated;
create table auth.users (id uuid primary key, email text, created_at timestamptz default now(), email_confirmed_at timestamptz, raw_user_meta_data jsonb);
create function auth.uid() returns uuid language sql as 'select nullif(current_setting(''t.uid'', true), '''')::uuid';
create table net.calls (url text, body jsonb);
create function net.http_post(url text, body jsonb, params jsonb, headers jsonb) returns bigint
  language sql as 'insert into net.calls values (url, body) returning 1';
"""

def main():
    ok = []
    m, info = render()
    w, e = m["welcome"], m["ended"]
    ok.append(("welcome: mentions the basics and Your salah, and the free week's end date",
               "the basics" in w["html"] and "Your salah" in w["html"] and "Thursday 8 October" in w["html"]))
    ok.append(("ended: subject " + repr(e["subject"]), e["subject"] == "Your free week of Rafiq has ended"))
    ok.append(("ended: progress saved, Choose a plan → plans.html, refund line",
               "saved" in e["html"] and "https://rafiq-arabic.com/plans.html" in e["html"] and "14 days" in e["html"]))
    ok.append(("ended and 2-days-left: Complete lists Your salah", all("<b>Your salah</b> in full" in m[k]["html"] for k in ("ended", "soon"))))
    ok.append(("free until Eid with the book: every email says so, never week, with its date", all("free week" not in m[k]["subject"] + m[k]["html"] and "free Ramadan access" in m[k]["html"] for k in ("bWelcome", "bSoon", "bLast", "bEnded"))
               and m["bMonth"]["subject"] == "Rafiq is yours, free until Eid" and "Thursday 8 October" in m["bMonth"]["html"] and "Thursday 8 October" in m["bWelcome"]["html"]))
    a, b = info["a"], info["b"]
    ok.append(("subscription read: free week, Essentials monthly £6.99, first charge at the week's end " + str(a),
               a["plan"] == "essentials" and a["interval"] == "month" and a["pence"] == 699 and a["firstCharge"].startswith("2026-10-17T23")))
    ok.append(("subscription read (newer format): Complete yearly £79.99, charged now " + str(b),
               b["plan"] == "complete" and b["interval"] == "year" and b["pence"] == 7999 and b["firstCharge"] is None))
    st, sn = m["subTrial"], m["subNow"]
    ok.append(("thank you, in the free week: " + repr(st["subject"]),
               st["subject"] == "Thank you for subscribing to Rafiq Essentials" and "paid monthly" in st["html"] and "£6.99</b> a month" in st["html"]
               and "Sunday 18 October" in st["html"] and "free time ends" in st["html"] and "Settings → Your plan" in st["html"]))
    ok.append(("thank you, charged at once: yearly, £79.99, taken today",
               "paid yearly" in sn["html"] and "£79.99</b> a year" in sn["html"] and "has been taken today" in sn["html"]))
    c = info["cancel"]
    ok.append(("cancel in the free week: nothing to refund", c["free"] == "free"))
    ok.append(("cancel 3 days after the first monthly payment: £6.99 refunded", c["firstMonthly"]["kind"] == "refund" and c["firstMonthly"]["pence"] == 699))
    ok.append(("cancel 20 days after it: kept to the end, no refund", c["firstLate"] == "keep"))
    ok.append(("cancel 2 days after a second monthly payment: not refunded", c["secondMonthly"] == "keep"))
    ok.append(("cancel 5 days after a yearly renewal: £79.99 refunded", c["yearlyRenewal"]["kind"] == "refund" and c["yearlyRenewal"]["pence"] == 7999))
    ok.append(("first payment made by a plan change (the owner's test): refunded", c["planChange"]["kind"] == "refund" and c["planChange"]["pence"] == 1199))
    ok.append(("refunded before, subscribed again, cancelled within 14 days: no second refund", c["again"] == "keep"))
    ok.append(("first payment plus a plan-change top-up since: both refunded " + str(c["withTopUp"]["pence"]),
               c["withTopUp"]["kind"] == "refund" and c["withTopUp"]["pence"] == 1199))
    cf, cr, ck = m["cFree"], m["cRefund"], m["cKeep"]
    ok.append(("cancelled email, free week: won't be charged, until Sunday 18 October",
               cf["subject"] == "You’ve cancelled Rafiq Essentials" and "won’t be charged" in cf["html"] and "Sunday 18 October" in cf["html"]))
    ok.append(("cancelled email, refunded: £11.99, ended, choose a plan again",
               "refunded £11.99" in cr["html"] and "plan has ended" in cr["html"] and "plans.html" in cr["html"]))
    ok.append(("cancelled email, kept: until 3 December, resume in Settings, reply for a refund if it failed",
               "Thursday 3 December" in ck["html"] and "settings.html" in ck["html"] and "reply to this email" in ck["html"]))
    ob, ot, orf, ok2 = m["oBuyNow"], m["oBuyTrial"], m["oRefund"], m["oKeep"]
    ok.append(("owner alert, bought yearly now: subject, email escaped, taken today, joined and studied days",
               ob["subject"] == "[Rafiq] New subscriber: Rafiq Complete, £79.99 a year" and "sam&lt;x&gt;@example.com" in ob["html"]
               and "taken today" in ob["html"] and "Friday 9 October" in ob["html"] and "studied on 7 days" in ob["html"]))
    ok.append(("owner alert, bought in the free week: first payment when it ends, 1 day",
               "First payment on <b>Sunday 18 October</b>" in ot["html"] and "studied on 1 day." in ot["html"]))
    ok.append(("owner alert, cancelled: refunded £11.99 / keeps it until 3 December",
               orf["subject"].startswith("[Rafiq] Cancelled: Rafiq Complete") and "refunded £11.99" in orf["html"]
               and "until <b>Thursday 3 December</b>" in ok2["html"]))
    ok.append(("every email has a plain-text copy, no template leftovers",
               all(x["text"] and "${" not in x["html"] + x["text"] for x in m.values())))

    d = tempfile.mkdtemp(); os.chmod(d, 0o777)
    pg = ["sudo", "-u", "postgres"] if os.geteuid() == 0 else []
    run = lambda *a: subprocess.run(pg + list(a), check=True, capture_output=True, text=True)
    run(BIN + "/initdb", "-D", d + "/data", "-A", "trust")
    run(BIN + "/pg_ctl", "-D", d + "/data", "-l", d + "/log", "-o", f"-k {d} -p 54330 -c listen_addresses=''", "-w", "start")
    try:
        psql = lambda q: run("psql", "-h", d, "-p", "54330", "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-At", "-c", q).stdout.strip()
        psql(SETUP); psql(sql_part())
        psql("insert into private.config values ('emails_url', 'https://x/functions/v1/emails'), ('hook_secret', 's')")
        calls = lambda: [json.loads(r) for r in psql("select body from net.calls").splitlines()]
        g, e1 = "00000000-0000-0000-0000-00000000000a", "00000000-0000-0000-0000-00000000000b"
        psql(f"insert into auth.users (id, email, email_confirmed_at) values ('{g}', 'g@example.com', now())")   # Google
        c = calls()
        ok.append(("Google sign-up (arrives confirmed): welcome asked for once", c == [{"kind": "welcome", "user_id": g}]))
        ok.append(("…and its billing row with the free week is there",
                   psql(f"select trial_ends_at::date - created_at::date from public.billing b join auth.users u on u.id = b.user_id where b.user_id = '{g}'") == "7"))
        psql(f"insert into auth.users (id, email) values ('{e1}', 'e@example.com')")                          # email sign-up
        ok.append(("email sign-up: nothing until confirmed", len(calls()) == 1))
        psql(f"update auth.users set email_confirmed_at = now() where id = '{e1}'")
        ok.append(("…confirmed: welcome asked for", calls()[-1] == {"kind": "welcome", "user_id": e1} and len(calls()) == 2))
        psql(f"update auth.users set email_confirmed_at = now() + interval '1 minute' where id in ('{g}', '{e1}')")
        ok.append(("confirming again: no second welcome", len(calls()) == 2))
        # free until Eid with the book (claim_book): the end of 10 March 2027, however early; nothing after it
        ok.append(("book: free to the end of 10 March 2027", psql("select private.book_ends() at time zone 'Europe/London'") == "2027-03-10 23:59:00"))
        # the clock can't be moved, so Eid is: a year ahead of today for the claims, then into the past
        eid = lambda t: psql(f"create or replace function private.book_ends() returns timestamptz language sql stable as $$ select date_trunc('day', now()) + interval '{t}' $$")
        eid("300 days")
        k = "00000000-0000-0000-0000-00000000000c"
        psql(f"insert into auth.users (id, email, raw_user_meta_data) values ('{k}', 'k@example.com', '{{\"book\": true}}')")
        full = lambda u: psql(f"select trial_ends_at = private.book_ends() from public.billing where user_id = '{u}'")
        ok.append(("book: an email sign-up from the code is free until Eid; others have the week", full(k) == "t" and psql(f"select book_claimed_at is null from public.billing where user_id = '{e1}'") == "t"))
        claim_as = lambda u: psql(f"set t.uid = '{u}'; set role authenticated; select public.claim_book()")
        psql("grant usage on schema auth to authenticated")
        psql(f"update public.billing set trial_ends_at = now() - interval '60 days', trial_ended_sent_at = now() where user_id = '{g}'")
        claim_as(g)
        ok.append(("book: an old account whose week ended is free until Eid, its reminders start again, and one email", full(g) == "t"
                   and psql(f"select trial_ended_sent_at is null from public.billing where user_id = '{g}'") == "t" and calls()[-1] == {"kind": "book", "user_id": g}))
        psql(f"update public.billing set trial_ends_at = now() - interval '1 day' where user_id = '{g}'"); n0 = len(calls()); claim_as(g)
        ok.append(("book: scanning again after it ends gives nothing more", psql(f"select trial_ends_at < now() from public.billing where user_id = '{g}'") == "t" and len(calls()) == n0))
        psql(f"update public.billing set trial_ends_at = '2036-01-01' where user_id = '{e1}'"); claim_as(e1)
        ok.append(("book: never shortens what an account already has", psql(f"select trial_ends_at::date from public.billing where user_id = '{e1}'") == "2036-01-01"))
        eid("-1 day"); h = "00000000-0000-0000-0000-00000000000d"
        psql(f"insert into auth.users (id, email, raw_user_meta_data) values ('{h}', 'h@example.com', '{{\"book\": true}}')"); n1 = len(calls()); claim_as(h)
        ok.append(("book: after Eid, the ordinary week and nothing claimed", psql(f"select (trial_ends_at::date - now()::date) || ' ' || (book_claimed_at is null) from public.billing where user_id = '{h}'") == "7 true" and len(calls()) == n1))
        no = lambda q: subprocess.run(pg + ["psql", "-h", d, "-p", "54330", "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-c", q], capture_output=True).returncode != 0
        ok.append(("book: not without signing in", no("set role anon; select public.claim_book()") and no("set role authenticated; select public.claim_book()")))
        # the webhook's claim: update … where col is null or col <> id, returning; a repeat of the same event claims nothing
        claim = lambda col, id: psql(f"update public.billing set {col} = '{id}' where user_id = '{g}' and ({col} is null or {col} <> '{id}') returning user_id").split("\n")[0].replace("UPDATE 0", "")
        ok.append(("thank-you email: the first event claims it, the same event again doesn't, a new subscription does",
                   claim("subscribed_email_sub", "sub_1") == g and claim("subscribed_email_sub", "sub_1") == "" and claim("subscribed_email_sub", "sub_2") == g))
        ok.append(("cancellation email: once per cancellation", claim("cancel_email_for", "sub_1:100") == g and claim("cancel_email_for", "sub_1:100") == ""
                   and claim("cancel_email_for", "sub_1:200") == g))
        ok.append(("the columns that stop repeat emails exist", psql("select count(*) from information_schema.columns where table_name = 'billing' and column_name in "
                   "('trial_ended_sent_at', 'subscribed_email_sub', 'cancel_email_for', 'refunded_at')") == "4"))
    finally:
        run(BIN + "/pg_ctl", "-D", d + "/data", "-m", "fast", "stop")
    for name, good in ok: print(("ok   " if good else "FAIL ") + name)
    sys.exit(0 if all(g for _, g in ok) else 1)

if __name__ == "__main__":
    main()
