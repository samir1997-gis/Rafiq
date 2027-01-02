# Working on Rafiq

Rafiq teaches Arabic: a live website (rafiq-arabic.com), an iPhone app, and social videos in `brag-quiz/`.
Starting a session: read `docs/HANDOFF.md`. Making or editing a video: read `brag-quiz/VIDEO.md` first.

## Never
- **Never commit or push to `main`**: it's the live site. Ongoing work goes on the `wip` branch, and the owner merges it to `main` on set days.
- **Never print, commit or ask for a secret in chat.** This repo is public: mask emails, and use account ids, not names or emails, in files,
  issues and workflow inputs.
- **Never send anything to learners or change live data** (emails, resets, deletes, backend deploy) without the owner's go for that step.
  Read-only commands (`list`, `active`, `preview`…) are fine.
- **Never change the address `ramadan.html` or its `?day=` links**: they're printed in the workbook.

## The board: track everything
The owner's Kanban board is this repo's GitHub issues. Every piece of work goes on it, no exceptions.
- Before starting: make sure an issue exists and add `in progress`.
- When done: close it with a short note of what changed and the PR or commit.
- Ideas, follow-ups and owner to-dos get their own open issue. Big work: a parent issue with sub-issues.
- Every issue has one priority: `priority: before launch`, `priority: next` or `priority: later`.

## Rules
When the owner gives a new rule, put it in the one file it belongs to, replace the line it changes, and date it. The newest owner decision wins.

## The site
- Preview `wip`: https://raw.githack.com/samir1997-gis/Rafiq/wip/index.html
- No build step. Pages load scripts as `name.js?v=N` and the service worker keeps each version for good: **when you change a script, raise its
  `?v=` in every page that loads it.** Bump `VERSION` in `sw.js` when adding a page or script that must work offline.
- After changing `drills-data.js` or `vocab-data.js`: `node tools/build-path.js`.
- Every new page needs the visit-count beacon the other pages have.
- New Arabic needs a teacher's check before it goes live (open an issue). In code, take Arabic from the data files. The Qur'an is never
  voiced by a generated voice, only by a licensed human recitation.
- Inside the app, never show a website price or offer Stripe (Apple's rule).

## Services
- **GitHub Pages** hosts the site. Workflow secrets are in GitHub → Settings → Secrets.
- **Supabase** `gaajfahtrbdybjuunfhe`: accounts, progress, billing, edge functions. Pushing `supabase/` changes to `main` deploys it.
- **Cloudflare** (the owner's): the `rafiq-judge` worker (`worker/`) and visit counts. Our token only reads the counts; dashboard changes are
  the owner's.
- **Stripe** (live) on the website, **RevenueCat** for the app stores, **Codemagic** for iPhone builds, **Resend** for email, **ElevenLabs**
  for voices, **Quran Foundation** for the app's recitation (reciter 12), **Metricool** for post figures, **Google Drive** for finished videos.
- **TypeSafe** (`TYPE_SAFE_KEY` in the session): check learner-facing copy, scripts, captions and product decisions with it before shipping
  (`tools/typesafe-exp/`). It doesn't choose video hooks.

## Sign-up counts: how the owner wants them
Supabase users workflow, `list`, arg = days to look back. Answer with a table of sign-ups per day in UK time (the log is UTC: in summer,
23:00-24:00 UTC belongs to the next day), empty days grouped ("Mon 5 – Tue 6 | 0"), a **Total** row at the bottom, then the accounts total and a
few lines on who came back.

## Tests: before pushing site or app changes
Always: `node tests/progress-fsrs.test.js`, `node tests/streak.test.js`, and the smoke test:
```
python3 .claude/skills/webapp-testing/scripts/with_server.py --server "python3 -m http.server 8765 >/dev/null 2>&1" --port 8765 -- python3 tests/smoke.py
```
Then the ones for what you changed, with the same command (each file's first lines say what it checks):

| Changed | Run from `tests/` |
|---|---|
| Lessons, units, reviews | `lesson_layout` `unit_reviews` `unit_games` `new_units` `review` `teach` `tomorrow_note` |
| Reading starter, basics | `starter_game` `starter_depth` `basics` `basics_section` |
| Sign-up, sign-in, first lesson | `first_lesson` `guest_lesson` `login_page` `idle_signout` |
| Landing page | `landing` `taster` |
| Salah, tutor, body explorer | `salah_recitation` `tutor` `body_explorer` |
| Reminders | `reminder_prompt` `app_reminders` |
| Speed, offline, sync | `startup_speed` |
| Workbook page, owner dashboard | `book_free` `admin_page` |

Without the server: `funnel.py` (the funnel SQL), `store_webhook.py` (store purchases), `emails.py` (emails and their triggers),
`python3 tools/camel-check.py` (Arabic in the word list).
App purchases (`app/app-store.js`, plans.html, settings.html) need two servers:
```
python3 .claude/skills/webapp-testing/scripts/with_server.py --server "python3 -m http.server 8766 -d app/www >/dev/null 2>&1" --port 8766 --server "python3 -m http.server 8767 >/dev/null 2>&1" --port 8767 -- python3 tests/app_store.py
```
Known failures: `tutor`, `salah_recitation`, `app_reminders` (#416). `book_free` often fails its first sign-up check because it reads the page too early; the page itself is right. If another test you didn't touch fails, say so. A new test joins this table.

## How to code
1. **Think first.** Say what you're assuming. If there are two readings, or a simpler way, say so. If it's unclear, ask.
2. **Keep it simple.** The least code that solves the problem: no extra features, options or abstractions.
3. **Change only what the task needs.** Match the style around it. Remove what your change made unused; mention other dead code, don't delete it.
4. **Know what done looks like.** Turn the task into something you can check, and loop until it passes. For a bug, write the failing test first.

## Code graph
For questions about the codebase, use `graphify query "<question>"` (also `path "<A>" "<B>"`, `explain "<concept>"`). If `graphify-out/` is missing,
run `graphify update .` (about 30 s, free), and again after changing code. It isn't committed.

## The team
Helpers with one job each, in `.claude/agents/`. Use them for these jobs (owner, 2 Jan 2027); small things are quicker done directly.

| Job | Who makes it | Who checks it |
|---|---|---|
| A script or hooks | `script-writer` | `arabic-checker` |
| Editing the owner's footage | `video-editor` | `video-checker` |
| A generated video or carousel | `video-maker` | `arabic-checker`, then `video-checker` |
| A caption | `caption-writer` | |
| Course content | `lesson-writer` | `arabic-checker`, then the teacher |
| A site or app change | the main session | `site-tester`, then `reviewer` |
| Deleting files, big changes | the main session | `reviewer` |
| Sign-ups, post figures | `growth-analyst` | |

Whoever makes something never checks it. The checkers never edit. The main session commits, uploads to Drive, updates the board and talks to the owner.
