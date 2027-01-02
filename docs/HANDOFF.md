# Handover (2 Jan 2027)

Where things stand. Replace this page each time, don't add to it: the history is in git and on the board.

## Waiting on the owner
- **Metricool** lost Instagram and TikTok (22 Dec): reconnect at https://app.metricool.com/brands/connections?blogId=7343307, then check with getBrandSettings.
- **App 1.0.2 (build 12)**, first lesson before the account: test on TestFlight, then submit for review.
- **Teacher checks:** units 13 to 16 (#367) are live without one: the owner agreed to ship them, and the check is still owed. Also the starter and basics (#282).
- Decisions on the board: #384 (free first stage and one paid plan), #379 and #380 (study emails and the "what stopped you" email, both built and switched off),
  #374 (sign up on a phone from an Instagram link), #403.
  To switch on #379: set `NUDGES_ON` to `true` in `tools/send-reminders.js` and update its self-test, after deciding whether these emails need an opt-out.
  To send #380: `ask-preview`, then `ask` with `SEND-ASK`.
- **Questions from the clean-up (#424):** the alphabet one is at the top of `brag-quiz/IDEAS.md`. Also: a November guide said `path.js`, `session.html`,
  `drills.html`, every `*-data.js` and the audio belong to Samir and mustn't be edited. Ask before editing them until the owner says whether that still holds.
- Videos: the an-Nahl 16:18 ayah in shukr video 8 (keep or take out); a new cut of the "FIGHT the Dajjal" reel; a spoken English hook for the friend vlog.

## In progress
- **The Ramadan workbook** (#413 to #419): Ramadan is expected around 8 Feb 2027. Its printed codes open `ramadan.html`, which can never move.
- **Clean-up of the repo and the rules** (#424).
- Everything else: issues labelled `in progress`.

## The iPhone app
- Live in the App Store since 12 Dec 2026 (bundle com.rafiqarabic.app, Apple id 6843005265). China is off; it's marked as a trader in the EU.
- **Start a build:** Codemagic API, `POST https://api.codemagic.io/builds`, appId 6aec9e13a0a8ad679f23fc1c, workflowId `ios-release`, branch `wip`. Only `ios-check` runs on a push.
- Each new store version needs a higher MARKETING_VERSION in `app/ios/App/App.xcodeproj/project.pbxproj`.
- **Sign in with Apple** stops on 2 Jun 2027 unless its secret is renewed: re-run Supabase auth settings → `apple`.
- Products: `rafiq_complete_yearly`, `rafiq_complete_monthly`, `rafiq_essential_yearly`, `rafiq_essential_monthly` (no "s": ids can't be renamed, the code reads both).
  Each has a free week. App price = website price ÷ 0.925. Store text: `app/store/listing.md`.
- Offer codes RAFIQ10 (yearly) and COMPLETE10 (monthly) share a limit of 10; the store webhook emails the owner to turn them off.
- Unsubscribe requests come to support@ by email: take those people off by hand before the next send.

## Releases and the backend
- The owner merges `wip` into `main` on set days. Afterwards, check that the website publish job passed and that rafiq-arabic.com serves the new files. `.nojekyll` must stay.
- `Backend deploy` changes the live database, secrets and functions, not the website. Only with the owner's go.
- The site as it was before 12 Dec 2026 is the branch `main-backup-2026-12-12`.

## Setting up a fresh session
- `python3 -m pip install faster-whisper pillow numpy "rembg[cpu]" playwright==1.63.0 fonttools brotli` and `apt-get install -y fonts-noto-core`.
- faster-whisper: give it a numpy array, not a filename, with `cpu_threads=2`; `large-v3` is best on his Arabic. Whole-file transcription merges repeats: do each stretch on its own.
- ffmpeg on 4K runs out of memory: cut each span to its own file, join, then grade in one pass with `-threads 2`.

## Decisions worth keeping
- The finished videos stay in the repo (owner, 2 Jan 2027): most have no copy on Drive.
- Kept only until their issues close, not as rules: `docs/return-visits-plan.md` (#379, #380, #382), `docs/retention-audit.md`, `docs/curriculum-audit.md` (#274), `brag-quiz/PROMOS.md` (the shot lists, #216).
- The clean-up of 2 Jan 2027 (#424) removed old guides, drafts and cuts. Any of them comes back with `git checkout <commit before it> -- <path>`.
- The course teaches حَمَّام for toilet (unit 10). The right form is أَقْرَبُ حَمّامٍ, not "aqrab al-ḥammām".
- His Madinah vlog was filmed in Madinah, not Makkah.
- The body explorer was rebuilt (#392); the owner decides whether it stays.
- Audience: Muslims in the UK, Europe, US, Canada and Australia. Meta ads are set to Australia, Canada, UK and US.
