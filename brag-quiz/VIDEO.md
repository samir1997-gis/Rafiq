# Making Rafiq videos: every rule

One file for every video we generate or edit. Dates are when the owner decided. The newest decision wins: when a rule changes, replace the line.
How we post and what to make next: `IDEAS.md`. Steps for editing his footage: the `edit-reel` skill.

**Waiting for the owner's answer (2 Jan 2027, #424).** Until then, work this way:
- The red flicker is optional as an opening.
- The Callum standard (section 6) is for quizzes and short teaching videos. On 15 Oct 2026 the owner said "make ONLY this", and has asked for other kinds since.
- A story may run longer than 20-35 s.
- Real recitation may be used. The October promo guide said none at all in promos.
- TypeSafe doesn't choose hooks: that comes from one result, not from the owner.

## 1. Which kind is it?
| Kind | Follow | Sound |
|---|---|---|
| Quiz or short teaching video | sections 2-7 and **the standard** (6) | Callum + Rafiq, fountain sound underneath, -16 LUFS (loudness) |
| Animated story or film | sections 2-7, own look | a voice that suits it, -16 LUFS |
| Text only, no voice | sections 2-4, 7 and the quiet style (5) | soft effects, about -18 LUFS |
| The owner talking | sections 2-5, 7 and **his footage** (8) | his voice, -14 LUFS |
| Vlog | sections 3, 4, 7 and **vlogs** (9), not the template | his voice |

When a format works, **copy it exactly and change the words** (11 Oct 2026).

## 2. The script
**Order: hook, a reason to stay, build, rehook about halfway, payoff, one short ask.**
1. **Hook (0-2 s).** Bold, sometimes controversial, with shock factor; "not always exactly true but something you clarify later on" (owner, 1 Jan
   2027: "you always tend to play it too safe"). Offer several, as screen text and as the spoken line, bold ones first, and mark the line that
   clarifies each.
   - **The limit:** the shock is about us, never a false statement about what Allah or the Prophet ﷺ said or accepts.
   - About this video's own payoff, never a general reminder. Not reused within a month. No more "most people study Arabic for years" (30 Dec 2026).
   - Spoken in English from the first moment, as well as on screen.
   - TypeSafe can flag a problem; it doesn't pick the winner. Trial reels do.
2. **A reason to stay.** One line on what they get by staying.
3. **Ask, don't answer yet (22 Dec 2026).** Put a question in their head early and answer it later. Keep one open until the last third. The
   hook and the lines after it never give the payoff away.
4. **Rehook about halfway (26 Dec 2026)**, never straight after the hook: "they haven't even lost their attention yet".
5. **A reason to share and a reason to comment, in the middle (26 Dec 2026)**, because most people don't reach the end. Each grows out of the
   line before. "Who came to your mind just now? Make sure they know this too" works; a blunt "send them this" feels cheap.
6. **The end:** one short ask anyone can answer. People leave on a "send this to…" ending.

Show it, don't only say it. One idea per video. **20-35 s** for quizzes and teaching; a story may run longer if a question stays open.

## 3. Arabic and sources
- Check every claim against a source, not memory: grammar against the Arabic, anything religious against the Qur'an, hadith or tafsir, cited on
  screen. A scholar's explanation is "scholars say", never the Prophet's ﷺ words. If the origin of a word is disputed, leave it out or say so.
- **An ayah or hadith always goes in the cream pop-up box** with the Arabic, the meaning and the reference (panel kind `card` in
  `reels/template/layers.html`). Never loose Arabic (1 Jan 2027). Captions carry on underneath.
- **The Qur'an is only ever recited by a real reciter**, in whole phrases, with nothing playing under it. Never a generated voice.
- Arabic is fully vowelled and every Arabic word is heard. New Arabic gets a teacher's glance.
- Draw Arabic in Chromium: ffmpeg's subtitles break it. Check marks sit on the word and ﷺ shows.
- Put what's in a reel's `CREDITS.md` in the caption.

## 4. Honest and respectful
- "Free for a week", never just "free". No invented testimonials. A staged result is never shown as typical. Percentages in a quiz ladder are a
  game, not data. Don't say we follow *Al-ʿArabiyyah Bayna Yadayk*, or promise "fluent".
- No jokes on religious phrases. No film clips, other brands' logos or fonts, or reused audio.
- Ramadan: say "expected" for dates, keep the selling soft, and never lead with the price.

## 5. Look and movement
- **Never the pastel page (10 Nov 2026):** "I hate this colourful background… Don't ever use this again." No colour blobs, no doodles
  (`pastel()`, `build_pop_carousel.py`). Motion graphics in our colours, realistic and modern: lit, textured, with depth. Same for carousels
  (`build_sheet_carousel.py`).
- **Colours:** paper `#F1ECE0`, ink `#17262B`, deep teal `#14232a`, verdigris `#2E7263`, gold `#E9B949` (`#A8842C` on paper), red `#C8372D`, sparingly.
  Borrow a reference's style, never its colours or shapes.
- **Type** (`fonts/`): Anton for titles and captions; Fredoka for the quiz hook page; Karla with Instrument Serif italic for motion graphics;
  IBM Plex Sans Arabic for Arabic.
- **Captions sit around the middle of the screen (26 Dec 2026)**, block centred about 800-1,000 px of 1,920. Put the subject above or below the
  words, never behind them.
- **Nothing in the top 150 px**, logo included: Instagram covers it. Keep hook text within 900 px wide.
- **Frame 0 is whole:** the question or claim, big, mid-screen, bright and readable. It's the cover, never the end card.
- **People are faceless** when drawn, and so is the Rafiq character.

**Movement**
- The voice drives it: every move lands on its word, timed from the audio, never guessed.
- Nothing just appears: everything comes in and leaves with motion. Something moves at least every second. One idea on screen at a time.
- One continuous scene per moment; don't cut away in the middle of it.
- The background fits this hook's own words: no counting numbers that mean nothing here.
- **Everything eases (27 Oct 2026), nothing linear:**

| What | Ease | GSAP |
|---|---|---|
| Arriving | out | `power3.out`, `expo.out` |
| Leaving | in | `power2.in`, `power3.in` |
| Pills, buttons, cards, tiles | slight overshoot | `back.out(1.4)`, at most 1.7 |
| Moving across, lines being drawn | in and out | `power2.inOut` |
| Counters | out | `power2.out` |

A big overshoot only once per video, on the slammed word. Ready-made moves (camera, whip, blur-zoom, glow, drawn circle, counter, pills,
highlighter, typewriter): `reels/quran-count/build2.py`.

**The quiet style (20 Oct 2026; `reels/ghurabaa-quiet/build.py`):** dark page, cream and gold. Each beat has a short italic serif headline and one
thing in the middle; beats blur into each other, no camera moves; one big gold reveal. One soft whoosh per scene, tiny ticks, one low thump
(`sfx/soft/`).

## 6. The standard for quizzes and short teaching videos
From `g4-past-i` (12 Oct 2026), our best-held quiz. Build with `build_formula.py`.
1. **Callum** speaks all the English, from a spoken hook to the closing ask. **Rafiq's voice only says the Arabic**, as loud as Callum (`say_up()`).
2. **One word is shouted** and slams on: crash, shake, flash. Not more than one. A calm hook suits a story.
3. Words come on one at a time as they're said, from alternating sides.
4. The page is never still, and a number that matters counts up.
5. A click on every tick. The countdown is **3-2-1**.
6. The ask ("How many did you get? Zero, one, or two?") is heard in full.
7. The soft fountain sound runs underneath, and no stretch is silent. Never `bed=False` (`build_series` and `build_ten` still leave it off).

| Format | Copy | Build with |
|---|---|---|
| A word traced to its root | `j1-jumuah` | `root_video()` |
| A salah line, word by word | `s3-samiallahu`, `f1-sujood` | `wbw()` |
| Word change (I, we, she, past, plural) | `v3-drink`, `g4-past-i` | `change()` |
| A rule taught, then quizzed | `g6-i-she` | `rule_quiz()` |
| What does this salah word mean? | `q1-samia` | `build_quiz.py` (old: a 5-second countdown and no Callum, so update it first) |
| Ladder, each word harder | `l1-ladder` | `ladder()` |
| Teaching over finished 3D scenes | `t5-questions` | `reels/questions/film.py` |

- **Root video:** the hook question with the big word; letters turn red; two related words; then "your turn": one more word, 3-2-1.
- **Ladder:** order words by real difficulty (the Kelly list's levels, then common sense).
- If the owner will film himself underneath, keep everything in the top 1,150 px.
- Didn't work: timed challenges on everyday words, and the POV chat, on TikTok.

**Making it**
```
python3 brag-quiz/build_formula.py <id>
cd brag-quiz/out/<id>/composition && npx -y hyperframes@0.8.153 render --crf 10 -o ../<id>.mp4 && cd -     # or framecap.py if it crashes
python3 brag-quiz/build_formula.py <id> --level
```
**Voices:** write `voice/<id>-lines.json`, push it, run the "ElevenLabs voices" workflow on your branch: command `speak`, args
`brag-quiz/voice/<id>-lines.json|brag-quiz/voice/<id>|no`. It commits the mp3s; pull.

| Voice | Id | Settings |
|---|---|---|
| Callum, hook | `N2lVS1w4EtoT3dr4eOWO` | `eleven_v3`, stability 0, `[shouting] MOST! [normal] of you…`; make 2-3 takes |
| Callum, other lines | the same | stability 0.35, style 0.45, speed 1.05 |
| Rafiq, Arabic only | `Ywuz3KyW2N5pqKNpwcCL` | the app's own recording if there is one; else stability 0.5-0.6, style 0-0.1, speed 0.9 |
| Whisper | `fVuWNAenroiPw4RbRYuE` | `eleven_v3`, stability 0, `[whispering]`; half a second between sentences, tempo at most 1.22 |

A word ending in a doubled letter comes out with an extra "-a": write it with a sukun (جَدْ) and have the owner listen.

## 7. Before sending any video
- [ ] Frame 0: `python3 brag-quiz/check_frame0.py <video>` says `ok`.
- [ ] Hook bold, and the line that clarifies it is there. Answers held back. Rehook about halfway. Share and comment reasons mid-video.
- [ ] Captions mid-screen; nothing in the top 150 px; frames from every section checked for overlaps, missing letters and blank moments.
- [ ] Every claim has a source; every ayah or hadith is in the box.
- [ ] Loudness right for its kind (section 1), peaks under -0.5 dBFS, no silent gaps (`silencedetect=n=-50dB:d=0.25`).
- [ ] Listened to or transcribed: every line is heard in full, the last one especially.
- [ ] **The full-quality file is on the owner's Drive, every time, without being asked (1 Jan 2027):**
      `python3 tools/drive-upload.py --sub "Batch name" <files>`. Give the link. The chat copy is only a preview (HEVC, `-tag:v hvc1`, under 30 MB).
- [ ] One file per version, named so he can tell them apart, and its length checked (a half-written file was sent once).
- [ ] The caption asks the hook's question without copying the shouted line, never gives the answer away, adds something, and is checked with TypeSafe.
- [ ] The video is in `IDEAS.md`'s made list, and its issue is closed.

## 8. The owner's footage
Use the `edit-reel` skill and `reels/template/` (options in its README). **Watch the footage first**, not just the transcript.

**Cuts (1 Jan 2027: a batch was sent back twice for these)**
- **Every cut is bang on:** it starts on the first sound of the word, never on a breath or dead air, and ends as the last word dies away (his word
  endings are soft). Silence at a join stays under about 0.3 s. Pauses for effect stay; thinking pauses go.
- **One clean take of every line.** Transcripts hide stumbles, repeats and clipped words: run `reels/shukr/listen.py` on the cut and on the finished
  file, and read all of it. Never set a cut from the transcript's word times.
- **Never looking down at his phone.** Check his eyes through the whole video, 6 frames a second. Fix it by leading the picture past the glance,
  covering it with a full-screen card that shows what he's saying, or dropping the line. Never with a flicker, never by shortening a word.
- If he says he's cut it himself, only caption and grade. If he says "as recorded", don't touch the voice.

**Picture**
- It must look better than it came in, and natural. **Phone or dark footage:** no heavy grade, big zoom or sharpening, they bring up grain; denoise first
  (`hqdn3d=5:4:8:6`) and lift shadows gently. Zoom into the dark corners of a finished frame to check.
- Well-lit DJI footage takes the full look: `reels/template/grade.txt`. Flat-colour DJI footage (D-Log M) needs a lift first. Never darken his face.
- Crop out the DJI mark, and his phone if it's in shot.

**Effects:** short bursts between calm talking shots.
- **Captions** build word by word, small white Anton, the key word big in gold; never a plain subtitle line or a bubbly box.
- **Titles sit behind his head**, so it covers part of the word. Check a still.
- **Zoom builds, then releases:** in, in, in, out, one step per stressed word, back out as the section ends.
- **Flicker** (red frame, his own shots only, never app screens) is one way to open. Use it on purpose, not to hide something.
- **Split frame** for a list or a "how".
- **Sound:** a short crisp effect on each visual change, never the same twice running, well under his voice (`sfx_rules.py`). The ayah box gets
  only a soft whoosh. Place sounds on the real start of the word, not the transcript's time.
- **Voice:** clean before you lift it, then one fixed gain to about -14 LUFS. The same voice chain for every video in a batch.

**His Arabic:** caption the correct form, and tell him which words came out slightly wrong.

**After any change to the cut or captions,** clear `front/` and `back/`: the template skips frames it has already drawn.

## 9. Vlogs
- Clips in the order filmed, natural takes: cut only mistakes and retakes. If he repeats a point, keep it once.
- He's on camera from frame one with a hook line and a spoken English hook. B-roll only over his voice.
- No effects, flicker, zooms, titles or grade, and no fade from black. Footage too dark to read may be denoised and lifted.
- Captions: Inter Display Black, capitals, 3-4 words, the word being said in yellow; Arabic in yellow (Noto Naskh Arabic) with the English under it.
- Examples: `reels/umrah-vlog/vlog.py`, `reels/friend-vlog/`.

## 10. Asking the owner to film
- Sit low, a third of the frame free above the head; soft light from the side, darker room, warm lamp behind.
- DJI Mic on and its gain up (recordings come in quiet); 4K, 24 or 30 fps, exposure locked on the face.
- Learn the line, then look at the lens: no reading off the phone. 5-10 B-roll clips of 2-3 s help.
- Screen recordings: portrait, light mode, Do Not Disturb, slow one-finger scrolling, 2 s still on anything to read, signed in first.
