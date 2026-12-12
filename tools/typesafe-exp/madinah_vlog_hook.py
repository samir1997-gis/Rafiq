# On-screen hook for the Madinah vlog (1 Dec 2026): the first 3 s are the owner on camera saying "SubhanAllah, I'm just sat here after
# Fajr salah in Masjid an-Nabawi"; which line on top keeps people watching a ~2.5 min vlog whose Arabic phrases start about 45 s in?
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("An Instagram Reel from Rafiq, a small account teaching the Arabic Muslims use. A natural vlog: the creator on camera at Masjid an-Nabawi "
       "in Madinah just after Fajr, the sunrise, the cold, the peace; then 5 Arabic phrases he says you need there (taxi fare, where is the market, "
       "the nearest toilet, the nearest restaurant, what time is Maghrib) and a tip to get local prices instead of tourist prices.")
WHO = {"scroller": "a 25-year-old UK Muslim scrolling for fun", "planner": "a 32-year-old planning Umrah next year", "follower": "an existing follower"}
H = {"need": "5 Arabic phrases you'll NEED in Madinah",
     "tourist": "How to stop paying tourist prices in Madinah",
     "morning": "A morning in Madinah + the Arabic you'll need",
     "before": "Watch this before you go to Madinah"}
Q = {"stay": {"type": "score", "instructions": "`ctx` The text on screen for the first 3 seconds: `h`. Viewer: `who`. How likely are they to keep watching instead of swiping?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "honest": {"type": "score", "instructions": "`ctx` The text on screen for the first 3 seconds: `h`. Does the video deliver what it promises?", "criteria": ["No", "Partly", "Mostly", "Fully"]},
     "save": {"type": "score", "instructions": "`ctx` The text on screen for the first 3 seconds: `h`. Viewer: `who`. How likely are they to save or share it by the end?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
jobs = [(k, w) for k in H for w in WHO]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
print(f"{'':10}" + "".join(f"{q:>9}" for q in Q) + "   total")
rows = [(k, {q: sum(r[(k, w)][q]["score"] for w in WHO) / 3 for q in Q}) for k in H]
for k, s in sorted(rows, key=lambda x: -sum(x[1].values())): print(f"{k:10}" + "".join(f"{s[q]:9.2f}" for q in Q) + f"   {sum(s.values()):.2f}")
