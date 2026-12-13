# Handoff (4 Dec 2026)

Read this first in a new session. It carries what was decided in chat and what's still owed; everything else is in the repo
(`CLAUDE.md`, `brag-quiz/IDEAS.md`, `brag-quiz/BROLL.md`, `docs/full-audit.md`, the issues).

## Setup
- Start sessions with **samir1997-gis/Rafiq** as the source (the repo was transferred there early on; sessions started under the old
  name sal716eh-spec/Rafiq lost GitHub API access, so they couldn't run workflows or update issues). Work on `wip`, never `main`.
- After a fresh container: `python3 -m pip install faster-whisper pillow numpy "rembg[cpu]" playwright fonttools brotli`, and
  `apt-get install -y fonts-noto-core` (the Arabic caption font for the vlog editor).

## Owed to the owner right now
1. **Aliyah's free year.** A new account, email starting "al…" ("Aliyah"): give her Rafiq Complete free for 12 months and email her.
   Supabase users workflow: `list` with arg `14` to find her account id, then `extend-trial` with arg `<id> 12` (sets the trial to
   12 months from now and sends Samir's thank-you email with the end date). If several accounts start "al", pick the newest; ask if unsure.
2. **Kanban updates this session couldn't make:**
   - new issue: "Madinah vlog (full + phrases only), b-roll kept": done, see below; close it.
   - #393 (g12-will reel + founder script): done, waiting on the owner's view.
   - new issue: "Tawakkul vs tawākul reel: tie your camel" (priority next, idea; hooks in `tools/typesafe-exp/tawakkul_hook.py`).
   - #356 (jamil carousel): slide 2's vowel marks float above فَصَبْرٌ جَمِيلٌ: fix it (TypeSafe's image check caught it).
   - new issue: TypeSafe images (#394 was created; ideas listed there).
3. **Next edit the owner asked for:** re-edit a vlog he has already posted. He hasn't sent it yet: ask for it.

## The iPhone app (4 Dec 2026: Apple Developer Program approved)
**Done (owner, in App Store Connect / Codemagic / RevenueCat):** app record "Rafiq Arabic" (bundle com.rafiqarabic.app, SKU rafiq-ios,
Apple id 6843005265), subtitle "Your Arabic learning companion" (owner's pick over TypeSafe's), age 13+, China mainland off (AIGC),
DSA trader, App Privacy (7 types; email also for marketing), free with all countries but China. Subscriptions group "Rafiq":
rafiq_complete_yearly £86.99 / _monthly £12.99, **rafiq_essential_yearly £53.99 / _monthly £7.49 (no "s": ids can't be renamed; code reads
both)**, free week each, grace period 16 days. Paid Apps agreement: identity check submitted, bank and tax appear once it clears.
Codemagic: "Rafiq App Store key" + distribution cert + profile; workflow `ios-release` (codemagic.yaml) uploads to TestFlight.
RevenueCat: App Store app, 4 products, entitlements `complete`/`essentials`, offering `default` (Annual, Monthly, essentials_yearly,
essentials_monthly), public key in `app/app-store.js`. First TestFlight build 4 Dec 18:03; the owner is testing it.
Pricing: the store's 15% split 50/50 (app ≈ website × 1.081); no website price shown inside the app (`RafiqPlan.priceLine`).
Fixed for the app: microphone/speech permission text (iOS) and RECORD_AUDIO (Android); pages kept below the status bar (build-web.js).

**App 1.0.1 (build 11, 13 Dec 2026), tested by the owner:** the questions' Continue always moves on; audio stops when you move on;
the confirm-email link from an app sign-up opens the app (emailRedirectTo = com.rafiqarabic.app://login in the app; login.html appBack,
auth.js passes the link on from any page, getLaunchUrl when the app was closed). Owner to submit 1.0.1 with build 11 for review.
Each new App Store version needs a higher MARKETING_VERSION in app/ios/App/App.xcodeproj/project.pbxproj.
Emails landing in junk: SPF, DKIM and DMARC are all in place; likely a young domain plus a promotional email. Owner to check "Show original".

**App Store launch email sent (13 Dec 2026):** to all 72 confirmed accounts (tools/send-app-email.js, template app-launch.html,
"App launch email" workflow; TypeSafe in tools/typesafe-exp/appstore_email.py). Offer: the first 10 to subscribe to Complete in the app
get a month free with COMPLETE10 (monthly) or RAFIQ10 (yearly), one code per subscription; the store webhook counts both together and
emails the owner to turn them off at 10. Unsubscribe requests arrive at support@ by email: take those people off by hand next time.
Next: the social post (TypeSafe: a "what you say in ruku" teaching reel ending on the App Store, then the owner on camera; tools/typesafe-exp/appstore_post.py).

**wip is live on main (12 Dec 2026).** The iPhone app was approved by Apple and released by the owner. main and wip had no common history, so the release is a
commit on main whose content is wip's and whose parents are old main and wip (no force-push). The old main is saved as branch `main-backup-2026-12-12`.
Pages needed a `.nojekyll` (a docs .md with `{{` broke the Jekyll build). To release again: `git commit-tree origin/wip^{tree} -p origin/main -p origin/wip`
and push that to main (a normal fast-forward), then check the Pages run and that rafiq-arabic.com serves the new files.

**Backend deployed from wip (4 Dec, #399):** the live Supabase functions only allowed https://rafiq-arabic.com, so the TestFlight app said
"You seem to be offline" (Ask Rafiq, recitation). Checked main vs wip (SQL is additive columns only, no function removed, no new required
secret), ran the funnel, store_webhook and emails tests (all pass), then ran **Backend deploy on wip** (it deploys the backend only, not the
website). Live functions now answer capacitor://localhost and https://localhost; other origins still get the site. Also live now: the tutor
server refuses non-Complete accounts after the free week (the site already did), Stripe sales/cancellations email support@ (#312),
`store-webhook` exists but answers 503 until the GitHub secret REVENUECAT_WEBHOOK_AUTH is set and Backend deploy is run again.
main is still the old website; the backend on wip is now ahead of it, so re-run Backend deploy if you change functions on wip.

**App fixes 4 Dec:** white flash between pages gone (RafiqViewController in SceneDelegate.swift gives the web view the light/dark paper colour; build-web.js adds the page background and a view transition). Start TestFlight builds by hand: Codemagic API (`POST /builds` appId 6aec9e13a0a8ad679f23fc1c, workflowId ios-release, branch wip); only ios-check runs on push.

**Still to do before Submit for Review:**
1. **Sign in with Apple** (DONE 4 Dec: provider on, secret valid to 2 Jun 2027 (re-run Supabase auth settings → apple), app return link added with `redirects`; works on TestFlight. Private Email Relay done 11 Dec: contact.rafiq-arabic.com + hello@ registered, SPF TXT on `contact` in GoDaddy DNS). Original note (guideline 4.8; the button shows once the provider is on). Owner made the Services ID `com.rafiqarabic.app.signin`
   and a Sign in with Apple key (.p8). Left: Supabase → Auth → Providers → Apple: Client IDs `com.rafiqarabic.app.signin,com.rafiqarabic.app`,
   secret = JWT from Team ID 4GU8WC494A + Key ID + .p8 (expires every 6 months: offered a workflow that renews it from GitHub secrets
   APPLE_SIGNIN_KEY / APPLE_SIGNIN_KEY_ID; owner's choice).
2. **Review account:** GitHub secret REVIEW_PASSWORD, then Supabase users → `review-account`.
3. **RevenueCat webhook:** DONE 4 Dec: secret REVENUECAT_WEBHOOK_AUTH set, Backend deploy run on wip, RevenueCat's webhook to
   .../functions/v1/store-webhook answers 200 (the function trims the secret and takes it with or without "Bearer"). Left: Apple's
   server notification URL (from RevenueCat's App Store app settings) in App Store Connect → App Information, production and sandbox.
4. Small Business Program (owner applied?); RevenueCat's "Could not check" on products should clear once the agreement is active.
5. Version page: screenshots (fresh ones from TestFlight), description from `app/store/listing.md` (update the subtitle line there if
   changed), review notes and sign-in; a Plans screenshot on each subscription. Then Submit.
6. Kanban: issues for all of the above (#341, #346, #351, #107), close what's done.

## The Madinah vlog (done, 1 Dec)
- Final files on Drive, folder "Rafiq videos/Madinah vlog": `madinah-vlog.mp4` (full, 1:53) and `madinah-vlog-phrases.mp4` (1:12);
  lighter copies in `brag-quiz/out/madinah-vlog/`. Editor: `brag-quiz/reels/umrah-vlog/vlog.py` (run `python3 vlog.py SRC WORK full|benefits`).
- **How the owner wants vlogs** (learned the hard way, keep it): a vlog is NOT the reel template. Clips in filming order; natural takes
  (cut only mistakes and retakes, keep pauses); never open on b-roll: he's on camera from frame one with a hook line on top and captions
  from the first word; b-roll only ever *over his voice*; no sfx, flicker, zooms, titles or grade; no fade from black (frame 1 is the thumbnail).
  Captions: heavy font (Inter Display Black), capitals, 3–4 words, the word being said in yellow; Arabic written properly in yellow
  (Noto Naskh Arabic) with the English under it. If he repeats a point, keep it once.
- Captions for posting (TypeSafe-tested, `tools/typesafe-exp/madinah_vlog_captions.py`): full = "A morning in Madinah 🕌🌅 … May Allah
  invite every one of you to His Messenger's city 🤲 …"; phrases = the 5-line list ending "the last one stops you getting tourist prices".
- It was filmed in **Madinah**, not Makkah.

## Other decisions from chat worth keeping
- Toilet: the course teaches حَمَّام (unit 10); "aqrab al-ḥammām" is a slip, the right form is أَقْرَبُ حَمّامٍ.
- The full audit's top actions are in `docs/full-audit.md`; the owner has agreed to put `wip` live after his phone test (#374) and
  confirmed units 13–16 and the starter Arabic are fine to ship (content check still to do).
- The body explorer was rebuilt (#392); the owner decides include or drop.
- The tutor server now answers only Complete and the free week (#250, live once `wip` reaches `main`).
