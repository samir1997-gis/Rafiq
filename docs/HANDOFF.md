# Handoff (2 Dec 2026)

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
