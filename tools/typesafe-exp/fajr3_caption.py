# Captions for the Makkah Fajr clip 3, "What happens when you forget Allah?", at-Tawbah 9:67 (2 Jan 2027).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("The caption under a 42-second Instagram Reel: the recitation at Fajr in Makkah of at-Tawbah 9:67, with Arabic and English on screen. Title: 'What happens when you forget Allah?'. "
       "The ayah: the hypocrites enjoin what is wrong, forbid what is right and close their hands. They have forgotten Allah, so He has forgotten them (left them, as the scholars explain; Allah never forgets).")
WHO = {"uk22": "a 22-year-old British Muslim scrolling", "uk34": "a 34-year-old British Muslim learning Arabic", "mum": "a 40-year-old British Muslim mum"}
CAP = {"four": "Four words that should stop all of us: “They forgot Allah, so He forgot them.” Recited at Fajr in Makkah 🕋 Allah never forgets; the scholars say it means He left them to themselves. What helps you remember Him every day? 👇",
       "busy": "Forgetting Allah doesn't happen in one day. It happens one busy day at a time. Listen to where it leads, recited at Fajr in Makkah 🕋 What's one thing that helps you remember Him every day? Someone here might need it 👇",
       "send": "Nobody decides to forget Allah. We just get busy. Listen to what this ayah says next, recited at Fajr in Makkah 🕋 Send it to someone you'd want to be reminded with, and tell us what keeps you close to Him 👇",
       "ask": "What happens when you forget Allah? Listen to the answer, recited at Fajr in Makkah 🕋 What helps you remember Him every day? 👇"}
Q = {"engage": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to comment, save or share?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "respect": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How respectful is it of the religion, and true to the ayah?", "criteria": ["Disrespectful", "Somewhat off", "Respectful", "Very respectful"]}}
jobs = [(k, w) for k in CAP for w in WHO for _ in range(3)]
with ThreadPoolExecutor(20) as ex: r = list(ex.map(lambda j: (j[0], ask({"ctx": CTX, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in CAP: print(k, {q: round(sum(a[q]["score"] for kk, a in r if kk == k) / 9, 2) for q in Q})
