# Caption for the workbook's launch video (#417).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = "A 33-second reel launching 'Understand Your Salah', a 30 day Ramadan workbook: one line of the prayer a day, its words explained, traced and heard in the Rafiq app. It ends 'Comment SALAH and we'll send you the link'."
WHO = {"learner": "a 28-year-old UK Muslim who prays but doesn't understand the Arabic", "parent": "a 37-year-old UK Muslim parent of two", "scroller": "a 22-year-old UK Muslim scrolling for fun", "convert": "a 31-year-old recent convert to Islam"}
T = " #ramadan #salah #ramadan2027 #learnarabic #muslim"
CAP = {"door": "Open the door to your salah 🚪✨ One line a day for 30 days, until you know what you're saying to Allah. Comment SALAH and we'll send you the link 👇 Who are you doing it with this Ramadan?" + T,
       "made": "We made this for everyone who prays five times a day but wishes they understood it 🤍 One line a day for 30 days. Comment SALAH and we'll send you the link 👇" + T,
       "partner": "30 days, one line a day, 10 minutes. Send this to the person you'd do it with this Ramadan 🤍 Comment SALAH and we'll send you the link 👇" + T,
       "sujood": "You say subhana rabbiyal a'la in every sujood. Now you know what it means 🤍 Want the rest of your salah? Comment SALAH and we'll send you the link 👇" + T}
L = ["Very unlikely", "Unlikely", "Likely", "Very likely"]
Q = {"comment": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to comment SALAH?", "criteria": L}, "share": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to send it to someone?", "criteria": L},
     "sincere": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How sincere does it feel, rather than using Ramadan to sell?", "criteria": ["Using Ramadan to sell", "Somewhat salesy", "Mostly sincere", "Fully sincere"]}}
jobs = [(k, w) for k in CAP for w in WHO]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"ctx": CTX, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
print(f"{'':9}" + "".join(f"{q:>9}" for q in Q))
for k, v in sorted(((k, [sum(r[(k, w)][q]["score"] for w in WHO) / 4 for q in Q]) for k in CAP), key=lambda x: -sum(x[1])): print(f"{k:9}" + "".join(f"{x:9.2f}" for x in v))
