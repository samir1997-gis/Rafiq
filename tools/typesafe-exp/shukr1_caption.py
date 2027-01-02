# Captions for shukr video 1, "Don't plan 2027 yet" (2 Jan 2027), reach first.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("The caption under a 95-second Instagram Reel, the founder of a small account teaching UK Muslims Arabic talking to camera at the new year. Hook text: 'DON'T PLAN 2027 YET'. "
       "Before planning, be thankful for 2026: shukr was used for an animal that shows the little food it's given, so shukr is gratitude that shows; thank Allah, then the people who were there for you "
       "(hadith, Abu Dawud 4811: whoever does not thank people has not thanked Allah); then 'If you are thankful, I will surely give you more' (Ibrahim 14:7).")
WHO = {"uk22": "a 22-year-old British Muslim scrolling", "uk34": "a 34-year-old British Muslim learning Arabic", "mum": "a 40-year-old British Muslim mum"}
CAP = {"one": "Before you write one goal for 2027, name one thing Allah gave you in 2026 🤲 Write it below 👇 Then send this to someone who was there for you last year.",
       "list": "Your 2027 list can wait. Who got you through 2026? 🤍 Send this to them, and tell me one thing you're thankful to Allah for 👇",
       "who": "Who was there for you at your lowest in 2026? 🤍 Don't plan 2027 until you've thanked them. Send them this, then write one blessing from last year below 👇",
       "asked": "Everyone's asking Allah for more in 2027. Have you thanked Him for 2026 yet? 🤲 One blessing from last year, go 👇 And send this to someone who was there for you.",
       "short": "Don't plan 2027 yet. One thing from 2026 you're thankful to Allah for? 👇"}
Q = {"engage": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to comment, save or share?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "respect": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How respectful is it of the religion?", "criteria": ["Disrespectful", "Somewhat flippant", "Respectful", "Very respectful"]}}
jobs = [(k, w) for k in CAP for w in WHO for _ in range(3)]
with ThreadPoolExecutor(20) as ex: r = list(ex.map(lambda j: (j[0], ask({"ctx": CTX, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in CAP: print(k, {q: round(sum(a[q]["score"] for kk, a in r if kk == k) / 9, 2) for q in Q})
