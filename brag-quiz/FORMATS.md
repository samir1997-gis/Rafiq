# Our video formats (the owner's rule, 11 Oct 2026: when a format works, copy it exactly)

Every generated video uses one of these, built by the named function. Don't redesign a format that works; change the words.

| Format | Copy this | Build with | Proof it works |
|---|---|---|---|
| **One word traced to its root** | `j1-jumuah` | `root_video()` in `build_formula.py` | Jumuʿah: 1,433 IG views, 73 shares, 38% hold (day 1) |
| **A salah line, word by word** | `s3-samiallahu`, `f1-sujood` | `wbw()` in `build_formula.py` (build_series with the bed on) | Sujood: 1,729 IG views; Sami'a: 1,301 |
| **Word-change quiz** (we / she / past / plural) | `v3-drink` (Ashrabu) | `change()` in `build_formula.py` | Ashrabu: 2,007 IG views, 31 saves |
| **Salah word quiz** (what does it mean, 5-second countdown) | `q1-samia` | `build_quiz.py` + `quizzes.json` | 19 s average watch on a 17 s video (replays) |

What didn't work, so don't make more without a new idea: timed challenges on everyday words on TikTok (speed reading x2,
"3 seconds to answer", the POV chat: all stalled at 260-300 views). The speed reel did fine on Instagram (1,990 views).

## NEVER the pastel page (owner, 10 Nov 2026)
"I hate this colourful background… Scrap it. Don't ever use this again." The pastel page (`pastel()` in `build_formula.py`: soft colour blobs and bobbing doodles, used by the story-of-a-word videos h1-h4, u1, h11) is banned for every new video and carousel. **The rule now: motion graphics, in our colour scheme, light (cream `#F1ECE0`, ink `#17262B`) or dark (the graphics' deep teal `#14232a`, gold `#E9B949`), realistic and modern** (textured, lit, with depth and real movement, as `reels/scripts-gfx` a_makkah / a_drag / a_burn / a_boulder), never flat doodles on pastel.

## Every script, every format: hook → lock-in → body → rehook → body → CTA (owner, 19 Dec 2026)
Applies to every video and every script, animated or filmed: quizzes, word stories, salah lines, talking heads. From the audit
(`AUDIT-2026-12.md`: 80-89% swiped in 3 s on the long reels) and a format that works across niches.
1. **Hook (0-2 s):** a number, a deadline, a story or a surprising claim about THIS video's payoff, said and big mid-screen on frame 0.
   Never a general reminder ("don't have regret"), never a hook reused within a month. Test 3-6 with TypeSafe.
2. **Lock-in (2-5 s):** one line saying what they get if they stay ("By the end you'll know…", "Stay for the second one…").
3. **Body 1:** the one idea, shown, not only said (the Arabic on screen, word by word).
   **Ask, don't answer yet (owner, 22 Dec 2026).** Put a question in their head early and answer it later in the video, not straight away.
   Keep at least one question open until the last third, open a new one (the rehook) before or as you close one, and never let the hook give away the payoff.
4. **Rehook (~10-15 s):** one line that restarts curiosity ("But the Prophet ﷺ answered it in two words…").
5. **Body 2:** the payoff. (A third body block only if the video is long; aim for 20-35 s.)
6. **CTA that fits the video:**
   - **4 in 5 (pure content):** one action for reach: comment one word or a score ("Which one are you? Comment…"), share with someone
     specific, save, or follow ("Follow for one Arabic word a day"). No app, no link.
   - **1 in 5 (the app):** an aligned lead magnet: the free thing IS the video's topic ("Comment 20 and I'll send you the 20 words").
     Best once comment-keyword DMs are automatic (#389).

## The standard for EVERY video (owner, 12 Oct 2026; confirmed 15 Oct: it works, make ONLY this from now on)
Reference: **`g4-past-i`** (#254) (`g4()` → `change()` + `hook_in()` in `build_formula.py`). Proof: g4 had the best hold of any quiz
(42.7% still watching at 3 s vs 36-37%), 9.9 s average watch vs 6-7 s, 2.2k views on day 1. Every video we make from now on, of any
kind (quiz, root, salah line, data reel, carousel-to-video, edits where it fits), uses all of this; no video goes out without it.
1. **A spoken hook in Callum's voice** (`N2lVS1w4EtoT3dr4eOWO`): a bold, curiosity-first, clickbait-style line the video pays off,
   on screen from frame 0. **Not the same sentence every time** (owner, 15 Oct): same shape, new words. Lead with the shouted word,
   then the promise: "MOST people learn Arabic for years before they notice this trick!", "MOST of you will get the second one
   WRONG!", "ONLY 1 in 10 get the last one", "NOBODY told you this about your salah". Rafiq's voice (`Ywuz3KyW2N5pqKNpwcCL`) only
   says the Arabic.
2. **One word stressed, hard.** Spoken shouted (ElevenLabs `eleven_v3`, `"[shouting] MOST!"`, `stability` 0), in capitals on
   screen, huge on frame 0, then it **slams** down on the voice: crash (`brag-quiz/sfx/crash.wav`), screen shake, shockwave
   rings, sparks, flash, squash (`marks` `"loud"` in `hook_in`). Other key words: red, or a gold hand-drawn circle with a flash.
3. **Words come on one at a time** as they're said (word timings from the audio, `words_at()`), swooshing in from alternating
   sides with blur and a soft swoosh; a whip with a swoosh between sections.
4. **The page is never still**: numbers that fit the line count up all over the background (`HOOK_NUMS`), and a counter or
   timer ring for the key number.
   **The background must fit this hook's own words** (owner, 17 Oct 2026): the counting numbers and the "7 YEARS" timer were made
   for g4's "people learn Arabic for years" and mean nothing elsewhere. Give `hook_in(..., bg=(html, animate))` something from the
   hook itself (m2-barik: the moments people say mashallah, tagged as each phrase is said).
5. **A sound on every count**: a clear click (`brag-quiz/sfx/ref/click.wav`) on every tick of a timer or counter and on
   every countdown second (`count_down()`); the countdown stays **3-2-1**.
6. **Voiceover all the way through** (Callum): the question asked around the Arabic word, the rule, and a closing ask that
   invites a comment ("How many did you get? Zero, one, or two? Comment down below!"), **heard in full** before the end.
7. **Rafiq's voice level with Callum's**: the app's recordings go in with `say_up()` (about -19 LUFS), never plain `c.say()`.
8. **The hook page font is Fredoka** (round, bubbly; `brag-quiz/fonts/`), our colours always.
9. **Then the checklist below**, as always (frame 0, -16 LUFS, the bed, no silences, preview sheet, TypeSafe, share line).

## The root format, exactly (from j1-jumuah)
1. **0-6 s:** the hook question ("Why is Friday called الجُمُعَة?") with the big word on screen from the first frame; the root
   letters turn red; "ج م ع = to gather"; **the payoff line answers the hook by about 4 s** ("The day of gathering.").
2. **7-12 s:** "Once you see it, it's everywhere:" **two** related words, each with its meaning and a line on why it matters.
3. **12-20 s:** "Your turn": one more word, the root as a hint, 3-2-1, the answer, then a **"Send this to …" ask** that fits the moment.
4. End card. About 25 s. The fountain bed underneath.

## Before sending any video (the mistakes we've made)
- [ ] **It copies the format above**, not a variation (a1-adhan skipped the payoff and the second section and did a third as well).
- [ ] **The fountain bed is on.** It's one file, `brag-output-v6/composition/assets/sfx-gen/fountain.mp3`, added by
      `Comp` in `build_teach.py` (volume 0.1, looped to the video's length). **Never pass `bed=False`**:
      `build_series`, `build_ten` and `build_social` default to off, and `build_formula2`, `build_mix` and `build_wild`
      switch it off. Use `wbw()` / `change()` / `root_video()`, or `Comp(..., bed=True)` / `c.bed = True`. Check:
      no stretch of the finished video is silent (`ffmpeg -af silencedetect=n=-50dB:d=0.25` finds nothing).
- [ ] **Loudness about -16 LUFS** (`--level`, or loudnorm for `build_quiz.py` videos).
- [ ] **Every Arabic word is voiced**: the app's recording, or an ElevenLabs line in the Rafiq voice (`Ywuz3KyW2N5pqKNpwcCL`,
      `brag-quiz/voice/*-lines.json`, run the "ElevenLabs voices" workflow with `speak`).
- [ ] **A preview sheet checked** for overlapping text, missing glyphs (ﷺ needs the Arabic font; × isn't in Anton) and wrapping.
- [ ] **The caption never gives the answer away** (a1's "right next to your eyes 👂" did) and repeats the hook question.
- [ ] **A share line** on screen and in the caption ("Send this to …").
- [ ] **When to post**: tie it to its moment (Jumuʿah on Friday morning, the adhān at Fajr, Ramadan words in Ramadan).
- [ ] **Cover = the first frame** (the question), never the end card.
- [ ] **Frame 0 is never empty**: the question and the big word are on screen from the very first frame, nothing fades in from
      blank. Run `python3 brag-quiz/check_frame0.py <video>.mp4` on every video before it goes in the folder; it must say `ok`.
      (q4-azim opened blank and most TikTok viewers left at 0:01; on 12 Oct 12 of 23 scheduled videos did the same.)
- [ ] **Captions checked with TypeSafe** (`tools/typesafe-exp/`).
- [ ] **Nothing in the top 150 px, logo included** (of 1920): Instagram lays the account name over it (owner, 24 Dec 2026, h13-fakhr).
- [ ] **The order: hook, build, then the rehook about halfway** (owner, 26 Dec 2026, h15-kahf: "there's no point of hooking and then
      rehooking them straight away because they haven't even lost their attention yet").
- [ ] **A reason to share and a reason to comment, in the middle, where it makes sense** (owner, 26 Dec 2026: most people don't reach the end).
      It grows out of the line before it; a blunt "send them this" feels cheap (`tools/typesafe-exp/kahf3d_share.py`).
- [ ] **Captions sit around the middle of the screen, not at the top** (owner, 26 Dec 2026, h14-walad: "peoples eyes don't
      naturally go up, they like to sit around the middle"). Centre the caption block at about 800 to 1,000 px of 1920, and
      compose the scene round it: the subject goes above or below the words, never behind them.
- [ ] **The claim is checked against sources, not just the voice**: grammar against the Arabic (m1 said mashallah is "for the past"
      because شاءَ is past tense, but إِنْ شاءَ اللهُ has the same past form), anything religious against the hadith or tafsir, cited on screen.
- [ ] **The hook is bold** (owner, 1 Jan 2027: "you always tend to play it too safe… not always exactly true but something you clarify later on. Sometimes controversial. Have shock factor").
      The video clarifies it. The shock is about us, never a false statement about what Allah or the Prophet ﷺ said.
- [ ] **A spoken hook** (owner, 12 Oct 2026): a bold, curiosity-first opening line ("Most people learn Arabic for years before they
      notice this trick"), on screen from frame 0 and spoken in the hook voice, **Callum** (`N2lVS1w4EtoT3dr4eOWO`, ElevenLabs);
      the Rafiq voice stays for the Arabic. The line can tease, the video must pay it off. `change(..., hook=(words, marks, mp3))` (`hook_in`) in
      `build_formula.py` does it for the word-change quizzes.
- [ ] **Moves like `MOTION-STYLE.md`**: voice-led, every move on its word, our colours (never the reference's).
- [ ] **The last line is heard in full**: transcribe the last 7 s of the finished video (faster-whisper) and check every word of
      the closing ask is there (g4's "Comment down below!" was cut off on 12 Oct because the end card was shorter than the line).
- [ ] **A click on every countdown second** (`count_down()` in `build_formula.py`); the countdown stays 3-2-1.
- [ ] **What's sent is ready to post** (the owner posts the chat file straight to Instagram/TikTok): quizzes rendered with
      `--crf 10`; reels under the 30 MB send limit as HEVC two-pass (`-tag:v hvc1`), never an H.264 squeezed to fit.
      The full-quality file also goes to the owner's Drive ("Rafiq videos"): `python3 tools/drive-upload.py <file>`, link in the reply.
