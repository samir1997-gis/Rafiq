# Tawakkul vs tawākul, the realistic film (`tawakkul-final`, 23 Dec 2026), 40.7 s

**Superseded by `tawakkul-final-stop` (owner, 23 Dec):** the same film with the second trial reel's opening: "STOP! That might NOT be tawakkul!" /
"There's another word that sounds almost the SAME. And it might be the one YOU'VE got." (`HOOK=stop`, 42.1 s). The rest is unchanged.

Trial reels compared (both about 35 s, near enough the same body; reel 2 read off its graph 4 hours in, so ±2):

| | Skip rate | 3 s | 5 s | 8 s | 15 s | 31 s | end |
|---|---|---|---|---|---|---|---|
| 1 "NEVER confuse tawakkul with THIS word!" | 51.2% | 51% | 38% | 27% | 22% | 14% | 3% |
| 2 "STOP! That might NOT be tawakkul!" | 39.5% | 65% | 49% | 39% | 29% | 21% | 4% |

Reel 2 at 4 hours: 1,270 views (none in the last 2 hours), 11 s average, 38 likes, 7 saves, 0.3% shares, 0 comments, 1 follow. After 8 s both keep about
half of who's left, so the gain is the opening's. Both lose everyone on "send this to the friend…": don't end on it.

Remade from the first reel's trial figures (skip rate 51.2%; still watching: 77% at 1 s, 51% at 3 s, 38% at 5 s, 27% at 8 s, 14% at 31 s, 3% at 34 s).
People left at 3-8 s (flat word cards, a slow lead-in) and at the "Send this to…" ending; the story in the middle held. So the camel is on screen from
frame 0, the man's question starts at 6 s, and the ending is a question about them. Built by `reels/tawakkul/film.py` and `film_text.py`; credit line in `reels/tawakkul/CREDITS.md`.

| Part | Said |
|---|---|
| Hook | "NEVER confuse tawakkul with THIS word." |
| Lock-in | "They BOTH look like trusting Allah. Only ONE is." |
| Question | "Do I TIE my camel, or leave it loose, and trust Allah?" "A man asked the Prophet ﷺ." |
| Rehook 1 | "If you really trust Allah, you let GO of the rope… right?" |
| Answer | "NO!" اِعْقِلْها وَتَوَكَّلْ "Tie it. AND trust." |
| Word | تَوَكُّل "Revise for the exam. Apply for the job. THEN leave the result to Allah." |
| Rehook 2 | "So what do you call it when you DROP the rope and call it trust?" |
| Answer | تَواكُل "Two small sounds change… and the camel's gone." |
| Ending (owner) | "Ask yourself this. Are you framing INACTION as tawakkul?" |

---

# Tawakkul vs tawākul (h12-tawakkul, animated word story, pure content: no app), 35 s

**Re-cut 22 Dec 2026 (owner): the answers come late.** The first cut's hook gave the point away and explained both words in the first half.
Now a question opens early, the wrong answer is offered before the right one, and tawākul isn't named until the last third (FORMATS.md, "Ask, don't answer yet").

| Part | A `-never-2` | B `-stop-2` (acted, v3 tags) | Question |
|---|---|---|---|
| Hook | "NEVER confuse tawakkul with THIS word!" | "STOP! That might NOT be tawakkul!" | OPENS 1: which word? |
| Lock-in | "It sounds almost the same. And it might be the one you've got." | "There's another word that sounds almost the SAME. And it might be the one YOU'VE got." | still open |
| Story | "But a man asked the Prophet ﷺ: should I tie my camel, or leave it loose and trust Allah?" | same | OPENS 2 |
| Rehook 1 | "Trusting Allah means you leave it loose… right?" | same | the wrong answer; the camel walks off |
| Answer | "No! He said…" اِعْقِلْها وَتَوَكَّلْ "Tie it. AND trust." | same | CLOSES 2 (sunrise) |
| Word | تَوَكُّل "You do your part, then you trust Allah with the result." | same | |
| Rehook 2 | "So what do you call it… when you DON'T tie it?" | same | 1 again, back in the dark |
| Answer | تَواكُل "One stretched sound. You do nothing, and call it trust." | same | CLOSES 1 |
| Ask | "So, which one was your week? Comment below. And send this to the friend who never ties the camel." | same | theirs |

**Third hook, `-tawaakul` (owner's wording, `VERSION=taw`):** "STOP having tawaakul!" (Rafiq says the word, since Callum says both alike), then "No, I did NOT say
tawakkul! It's another word, almost the SAME. And it might be the one YOU'VE got." The rest is B. The word is named at once, its meaning only at the end.
Never strike a line through تَوَكُّل: it reads as if tawakkul were wrong. TypeSafe hook: 5.3 of 9, the lowest of the three.

TypeSafe (`tools/typesafe-exp/tawakkul_hook4.py`): hooks of 9: A 6.7, B 6.1 (first cuts 6.6 and 6.0). Whole script, wanting an answer halfway: 0.96 → 1.55 of 3.
Lines: `brag-quiz/voice/tawakkul-v2-lines.json`. The first cut, below, is kept for the record.

---

# Tawakkul vs tawākul (h12-tawakkul, animated word story, pure content: no app), ~30 s

Hook tested with TypeSafe (`tools/typesafe-exp/tawakkul_hook3.py`, 22 Dec): "NEVER leave your camel untied and call it tawakkul" 7.48 of 9,
the best of seven (round 2's "You might not have tawakkul" 7.34). It also puts the story on frame 0: the camel is loose until the answer.
Source: al-Tirmidhī 2517 ("Tie it, and trust"), graded ḥasan. Lines: `brag-quiz/voice/tawakkul-lines.json`.

| Part | Said | On screen |
|---|---|---|
| Hook | "**NEVER** leave your camel untied, and call it tawakkul." | night desert, the camel walking off, its rope trailing; NEVER slams |
| Lock-in | "Arabic has a different word for that. And by the end, you'll know which one you've got." | the empty post, the two words as a question |
| Body 1 | تَوَكُّل: "You do your part… then you trust Allah with the result." | a seed is planted, hands raised, rain, it grows |
| Body 2 | تَواكُل: "Stretch one sound… and now you do nothing, and call it trust." | the alif stretches; someone lying down, bare ground |
| Rehook | "A man asked the Prophet ﷺ… Should I tie my camel and trust Allah? Or leave it loose, and trust Allah?" | the man, the camel, the post, two choices |
| Payoff | اِعْقِلْها وَتَوَكَّلْ "Tie it. **AND** trust." | the rope pulls tight; the sun comes up on "and trust" |
| CTA | "So which one was your week? Comment tawakkul, or tawākul. And send this to the friend who never ties the camel." | the two words to comment |

## Version B, the "STOP" hook (owner, 22 Dec 2026)
"**STOP** having tawakkul! You left your camel untied. That's **NOT** tawakkul!", said by a frustrated person, half shouting; the rest of the
script is the same. The second sentence has to follow at once: alone, the hook tells people to stop trusting Allah. On screen the word is
in quote marks. Every line of Callum's has its own feeling (ElevenLabs v3 tags, `brag-quiz/voice/tawakkul-stop-lines.json`): exasperated →
warm → sarcastic → intrigued → firm, then excited → challenging → playful. Rafiq's Arabic is shared with version A.
