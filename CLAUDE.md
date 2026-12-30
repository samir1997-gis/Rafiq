# Working on Rafiq

## Kanban: track everything
The owner's Kanban board is this repo's GitHub issues. Every piece of work goes on it — no exceptions:

- **Before starting** a task (a request, a bug, an idea worth keeping), make sure an issue exists; add the
  `in progress` label while working on it.
- **When done**, close it with a short note of what changed and the PR number(s).
- **Ideas, follow-ups and owner to-dos** that come up along the way get their own open issue.
- Label every issue with a priority: `priority: before launch`, `priority: next` or `priority: later`.
- Big pieces of work: a parent issue with sub-issues.

## Branches: main is live
The site is live. All ongoing work goes on the `wip` branch; it's merged to `main` only on set days, by the owner.
Never commit or push to `main`. To test `wip` as it is: https://raw.githack.com/samir1997-gis/Rafiq/wip/index.html

## Accounts and services (what we already have)
- **GitHub Pages** hosts rafiq-arabic.com. Secrets for the workflows are in GitHub → Settings → Secrets: `SUPABASE_ACCESS_TOKEN`, `STRIPE_SECRET_KEY` (live, restricted), `RESEND_API_KEY`, `ELEVENLABS_API_KEY`, `QF_CLIENT_ID`/`QF_CLIENT_SECRET`, `ANTHROPIC_API_KEY`.
- **Cloudflare** (the owner's account): the `rafiq-judge` worker (`worker/`, deployed by Cloudflare's GitHub link; its `TYPESAFE_API_KEY` is a Cloudflare secret) and Web Analytics for visits (the beacon on every page, #186). There's no Cloudflare API token anywhere: dashboard changes are the owner's.
- **Supabase** project `gaajfahtrbdybjuunfhe`: accounts, progress, billing, edge functions; deployed by the backend workflow on pushes to main.
- **Stripe** live (`tools/stripe-setup.js` via the Stripe setup workflow); **Resend** sends the emails; **ElevenLabs** voices; **Quran Foundation** recitation (reciter 12).
- **Videos**: every video we generate or edit follows `brag-quiz/VIDEO-STYLE.md` (the owner's chosen look: grade, Anton titles behind the speaker, small serif captions, split frame, flicker). Every talking-head clip the owner sends is edited with the approved template `brag-quiz/reels/template/` (the `edit-reel` skill): flicker hook, zoom that builds in steps, effects from `brag-quiz/sfx/`. Generated videos copy a proven format exactly and pass the checklist in `brag-quiz/FORMATS.md` before they're sent. **Never the pastel page** (owner, 10 Nov 2026: colour blobs and doodles, `pastel()`): every generated video or carousel is motion graphics in our colours, light (cream/ink) or dark (deep teal/gold), realistic and modern (`brag-quiz/FORMATS.md`). Generated motion graphics move the way `brag-quiz/MOTION-STYLE.md` says (voice-led, every move on its word, in our colours). **Every animation eases** (MOTION-STYLE.md, Easing): entrances ease out, exits ease in, interface springs with a slight overshoot, nothing linear. **Every video, of any kind, follows "The standard for EVERY video" in `brag-quiz/FORMATS.md`** (reference `g4-past-i`: Callum voiceover and spoken hook, one word shouted and slammed on with a crash and shake, words one at a time, numbers counting, a click on every timer tick, Rafiq's Arabic level with Callum, the closing comment ask heard in full).
- **Social posts**: mostly content for reach and follows, about 1 in 5 points to the site; see `brag-quiz/IDEAS.md` (How we post).
- **TypeSafe**: `TYPE_SAFE_KEY` in the session's environment; check copy, scripts and product decisions with it (`tools/typesafe-exp/`) before shipping.

## Sign-up counts: how the owner wants them
Get them from the Supabase users workflow (`list`, arg = days to look back; read only, emails masked). Answer with a table of sign-ups per day in UK time
(the log is UTC: 00:00-01:00 BST belongs to the next day), days with none grouped (e.g. "Mon 5 – Tue 6 | 0"), and a **Total** row at the bottom;
then the accounts total and a few lines on who came back.

## TikTok videos: start from the ideas file
Before making new videos, read `brag-quiz/IDEAS.md` and use it: make its unmade ideas first, keep its "Avoid" rules, and move
what you make into its "Already made" list.

## Tests: run before pushing
- `node tests/progress-fsrs.test.js`: review scheduling (FSRS) and the boxes pages read.
- `node tests/streak.test.js`: the streak (days the daily goal is met, the streak freeze).
- Browser smoke test (webapp-testing skill): every page loads with no JavaScript errors.
  `python3 .claude/skills/webapp-testing/scripts/with_server.py --server "python3 -m http.server 8765 >/dev/null 2>&1" --port 8765 -- python3 tests/smoke.py`
- Lesson layout (heading at the top, exercise centred, Listen cue): `... -- python3 tests/lesson_layout.py` (same server command as the smoke test).
- Reading starter and basics (alphabet board, letter check-in, Play rounds and stars, reading ladder, al-Fātiḥah's first line, Put it together): `... -- python3 tests/starter_game.py` (same server command as the smoke test).
- Reading starter and basics, the practice in them (write the letter, recall by ear and by eye, the marks on other letters, guess first, missed ones back, Match-up and Build it in the basics, Beat the clock on letters): `... -- python3 tests/starter_depth.py` (same server command as the smoke test).
- Lessons of 5 and their reviews (what a review asks and grades, progress saved in lessons of 10 carrying over, Home's step list per unit to redo any step): `... -- python3 tests/unit_reviews.py` (same server command as the smoke test).
- Word lessons and reviews in every unit (guess first, recall spread through the lesson, Match-up, missed words back until right, the review's three kinds of question, Beat the clock; a unit's short last lesson, two words with one meaning): `... -- python3 tests/unit_games.py` (same server command as the smoke test).
- Units 13 to 16 (the path's 16 units with 1 to 12 unchanged, each new unit's 40 words, conversations, drills and grammar, Home, the unit test opening the next unit): `... -- python3 tests/new_units.py` (same server command as the smoke test); run `node tools/build-path.js` first after changing `drills-data.js` or `vocab-data.js`.
- The app's daily reminders (the phone schedules the week ahead at the reminder time, today's dropped once the goal is met; nothing on the website): `... -- python3 tests/app_reminders.py` (same server command as the smoke test).
- Start-up speed (pages show within 600 ms online and offline; background sync keeps local changes): `... -- python3 tests/startup_speed.py` (same server command as the smoke test).
- The faster start (first lesson straight after confirming email, well done, two questions, the tour with Skip and "Show me more"): `... -- python3 tests/first_lesson.py` (same server command as the smoke test).
- The app's purchases (in the app Plans and Settings never offer Stripe; the store subscription screen; the website unchanged): `python3 .claude/skills/webapp-testing/scripts/with_server.py --server "python3 -m http.server 8766 -d app/www >/dev/null 2>&1" --port 8766 --server "python3 -m http.server 8767 >/dev/null 2>&1" --port 8767 -- python3 tests/app_store.py` (after changing `app/app-store.js`, plans.html or settings.html).
- Login page (opening, Sign in / Create account switch, field messages, spinner and tick): `... -- python3 tests/login_page.py` (same server command as the smoke test).
- Signed out after time away (30 days, a day on a shared device; sent to sign-in with a message; Log out unchanged): `... -- python3 tests/idle_signout.py` (same server command as the smoke test).
- The end of a lesson says what comes back tomorrow: `... -- python3 tests/tomorrow_note.py` (same server command as the smoke test).
- The reminder prompt on Home in a browser (asked once from the second study day; an email reminder; not after "No reminders"): `... -- python3 tests/reminder_prompt.py` (same server command as the smoke test).
- The book's free access until Eid (every code in `book/` opens `ramadan.html`: account, free to 10 March 2027, claimed once, each day's lines; the codes are printed, so its address and `?day=` never change): `... -- python3 tests/book_free.py` (same server command as the smoke test).
- The first lesson before the account (a guest does the lesson, then creates an account to keep it; it counts after sign-up): `... -- python3 tests/guest_lesson.py` (same server command as the smoke test).
- Landing page (compact tiles, hover and tap, scroll-in, reduced motion): `... -- python3 tests/landing.py` (same server command as the smoke test).
- Owner dashboard (admin.html: tiles, visits per day, referrers, countries, sign-ups by source; non-admins kept out): `... -- python3 tests/admin_page.py` (same server command as the smoke test).
- `python3 tests/funnel.py`: after changing the funnel in `supabase/sql/backend.sql` (runs it on a throwaway Postgres).
- `python3 tests/store_webhook.py`: after changing app store purchases (`supabase/functions/_shared/store.ts`, RevenueCat events → the billing row).
- `python3 tests/emails.py`: after changing the emails or their triggers (renders each email; runs the welcome trigger on a throwaway Postgres).
- `python3 tools/camel-check.py`: after changing Arabic in the word list, see `tools/camel-report.md`.

## How to code (Karpathy guidelines)
From github.com/multica-ai/andrej-karpathy-skills. The Kanban rule above still applies.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First
**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes
**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution
**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- The graph isn't committed. If graphify-out/ is missing and you need it, run `graphify update .` (about 30s, no API cost).
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
