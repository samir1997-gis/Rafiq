# Captions for h12-tawakkul (22 Dec 2026), reach first: a comment anyone can answer, a share line, never the answer given away.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/tawakkul_caption.py
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("The caption under a 35-second animated Instagram Reel from Rafiq, a small account teaching UK Muslims Arabic. Hook: 'NEVER confuse tawakkul with THIS word.' "
       "It compares tawakkul (do your part, then trust Allah) with tawaakul (do nothing and call it trust), then the camel hadith (al-Tirmidhi 2517).")
WHO = {"uk22": "a 22-year-old British Muslim scrolling", "uk34": "a 34-year-old British Muslim learning Arabic", "mum": "a 40-year-old British Muslim mum"}
CAP = {"honest": "Be honest: was your week tawakkul or tawaakul? 🐪 One sound changes everything. Tell me below 👇 and send this to the friend who never ties the camel.",
       "one": "One sound turns trust in Allah into an excuse 🐪 Which one was your week, tawakkul or tawaakul? Comment below 👇",
       "camel": "“Should I tie my camel, or leave it and trust Allah?” 🐪 The answer he got is for every one of us. Which one was your week? 👇 Send this to the friend who never ties the camel.",
       "exam": "The exam, the job, the marriage search… have you tied your camel? 🐪 Comment tawakkul or tawaakul 👇 and send this to the friend who needs it.",
       "tie": "Tie the camel, or leave it and trust Allah? 🐪 Most of us have answered this one without realising. Watch to the end, then tell me: which one was your week? 👇",
       "two": "Two words, almost the same sound. One of them was your week 👀 Watch to the end and tell me which 👇 Then send this to the friend who never ties the camel 🐪",
       "exam2": "The exam, the job, the marriage search… which word have you really been living? 🐪 Tell me below 👇 and send this to the friend who needs it.",
       "stop1": "STOP having tawaakul ✋ No, that's not a typo. Did you know the difference? 👇 Send this to the friend who never ties the camel 🐪",
       "stop2": "Stop having tawaakul 🐪 (Not tawakkul. Read it again.) The exam, the job, the marriage search… which one have you been living? Tell me below 👇"}
Q = {"engage": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to comment, save or share?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "respect": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How respectful is it of the religion?", "criteria": ["Disrespectful", "Somewhat flippant", "Respectful", "Very respectful"]}}
jobs = [(k, w) for k in CAP for w in WHO]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"ctx": CTX, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in CAP: print(k, {q: round(sum(r[(k, w)][q]["score"] for w in WHO) / 3, 2) for q in Q})
