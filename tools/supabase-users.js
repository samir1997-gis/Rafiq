/* supabase-users.js — list recent accounts, or delete chosen ones (Management API,
   secret SUPABASE_ACCESS_TOKEN). Run by the "Supabase users" GitHub Action.
   The repo is public, so Action logs are public: emails are always masked.

     node tools/supabase-users.js list [days]      accounts created in the last N days (default 3)
     node tools/supabase-users.js trials           who's on a plan, free-week days left and last study day for every account (read only)
     node tools/supabase-users.js billing-test     billing rows with Stripe details (read only)
     node tools/supabase-users.js billing-check    each billing row next to what Stripe itself says (needs STRIPE_SECRET_KEY; read only)
     node tools/supabase-users.js billing-clear-test CLEAR-TEST-BILLING   empty them, when going live (#70)
     node tools/supabase-users.js active [days]    how many people studied each day, last N days (default 14; read only)
     node tools/supabase-users.js sources [days]   where people who joined in the last N days came from (default 30; read only)
     node tools/supabase-users.js visits [days]    website visits from Cloudflare Web Analytics: by day, referrer, country, page, device
                                                   (default 7; needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID; read only)
     node tools/supabase-users.js thank-preview    new learners (joined in the last 7 days, studied on 3+ days) who'd get the thank-you (read only)
     node tools/supabase-users.js thank SEND-THANKS   add 14 days to their free week and send Samir's thank-you email (needs RESEND_API_KEY)
     node tools/supabase-users.js extend-trial 'id [months] [quiet]'   free trial ends 2 months (or N) from now, or later if it already does; sends the thank-you with the end date (needs RESEND_API_KEY), unless 'quiet'
     node tools/supabase-users.js mail-test        send one test email to support@rafiq-arabic.com (is forwarding working?)
     node tools/supabase-users.js make-admin id    let this account open the owner dashboard (admin.html)
     node tools/supabase-users.js team             the team's own accounts (admin) and their access (read only)
     node tools/supabase-users.js make-free id     free use for a team account: Complete until 2099
     node tools/supabase-users.js review-account   the App Store / Google Play reviewer's account (#352): review@rafiq-arabic.com,
                                                   confirmed, set up, Complete free; its password is the secret REVIEW_PASSWORD
                                                   (never printed: these logs are public). Run again to change the password.
     node tools/supabase-users.js delete id1,id2   delete these accounts (max 5) and their rows
     node tools/supabase-users.js reset-progress id   start this one account again from the beginning: its progress
                                                   rows go; the account, billing, onboarding answers and settings stay
     node tools/supabase-users.js reset-preview    who a beta reset would wipe (changes nothing)
     node tools/supabase-users.js reset RESET-BETA wipe progress + onboarding answers for them
     node tools/supabase-users.js signout SIGN-OUT-ALL  end every session on every device
                                                   (with SIGN_IN_AGAIN_BEFORE in auth.js)

   The beta reset keeps accounts that were created or onboarded today (UK time):
   they've already seen the current app. For everyone else it deletes their rows
   in every table with a user_id (progress, profile = onboarding answers, …)
   except 'settings', whose migrated_v2 flag stops old browser data re-importing. */
const REF = 'gaajfahtrbdybjuunfhe';
const TOKEN = process.env.SUPABASE_ACCESS_TOKEN;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

async function sql(query) {
  const r = await fetch(`https://api.supabase.com/v1/projects/${REF}/database/query`, {
    method: 'POST', headers: { Authorization: `Bearer ${TOKEN}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }) });
  const t = await r.text();
  if (!r.ok) { console.error(`query failed: ${r.status} ${t.slice(0, 300)}`); process.exit(1); }
  return JSON.parse(t);
}
// yo***7+te***@gm***.com
const mask = e => { const [u, d = ''] = String(e || '').split('@'); const [dn, ...tld] = d.split('.');
  const m = s => s.length <= 2 ? s[0] + '*' : s.slice(0, 2) + '***' + s.slice(-1);
  return u.split('+').map(m).join('+') + '@' + m(dn || '') + (tld.length ? '.' + tld.join('.') : ''); };

// public tables with a user_id column (progress etc.), so a deleted account leaves nothing behind
async function userTables() {
  return (await sql(`select table_name from information_schema.columns
                     where table_schema='public' and column_name='user_id'`)).map(r => r.table_name);
}

(async () => {
  if (!TOKEN) { console.error('SUPABASE_ACCESS_TOKEN is not set'); process.exit(1); }
  const [cmd, arg] = process.argv.slice(2);
  if (cmd === 'app-email') {     // the App Store launch email (tools/send-app-email.js), run from here because this workflow is on main:
    // arg "test" (the team's own accounts) | "all-preview" | "all SEND-TO-ALL"
    const r = require('child_process').spawnSync('node', [require('path').join(__dirname, 'send-app-email.js'), ...String(arg || 'test').trim().split(/\s+/)], { stdio: 'inherit' });
    process.exit(r.status || 0);
  }
  if (cmd === 'list') {
    const days = Math.max(1, Math.min(60, parseInt(arg, 10) || 3));
    const tables = await userTables();
    const rows = await sql(`select id, email, created_at, email_confirmed_at, last_sign_in_at from auth.users
                            where created_at > now() - interval '${days} days' order by created_at`);
    const total = (await sql('select count(*)::int as n from auth.users'))[0].n;
    console.log(`${total} accounts in total; ${rows.length} created in the last ${days} day(s):`);
    for (const u of rows) {
      let n = 0;
      for (const t of tables) n += (await sql(`select count(*)::int as n from public."${t}" where user_id='${u.id}'`))[0].n;
      console.log(`${u.id}  ${mask(u.email)}  created ${u.created_at.slice(0, 16)}  ` +
                  `confirmed ${u.email_confirmed_at ? 'yes' : 'no'}  last sign-in ${(u.last_sign_in_at || '—').slice(0, 16)}  rows ${n}`);
    }
    return;
  }
  if (cmd === 'active') {
    // who's actually studying: an 's:<YYYY-MM-DD>' progress row is a day someone finished a lesson step,
    // a review or a scene (UTC dates, written by the app). Counts only, plus masked emails.
    const days = Math.max(1, Math.min(60, parseInt(arg, 10) || 14));
    const total = (await sql('select count(*)::int as n from auth.users'))[0].n;
    const perDay = await sql(`select substr(item_id, 3) as day, count(distinct user_id)::int as n from public.item_progress
                              where item_id like 's:%' and substr(item_id, 3) >= to_char(current_date - ${days - 1}, 'YYYY-MM-DD')
                              group by 1 order by 1`);
    const within = async d => (await sql(`select count(distinct user_id)::int as n from public.item_progress where item_id like 's:%'
                              and substr(item_id, 3) >= to_char(current_date - ${d - 1}, 'YYYY-MM-DD')`))[0].n;
    const signedIn = (await sql(`select count(*)::int as n from auth.users where last_sign_in_at > now() - interval '7 days'`))[0].n;
    console.log(`${total} accounts. Studied today: ${await within(1)} · last 7 days: ${await within(7)} · last 30 days: ${await within(30)}` +
                ` · signed in during the last 7 days: ${signedIn}`);
    console.log(`\nPeople who studied, each day (UTC), last ${days} days:`);
    const n = Object.fromEntries(perDay.map(r => [r.day, r.n]));
    for (let i = days - 1; i >= 0; i--) { const d = new Date(Date.now() - i * 864e5).toISOString().slice(0, 10); console.log(`${d}  ${n[d] || 0}`); }
    const people = await sql(`select u.email, count(*)::int as days, max(substr(p.item_id, 3)) as last, min(u.created_at)::date::text as joined
                              from public.item_progress p join auth.users u on u.id = p.user_id
                              where p.item_id like 's:%' and substr(p.item_id, 3) >= to_char(current_date - ${days - 1}, 'YYYY-MM-DD')
                              group by u.email order by days desc, last desc`);
    console.log(`\n${people.length} people studied in the last ${days} days:`);
    people.forEach(p => console.log(`${mask(p.email)}  studied on ${p.days} day(s), last ${p.last}, joined ${p.joined}`));
    return;
  }
  if (cmd === 'mail-test') {   // is support@ forwarding working? Sends one test from the app's sender to support@rafiq-arabic.com
    if (!process.env.RESEND_API_KEY) { console.error('RESEND_API_KEY is not set'); process.exit(1); }
    const at = new Date().toISOString().slice(0, 16).replace('T', ' ');
    const r = await fetch('https://api.resend.com/emails', { method: 'POST',
      headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ from: 'Rafiq <hello@contact.rafiq-arabic.com>', to: ['support@rafiq-arabic.com'],
                             subject: `Forwarding test ${at} UTC`, text: `If this reached your inbox, support@rafiq-arabic.com forwarding works. Sent ${at} UTC.` }) });
    console.log(`test to support@rafiq-arabic.com at ${at} UTC: ${r.status} ${(await r.text()).slice(0, 200)}`);
    return;
  }
  if (cmd === 'extend-trial') {
    // one account, chosen by id (emails stay out of the public Action inputs): free trial runs to 'months' from now
    // (never shorter than it already was), reminders cleared so they come at the new end, then Samir's thank-you with the date.
    const [id, m, q] = String(arg || '').trim().split(/[\s,]+/), months = Math.max(1, Math.min(12, parseInt(m, 10) || 2)), quiet = q === 'quiet';
    if (!UUID.test(id || '')) { console.error('give the account id and months, e.g. "<id> 2"'); process.exit(1); }
    if (!quiet && !process.env.RESEND_API_KEY) { console.error('RESEND_API_KEY is not set'); process.exit(1); }
    const u = (await sql(`select email, coalesce(raw_user_meta_data->>'full_name', raw_user_meta_data->>'name', '') as name from auth.users where id = '${id}'`))[0];
    if (!u) { console.error('no account with that id'); process.exit(1); }
    const b = await sql(`update public.billing set trial_ends_at = greatest(trial_ends_at, now() + interval '${months} months'),
                         trial_soon_sent_at = null, trial_last_sent_at = null, trial_ended_sent_at = null, updated_at = now()
                         where user_id = '${id}'
                         returning to_char(trial_ends_at at time zone 'Europe/London', 'FMDD FMMonth YYYY') as ends, status`);
    if (!b.length) { console.error('that account has no billing row; nothing changed'); process.exit(1); }
    const end = b[0].ends, first = (u.name.trim().split(/\s+/)[0] || '').replace(/[<>&"]/g, '');
    console.log(`${mask(u.email)}  plan status ${b[0].status || 'none'}  free trial now ends ${end}`);
    if (quiet) { console.log('no email sent'); return; }
    const hi = first ? `Hi ${first},` : 'Hi there,';
    const paras = [`I'm Samir, and I made Rafiq. I just wanted to say a huge thank you for your support. It genuinely means a lot this early on.`,
      `As a thank you, I've extended your free trial of Rafiq Complete: it now runs until ${end}. No strings attached, and there's nothing you need to do.`,
      `If there's anything you'd like Rafiq to do better, just hit reply and tell me. I read every message.`];
    const text = [hi, ...paras, 'Thanks again,\nSamir'].join('\n\n');
    const html = `<div style="font-family:Georgia,serif;font-size:16px;line-height:1.6;color:#17262B;max-width:560px">` +
      [hi, ...paras].map(t => `<p>${t}</p>`).join('') + `<p>Thanks again,<br>Samir</p></div>`;
    const r = await fetch('https://api.resend.com/emails', { method: 'POST',
      headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ from: 'Samir from Rafiq <hello@contact.rafiq-arabic.com>', to: [u.email], reply_to: 'support@rafiq-arabic.com',
                             subject: 'Thank you, and your extended free trial', html, text }) });
    console.log(`email ${r.ok ? 'sent' : 'FAILED ' + r.status + ' ' + (await r.text()).slice(0, 200)}`);
    return;
  }
  if (cmd === 'thank-preview' || cmd === 'thank') {
    // the owner's thank-you to new regular learners (8 Oct 2026): joined in the last 7 days and studied on 3+ days.
    // 'thank' adds 14 days to their free week, clears the trial reminders so they come at the new end, and sends the email.
    if (cmd === 'thank' && arg !== 'SEND-THANKS') { console.error('type SEND-THANKS to send'); process.exit(1); }
    const people = await sql(`select u.id, u.email, coalesce(u.raw_user_meta_data->>'full_name', u.raw_user_meta_data->>'name', '') as name,
                                count(distinct substr(p.item_id, 3))::int as days, b.trial_ends_at, b.status
                              from auth.users u join public.item_progress p on p.user_id = u.id and p.item_id like 's:%'
                                left join public.billing b on b.user_id = u.id
                              where u.created_at > now() - interval '7 days' and substr(p.item_id, 3) >= to_char(current_date - 6, 'YYYY-MM-DD')
                                and b.trial_ends_at < u.created_at + interval '10 days'   -- not already thanked (their free week was extended)
                              group by u.id, u.email, name, b.trial_ends_at, b.status having count(distinct substr(p.item_id, 3)) >= 3`);
    console.log(`${people.length} new learner(s) who studied on 3+ days:`);
    for (const u of people) {
      const first = (u.name.trim().split(/\s+/)[0] || '').replace(/[<>&"]/g, '');
      console.log(`  ${mask(u.email)}  studied on ${u.days} days  free week ends ${String(u.trial_ends_at).slice(0, 10)}  plan status ${u.status || 'none'}`);
      if (cmd !== 'thank') continue;
      if (!process.env.RESEND_API_KEY) { console.error('RESEND_API_KEY is not set'); process.exit(1); }
      await sql(`update public.billing set trial_ends_at = greatest(trial_ends_at, now()) + interval '14 days',
                 trial_soon_sent_at = null, trial_last_sent_at = null, updated_at = now() where user_id = '${u.id}'`);
      const paras = [`I'm Samir, and I made Rafiq. I noticed you've been coming back to practise this week, and I just wanted to say thank you. It genuinely means a lot this early on.`,
        `Could I ask a small favour? Just hit reply and tell me how you're finding it: what you like, what's confusing, anything you wish it did. Even one line helps.`,
        `And as a thank you for being one of our first learners, I've already added two extra weeks of Rafiq Complete to your account, free. No strings attached.`];
      const hi = first ? `Hi ${first},` : 'Hi there,';
      const text = [hi, ...paras, 'Thanks again,\nSamir'].join('\n\n');
      const html = `<div style="font-family:Georgia,serif;font-size:16px;line-height:1.6;color:#17262B;max-width:560px">` +
        [hi, ...paras].map(t => `<p>${t}</p>`).join('') + `<p>Thanks again,<br>Samir</p></div>`;
      const r = await fetch('https://api.resend.com/emails', { method: 'POST',
        headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ from: 'Samir from Rafiq <hello@contact.rafiq-arabic.com>', to: [u.email], reply_to: 'support@rafiq-arabic.com',
                               subject: 'A quick thank you from Rafiq', html, text }) });
      const after = (await sql(`select trial_ends_at from public.billing where user_id = '${u.id}'`))[0];
      console.log(`    free week now ends ${String(after && after.trial_ends_at).slice(0, 10)} · email ${r.ok ? 'sent' : 'FAILED ' + r.status + ' ' + (await r.text()).slice(0, 200)}`);
    }
    return;
  }
  if (cmd === 'ask-preview' || cmd === 'ask') {
    // "what stopped you?" (#380): a short personal email, once per account, to people who studied and then stopped
    // (last studied 7 or more days ago, not on a plan). 'ask-preview' only lists them; 'ask' sends and marks billing.asked_at.
    if (cmd === 'ask' && arg !== 'SEND-ASK') { console.error('type SEND-ASK to send'); process.exit(1); }
    const has = (await sql(`select exists(select 1 from information_schema.columns
                            where table_schema = 'public' and table_name = 'billing' and column_name = 'asked_at') as x`))[0].x;
    if (cmd === 'ask' && !has) await sql('alter table public.billing add column if not exists asked_at timestamptz');
    const people = await sql(`select u.id, u.email, coalesce(u.raw_user_meta_data->>'full_name', u.raw_user_meta_data->>'name', '') as name,
                                count(*)::int as days, max(substr(p.item_id, 3)) as last
                              from auth.users u join public.item_progress p on p.user_id = u.id and p.item_id like 's:%'
                                left join public.billing b on b.user_id = u.id
                              where u.email_confirmed_at is not null and coalesce(u.raw_app_meta_data->>'admin', '') <> 'true'
                                and coalesce(b.status, '') not in ('active', 'trialing', 'past_due') ${has || cmd === 'ask' ? 'and b.asked_at is null' : ''}
                              group by u.id, u.email, name
                              having max(substr(p.item_id, 3)) <= to_char(current_date - 7, 'YYYY-MM-DD') order by days desc, last desc`);
    console.log(`${people.length} learner(s) who studied and then stopped (last studied 7+ days ago, not asked before):`);
    for (const u of people) {
      const first = (u.name.trim().split(/\s+/)[0] || '').replace(/[<>&"]/g, '');
      console.log(`  ${mask(u.email)}  studied on ${u.days} day(s), last ${u.last}`);
      if (cmd !== 'ask') continue;
      if (!process.env.RESEND_API_KEY) { console.error('RESEND_API_KEY is not set'); process.exit(1); }
      await sql(`update public.billing set asked_at = now() where user_id = '${u.id}'`);   // mark first: never asked twice
      const paras = [u.days > 1 ? `I'm Samir, and I made Rafiq. You came back to it a few times and then stopped, and I'd really like to know why.`
                                : `I'm Samir, and I made Rafiq. You tried a lesson and didn't come back, and I'd really like to know why.`,
        `Could you hit reply with one line? What got in the way, or what you hoped to find and didn't. I read every reply myself, and it decides what we fix next.`];
      const hi = first ? `Hi ${first},` : 'Hi there,';
      const text = [hi, ...paras, 'Thank you,\nSamir'].join('\n\n');
      const html = `<div style="font-family:Georgia,serif;font-size:16px;line-height:1.6;color:#17262B;max-width:560px">` +
        [hi, ...paras].map(t => `<p>${t}</p>`).join('') + `<p>Thank you,<br>Samir</p></div>`;
      const r = await fetch('https://api.resend.com/emails', { method: 'POST',
        headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ from: 'Samir from Rafiq <hello@contact.rafiq-arabic.com>', to: [u.email], reply_to: 'support@rafiq-arabic.com',
                               subject: 'A quick question about Rafiq', html, text }) });
      console.log(`    email ${r.ok ? 'sent' : 'FAILED ' + r.status + ' ' + (await r.text()).slice(0, 200)}`);
      await new Promise(r => setTimeout(r, 600));
    }
    return;
  }
  if (cmd === 'attempts') {
    // where sign-ups get stuck (#224): Supabase's own sign-in log, day by day. Counts only; never emails or passwords.
    const days = Math.max(1, Math.min(30, parseInt(arg, 10) || 7));
    const rows = await sql(`select created_at::date::text as day, payload->>'action' as action, count(*)::int as n,
                              count(distinct payload->>'actor_id')::int as people
                            from auth.audit_log_entries where created_at > now() - interval '${days} days'
                              and payload->>'action' in ('user_signedup','user_confirmation_requested','user_repeated_signup',
                                'login','user_recovery_requested','user_invited','token_revoked')
                            group by 1, 2 order by 1, 2`);
    const names = { user_confirmation_requested: 'confirm email sent', user_signedup: 'confirmed / new Google account',
      user_repeated_signup: 'tried to sign up again', login: 'signed in', user_recovery_requested: 'asked to reset password' };
    console.log(`Sign-up and sign-in steps, last ${days} days (UTC), from Supabase's own log:`);
    if (!rows.length) console.log('  nothing logged');
    rows.forEach(r => console.log(`  ${r.day}  ${(names[r.action] || r.action).padEnd(32)} ${String(r.n).padStart(4)}  (${r.people} people)`));
    const pending = await sql(`select count(*)::int as n from auth.users where email_confirmed_at is null and created_at > now() - interval '${days} days'`);
    console.log(`\nAccounts made in the last ${days} days whose email is still not confirmed: ${pending[0].n}`);
    return;
  }
  if (cmd === 'rls') {   // read only: does every table the public key can reach protect itself (row level security), and with which rules
    const t = await sql(`select c.relname as t, c.relrowsecurity as rls, (select count(*)::int from pg_policies p where p.schemaname = 'public' and p.tablename = c.relname) as policies
      from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind = 'r' order by 1`);
    for (const r of t) console.log(`  ${r.t.padEnd(22)} row security ${r.rls ? 'ON ' : 'OFF'}  rules ${r.policies}`);
    const p = await sql(`select tablename as t, policyname as name, cmd, roles::text as roles from pg_policies where schemaname = 'public' order by 1, 2`);
    console.log('\nRules:'); for (const r of p) console.log(`  ${r.t.padEnd(22)} ${r.cmd.padEnd(7)} ${r.roles.padEnd(18)} ${r.name}`);
    return;
  }
  if (cmd === 'taps') {   // the steps to an account counted on the sign-up page (#225), per day
    const days = Math.max(1, Math.min(30, parseInt(arg, 10) || 7));
    const rows = await sql(`select day::text, step, n from private.taps where day > current_date - ${days} order by 1, 2`);
    const NAME = { signup_page: 'opened sign-up from the button', create: 'pressed Create account', google: 'pressed Continue with Google' };
    console.log(`Steps to an account, last ${days} day(s) (UTC):`);
    if (!rows.length) console.log('  nothing counted');
    for (const r of rows) console.log(`  ${r.day}  ${String(r.n).padStart(4)}  ${NAME[r.step] || r.step}`);
    return;
  }
  if (cmd === 'sources') {
    // which post or ad brings people who sign up, study and pay (#186): private.funnel_by_source in backend.sql
    const days = Math.max(1, Math.min(365, parseInt(arg, 10) || 30));
    const rows = await sql(`select * from private.funnel_by_source(${days})`);
    console.log(`People who joined in the last ${days} days, by where they first came from:`);
    console.log('source (campaign)                     joined  1st lesson  next day  chose plan  paying');
    for (const r of rows) console.log(`${(r.source + (r.campaign ? ` (${r.campaign})` : '')).slice(0, 36).padEnd(38)}${String(r.joined).padStart(6)}` +
      `${String(r.first_lesson).padStart(12)}${String(r.back_next_day).padStart(10)}${String(r.chose_plan).padStart(12)}${String(r.paying).padStart(8)}`);
    console.log("\n'unknown' = joined before this was tracked (2 Oct 2026). Tag links: rafiq-arabic.com/?utm_source=tiktok&utm_campaign=meet-rafiq");
    // and by whether they did the landing page's taster first (#207)
    const t = await sql(`select * from private.funnel_by_taster(${days})`);
    console.log('\nBy the landing page taster (done / started / no):');
    console.log('taster      joined  1st lesson  next day  chose plan  paying');
    for (const r of t) console.log(`${r.taster.padEnd(10)}${String(r.joined).padStart(8)}${String(r.first_lesson).padStart(12)}${String(r.back_next_day).padStart(10)}` +
      `${String(r.chose_plan).padStart(12)}${String(r.paying).padStart(8)}`);
    return;
  }
  if (cmd === 'visits') {
    // the same numbers the owner dashboard shows (#189): Cloudflare's GraphQL API, Web Analytics (RUM) page loads
    const days = Math.max(1, Math.min(30, parseInt(arg, 10) || 7));
    const CF = process.env.CLOUDFLARE_API_TOKEN, ACC = process.env.CLOUDFLARE_ACCOUNT_ID;
    if (!CF || !ACC) { console.error('CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID are needed (GitHub secrets)'); process.exit(1); }
    const by = d => `rumPageloadEventsAdaptiveGroups(limit: 15, filter: $f, orderBy: [sum_visits_DESC]) { count sum { visits } dimensions { ${d} } }`;
    const query = `query($acc: string, $f: AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject) { viewer { accounts(filter: {accountTag: $acc}) {
      total: rumPageloadEventsAdaptiveGroups(limit: 1, filter: $f) { count sum { visits } }
      days: rumPageloadEventsAdaptiveGroups(limit: 31, filter: $f, orderBy: [date_ASC]) { count sum { visits } dimensions { date } }
      refs: ${by('refererHost')} countries: ${by('countryName')} devices: ${by('deviceType')}
      paths: rumPageloadEventsAdaptiveGroups(limit: 15, filter: $f, orderBy: [count_DESC]) { count sum { visits } dimensions { requestPath } } } } }`;
    // only the real site: test copies (raw.githack.com previews, localhost) were counted before the pages stopped reporting from them
    const f = { datetime_geq: new Date(Date.now() - days * 864e5).toISOString(), datetime_leq: new Date().toISOString(), requestHost: 'rafiq-arabic.com' };
    const r = await fetch('https://api.cloudflare.com/client/v4/graphql', { method: 'POST',
      headers: { Authorization: `Bearer ${CF}`, 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables: { acc: ACC, f } }) });
    const j = await r.json();
    if (!r.ok || j.errors) { console.error('Cloudflare:', r.status, JSON.stringify(j.errors || j).slice(0, 500)); process.exit(1); }
    const a = j.data.viewer.accounts[0], t = a.total[0] || { count: 0, sum: { visits: 0 } };
    console.log(`Last ${days} days: ${t.sum.visits} visits, ${t.count} page views\n`);
    console.log('Per day:'); a.days.forEach(x => console.log(`  ${x.dimensions.date}  ${String(x.sum.visits).padStart(4)} visits  ${String(x.count).padStart(4)} views`));
    for (const [k, name, d] of [['refs', 'Where they came from', 'refererHost'], ['countries', 'Countries', 'countryName'], ['paths', 'Pages', 'requestPath'], ['devices', 'Devices', 'deviceType']]) {
      // a page reached from another page is part of the same visit, so pages are counted by page views (a visit counts only where it starts)
      console.log(`\n${name}${k === 'paths' ? ' (page views)' : ''}:`);
      a[k].forEach(x => console.log(`  ${String(k === 'paths' ? x.count : x.sum.visits).padStart(4)}  ${x.dimensions[d] || '(direct / none)'}`));
    }
    return;
  }
  if (cmd === 'make-admin') {
    if (!UUID.test(arg || '')) { console.error('give the account id (from the list command)'); process.exit(1); }
    const r = await sql(`update auth.users set raw_app_meta_data = coalesce(raw_app_meta_data, '{}'::jsonb) || '{"admin": true}'
                         where id = '${arg}' returning email`);
    console.log(r.length ? `${mask(r[0].email)} can now open admin.html (sign out and in again)` : 'no such account');
    return;
  }
  if (cmd === 'team') {   // the Rafiq team's own accounts (app_metadata.admin) and their access (read only)
    const r = await sql(`select u.id, u.email, u.last_sign_in_at, b.trial_ends_at, b.plan, b.status from auth.users u
                         left join public.billing b on b.user_id = u.id where coalesce(u.raw_app_meta_data->>'admin', '') = 'true' order by u.created_at`);
    console.log(`${r.length} team account(s):`);
    r.forEach(u => console.log(`${u.id}  ${mask(u.email)}  free week ends ${String(u.trial_ends_at).slice(0, 10)}  plan ${u.plan || 'none'} ${u.status || ''}  ` +
                               `last sign-in ${(u.last_sign_in_at || '—').slice(0, 10)}`));
    return;
  }
  if (cmd === 'make-free') {
    // free use for a team account: its free week runs to 2099, which the pages (plan.js) and the tutor both read as Complete.
    // Undo: set billing.trial_ends_at back to the account's created_at + 7 days.
    if (!UUID.test(arg || '')) { console.error('give the account id (from the team command)'); process.exit(1); }
    const r = await sql(`update public.billing set trial_ends_at = '2099-12-31', updated_at = now() where user_id = '${arg}'
                         returning (select email from auth.users where id = '${arg}') as email`);
    console.log(r.length ? `${mask(r[0].email)} now has Complete free until 2099 (reload the app)` : 'no billing row for that account');
    return;
  }
  if (cmd === 'review-account') {
    // The account Apple's and Google's reviewers sign in with (they can't confirm an email or pay). Same rules as a team
    // account (make-free): Complete until 2099, and onboarding already done so it opens on Home.
    const EMAIL = 'review@rafiq-arabic.com', PW = process.env.REVIEW_PASSWORD || '';
    if (PW.length < 8) { console.error('set the repository secret REVIEW_PASSWORD (8 characters or more) first'); process.exit(1); }
    const keys = await (await fetch(`https://api.supabase.com/v1/projects/${REF}/api-keys?reveal=true`, { headers: { Authorization: `Bearer ${TOKEN}` } })).json();
    const service = (Array.isArray(keys) ? keys : []).find(k => k.name === 'service_role');
    if (!service || !service.api_key) { console.error('could not read the project keys'); process.exit(1); }
    const auth = (path, method, body) => fetch(`https://${REF}.supabase.co/auth/v1/admin/${path}`, { method,
      headers: { Authorization: `Bearer ${service.api_key}`, apikey: service.api_key, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const found = await sql(`select id from auth.users where lower(email) = '${EMAIL}'`);
    let id = found.length ? found[0].id : null;
    const r = id ? await auth(`users/${id}`, 'PUT', { password: PW, email_confirm: true })
                 : await auth('users', 'POST', { email: EMAIL, password: PW, email_confirm: true, user_metadata: { name: 'Reviewer' } });
    if (!r.ok) { console.error(`account ${id ? 'update' : 'create'} failed: ${r.status} ${(await r.text()).slice(0, 200)}`); process.exit(1); }
    if (!id) id = (await r.json()).id;
    await sql(`insert into public.billing (user_id, trial_ends_at) values ('${id}', '2099-12-31')
               on conflict (user_id) do update set trial_ends_at = '2099-12-31', updated_at = now()`);
    await sql(`insert into public.profiles (user_id, onboarded, level) values ('${id}', true, 'beginner')
               on conflict (user_id) do update set onboarded = true`);
    console.log(`${found.length ? 'updated' : 'created'} ${mask(EMAIL)} (${id}): confirmed, onboarded, Complete free until 2099; password from REVIEW_PASSWORD`);
    return;
  }
  if (cmd === 'trials') {
    // who has picked a plan, and how much of the free week each account has left, next to when they last studied (read only)
    const rows = await sql(`select u.email, u.created_at::date::text as joined, b.trial_ends_at, b.plan, b.status, b.interval, b.cancel_at_period_end,
                              greatest(0, ceil(extract(epoch from b.trial_ends_at - now()) / 86400))::int as left_days,
                              (select max(substr(p.item_id, 3)) from public.item_progress p where p.user_id = u.id and p.item_id like 's:%') as last_study,
                              (select count(*)::int from public.item_progress p where p.user_id = u.id and p.item_id like 's:%') as study_days
                            from auth.users u left join public.billing b on b.user_id = u.id
                            where coalesce(u.raw_app_meta_data->>'admin', '') <> 'true' order by b.trial_ends_at desc nulls last`);
    const week = new Date(Date.now() - 6 * 864e5).toISOString().slice(0, 10);
    const paid = rows.filter(r => r.plan || r.status), free = rows.filter(r => !r.plan && !r.status && r.left_days > 0);
    console.log(`${rows.length} accounts (owner accounts left out). On a plan or started checkout: ${paid.length}. ` +
                `Free week still running: ${free.length}, of whom ${free.filter(r => r.last_study >= week).length} studied in the last 7 days. ` +
                `Free week over, no plan: ${rows.length - paid.length - free.length}.`);
    for (const r of rows) console.log(`${mask(r.email)}  joined ${r.joined}  free week ends ${String(r.trial_ends_at).slice(0, 10)} (${r.left_days} day(s) left)  ` +
      `plan ${r.plan ? `${r.plan} ${r.interval || ''} ${r.status}${r.cancel_at_period_end ? ' (cancels at period end)' : ''}` : r.status || 'none'}  ` +
      `studied on ${r.study_days} day(s), last ${r.last_study || 'never'}`);
    return;
  }
  if (cmd === 'billing-check') {
    // Rafiq's copy of each plan next to Stripe's own record (#191): does a cancelled plan show as cancelled?
    const KEY = process.env.STRIPE_SECRET_KEY;
    if (!KEY) { console.error('STRIPE_SECRET_KEY is needed'); process.exit(1); }
    const day = t => t ? new Date(typeof t === 'number' ? t * 1000 : t).toISOString().slice(0, 16).replace('T', ' ') : '—';   // UTC, to the minute
    const rows = await sql(`select b.user_id, u.email, b.plan, b.status, b.cancel_at_period_end, b.current_period_end, b.updated_at,
                              b.stripe_customer_id, b.stripe_subscription_id from public.billing b join auth.users u on u.id = b.user_id
                            where b.stripe_customer_id is not null order by u.email`);
    for (const r of rows) {
      console.log(`\n${mask(r.email)}`);
      console.log(`  Rafiq:  plan ${r.plan || '—'}, status ${r.status || '—'}, cancels at period end ${r.cancel_at_period_end ? 'yes' : 'no'}, ` +
                  `period ends ${day(r.current_period_end)}, last updated ${day(r.updated_at)}`);
      const res = await fetch(`https://api.stripe.com/v1/subscriptions?customer=${r.stripe_customer_id}&status=all&limit=10`, { headers: { Authorization: `Bearer ${KEY}` } });
      const j = await res.json();
      if (!res.ok) { console.log(`  Stripe: couldn't read (${j.error && j.error.message})`); continue; }
      if (!j.data.length) console.log('  Stripe: no subscriptions');
      for (const x of j.data) {
        const it = x.items.data[0] || {};
        console.log(`  Stripe: ${x.id === r.stripe_subscription_id ? '(this one) ' : ''}${(it.price && it.price.lookup_key) || '?'}, status ${x.status}` +
                    `${x.cancel_at_period_end || x.cancel_at ? `, set to cancel on ${day(x.cancel_at || it.current_period_end || x.current_period_end)}` : ''}` +
                    `${x.canceled_at ? `, cancelled ${day(x.canceled_at)}` : ''}${x.ended_at ? `, ended ${day(x.ended_at)}` : ''}${x.trial_end ? `, trial ends ${day(x.trial_end)}` : ''}`);
      }
    }
    return;
  }
  if (cmd === 'billing-test' || cmd === 'billing-clear-test') {
    // Going live (#70): billing rows still carrying Stripe *test-mode* details (customer, subscription,
    // plan) would point the live checkout at customers that don't exist there. billing-test lists them;
    // billing-clear-test CLEAR-TEST-BILLING empties those fields. The free-week dates are kept.
    const rows = await sql(`select b.user_id, u.email, b.plan, b.status, b.stripe_customer_id is not null as has_customer
                            from public.billing b join auth.users u on u.id = b.user_id
                            where b.stripe_customer_id is not null or b.stripe_subscription_id is not null or b.plan is not null or b.status is not null`);
    console.log(`${rows.length} billing row(s) with Stripe details:`);
    rows.forEach(r => console.log(`${r.user_id}  ${mask(r.email)}  plan ${r.plan || '—'}  status ${r.status || '—'}  customer ${r.has_customer ? 'yes' : 'no'}`));
    if (cmd === 'billing-test') return;
    if (arg !== 'CLEAR-TEST-BILLING') { console.error('to clear them, the arg must be CLEAR-TEST-BILLING'); process.exit(1); }
    const r = await sql(`with d as (update public.billing set plan = null, status = null, interval = null, current_period_end = null,
                           cancel_at_period_end = false, stripe_customer_id = null, stripe_subscription_id = null, updated_at = now()
                         where stripe_customer_id is not null or stripe_subscription_id is not null or plan is not null or status is not null
                         returning 1) select count(*)::int as n from d`);
    console.log(`${r[0].n} billing row(s) cleared; free-week dates kept`);
    return;
  }
  if (cmd === 'delete') {
    const ids = String(arg || '').split(',').map(s => s.trim()).filter(Boolean);
    if (!ids.length || ids.length > 5 || !ids.every(i => UUID.test(i))) { console.error('give 1-5 account ids (uuids), comma-separated'); process.exit(1); }
    const list = ids.map(i => `'${i}'`).join(',');
    const found = await sql(`select id, email from auth.users where id in (${list})`);
    if (found.length !== ids.length) { console.error(`only ${found.length} of ${ids.length} ids exist; nothing deleted`); process.exit(1); }
    for (const t of await userTables()) {
      const r = await sql(`with d as (delete from public."${t}" where user_id in (${list}) returning 1) select count(*)::int as n from d`);
      if (r[0].n) console.log(`${t}: ${r[0].n} rows deleted`);
    }
    await sql(`delete from auth.users where id in (${list})`);
    found.forEach(u => console.log(`deleted ${u.id}  ${mask(u.email)}`));
    return;
  }
  if (cmd === 'reset-progress') {
    // one account from the beginning (#284): its progress rows (lessons, words, letters, study days) are deleted;
    // the account, its billing, onboarding answers (profiles) and settings are kept. Can't be undone.
    if (!UUID.test(arg || '')) { console.error('give the account id (from the list or team command)'); process.exit(1); }
    const u = await sql(`select email from auth.users where id = '${arg}'`);
    if (!u.length) { console.error('no such account; nothing deleted'); process.exit(1); }
    const r = await sql(`with d as (delete from public.item_progress where user_id = '${arg}' returning 1) select count(*)::int as n from d`);
    console.log(`${mask(u[0].email)}: ${r[0].n} progress rows deleted; it starts again from the reading starter (reload the app)`);
    return;
  }
  if (cmd === 'reset-preview' || cmd === 'reset') {
    if (cmd === 'reset' && arg !== 'RESET-BETA') { console.error('to wipe, the second input must be RESET-BETA'); process.exit(1); }
    const tables = (await userTables()).filter(t => t !== 'settings');
    const today = `(date_trunc('day', now() at time zone 'Europe/London') at time zone 'Europe/London')`;
    const pcols = (await sql(`select column_name from information_schema.columns
                              where table_schema='public' and table_name='profiles'`)).map(r => r.column_name);
    const pAt = pcols.includes('created_at') ? 'coalesce(p.created_at, p.updated_at)' : 'p.updated_at';
    const rows = await sql(`select u.id, u.email, u.created_at, ${pAt} as onboarded_at, p.onboarded,
                              (u.created_at >= ${today} or coalesce(${pAt} >= ${today}, false)) as keep
                            from auth.users u left join public.profiles p on p.user_id = u.id order by u.created_at`);
    console.log(`Today (UK) starts ${(await sql(`select ${today} as t`))[0].t}. Tables wiped: ${tables.join(', ')}`);
    const wipe = [];
    for (const u of rows) {
      let n = 0;
      for (const t of tables) n += (await sql(`select count(*)::int as n from public."${t}" where user_id='${u.id}'`))[0].n;
      console.log(`${u.keep ? 'KEEP ' : 'RESET'}  ${u.id}  ${mask(u.email)}  created ${String(u.created_at).slice(0, 16)}  ` +
                  `onboarded ${u.onboarded_at ? String(u.onboarded_at).slice(0, 16) : 'no'}  rows ${n}`);
      if (!u.keep) wipe.push(u);
    }
    console.log(`${wipe.length} to reset, ${rows.length - wipe.length} kept`);
    if (cmd === 'reset-preview' || !wipe.length) return;
    const list = wipe.map(u => `'${u.id}'`).join(',');
    for (const t of tables) {
      const r = await sql(`with d as (delete from public."${t}" where user_id in (${list}) returning 1) select count(*)::int as n from d`);
      console.log(`${t}: ${r[0].n} rows deleted`);
    }
    console.log('reset done');
    return;
  }
  if (cmd === 'signout') {
    if (arg !== 'SIGN-OUT-ALL') { console.error('to sign everyone out, the second input must be SIGN-OUT-ALL'); process.exit(1); }
    const r = await sql(`with d as (delete from auth.sessions returning 1) select count(*)::int as n from d`);
    const t = await sql(`with d as (delete from auth.refresh_tokens returning 1) select count(*)::int as n from d`);
    console.log(`${r[0].n} sessions and ${t[0].n} refresh tokens ended; everyone signs in again`);
    return;
  }
  console.error('use: list [days] | active [days] | billing-test | billing-clear-test CLEAR-TEST-BILLING | delete id1,id2 | reset-preview | reset RESET-BETA | signout SIGN-OUT-ALL'); process.exit(1);
})();
