# Captions for g13-the, g14-past-we, g15-people (15 Dec 2026): three candidates each, scored like g12_caption.py.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
HOOK = "A 45-second Reel from Rafiq, a small account teaching the Arabic Muslims use. Hook: 'MOST people learn Arabic for years before they notice this trick!' "
END = " 3-2-1 each. Ends: how many did you get? Zero, one or two? Comment below."
V = {"g13": "It teaches kitab a book, al-kitab the book, ash-shams the sun: al- on the front means 'the', and before letters like sh and r the L goes silent. Then it quizzes bayt a house: what's 'the house'? and rajul a man: what's 'the man'?",
     "g14": "It teaches kataba he wrote, katabtu I wrote, katabna we wrote: -na on the end means 'we', the same -na as in Rabbana. Then it quizzes dhahaba he went: what's 'we went'? and sami'a he heard: what's 'we heard'? (sami'na wa ata'na, 2:285)",
     "g15": "It teaches muslim a Muslim, muslimun Muslims, mu'allimun teachers: -una on the end means a group of people. Then it quizzes muhandis an engineer: what's 'engineers'? and mu'min a believer: what's 'believers'? (qad aflaha al-mu'minun, 23:1)"}
T = "#learnarabic #arabic #arabicgrammar #muslim #arabicforbeginners"
CAP = {"g13": {"silent": f"Why do we say ash-shams and not al-shams? 🤫 The silent L, in 45 seconds. Then try the quiz: 0, 1 or 2? 👇 {T}",
               "the": f"How to say 'the' in Arabic, and the letters that swallow the L 👀 Watch, then beat the 3-2-1. Comment your score 👇 {T}",
               "rahman": f"You already say it in ar-Rahman and ash-shams. Here's the rule behind the silent L. Score yourself 👇 {T}"},
      "g14": {"rabbana": f"You say 'Rabbana' every day. That -na means 'we', and it works on every verb in the past 🤲 Try the quiz 👇 {T}",
               "we": f"'He wrote' → 'WE wrote' with two letters on the end. Learn it in 45 seconds, then 0, 1 or 2? 👇 {T}",
               "sami": f"The -na in 'Rabbana' unlocks every 'we did' in Arabic 👀 Watch, then beat the 3-2-1. Send this to your study buddy {T}"},
      "g15": {"muminun": f"There's a whole surah called al-Mu'minun. Here's what that ending means, in 45 seconds 👀 Try the quiz 👇 {T}",
               "people": f"One ending turns 'a Muslim' into 'Muslims', and it works for teachers, engineers and more. 0, 1 or 2? 👇 {T}",
               "plural": f"The easiest plural in Arabic? Watch, then beat the 3-2-1. Comment your score 👇 Send this to your Arabic study buddy {T}"}}
WHO = {"scroller": "a 22-year-old UK Muslim scrolling for fun", "learner": "a 34-year-old learning Arabic", "parent": "a 38-year-old UK Muslim mum"}
Q = {"engage": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to save, share or comment?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "follow": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to follow the account?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "fair": {"type": "score", "instructions": "`ctx` Caption: `h`. Does the caption avoid giving the quiz answers away and avoid overclaiming?", "criteria": ["No", "Partly", "Mostly", "Fully"]}}
jobs = [(v, k, w) for v in CAP for k in CAP[v] for w in WHO]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"ctx": HOOK + V[j[0]] + END, "h": CAP[j[0]][j[1]], "who": WHO[j[2]]}, Q)["answers"]), jobs))
for v in CAP:
    for k in CAP[v]:
        s = {q: sum(r[(v, k, w)][q]["score"] for w in WHO) / 3 for q in Q}
        print(v, f"{k:8}", " ".join(f"{q} {s[q]:.2f}" for q in Q), f"total {sum(s.values()):.2f}")
