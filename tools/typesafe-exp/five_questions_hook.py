# Hook for t5-questions (owner, 30 Dec 2026, #411): the five question words مَنْ ما أَيْنَ مَتى لِماذا, each in a sentence. A fresh hook, not
# "most people study Arabic for years". Used to compare, not to choose alone: it picked the wrong Dajjal hook (IDEAS.md, h15-kahf).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("The first line, spoken and big on screen from frame 0, of a 43-second Instagram reel from a small account teaching the Arabic Muslims use. "
       "The reel teaches who, what, where, when and why in Arabic (man, ma, ayna, mata, limadha) on one board, then a short example of each "
       "(Who is this? What is this? Where is the mosque? When is the prayer? Why are you learning Arabic?), and ends on 'man rabbuka', "
       "'Who is your Lord?', the first question in the grave (Abu Dawud 4753).")
WHO = {"scroller": "a 22-year-old UK Muslim scrolling for fun", "learner": "a 34-year-old who has tried to learn Arabic before and given up", "revert": "a 30-year-old revert"}
CAP = {"grave": "The FIRST question in your grave starts with one of these five words.",
       "man": "In Arabic, MAN doesn't mean man. It's a question.",
       "anything": "FIVE words, and you can ask anything in Arabic.",
       "stuck": "You land in Makkah and you're LOST. Can you ask one question in Arabic?",
       "years": "MOST people learn Arabic for years before they notice this trick!"}
Q = {"stop": {"type": "score", "instructions": "`ctx` Opening line: `h`. Viewer: `who`. How likely are they to keep watching past the first 3 seconds?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "finish": {"type": "score", "instructions": "`ctx` Opening line: `h`. Viewer: `who`. How much does the line make them want to stay to the end for an answer?", "criteria": ["Not at all", "A little", "Quite a lot", "A lot"]},
     "respect": {"type": "score", "instructions": "`ctx` Opening line: `h`. Is the line respectful of the religion and honest about the video?", "criteria": ["Disrespectful or misleading", "Questionable", "Fine", "Fully"]}}
jobs = [(k, w) for k in CAP for w in WHO for _ in range(2)]
with ThreadPoolExecutor(24) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in CAP: print(f"{k:9}", {q: round(sum(a[q]["score"] for (kk, _), a in res if kk == k) / 6, 2) for q in Q})
