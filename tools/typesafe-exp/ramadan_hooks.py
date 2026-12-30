# Hooks for the owner's Ramadan talking-head reels (19 Dec 2026). The first line he says on camera, with the same words big on screen.
# Data: "less than 100 days till Ramadan" got 1,474 views; "same regret as last Ramadan" 409 and "biggest L" 447 (80-88% swiped in 3 s).
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/ramadan_hooks.py
# Result (19 Dec, 3 viewers x 2): 10min 5.22 > list 4.94 > imam 4.91 > fatiha17 4.63 > first_word 4.62 > regret 4.32 > taraweeh 4.22 > 100days 4.17
# (100days did best of the three on Instagram, so a number and a deadline work: the 10min hook has both, plus a promise).
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = "An Instagram reel: a young British Muslim man talks to camera about Ramadan and learning Arabic. His first line, also big on screen: "
H = {"regret": "Make sure you don't leave this Ramadan with the same regret as last Ramadan.",
     "100days": "You have less than 100 days until Ramadan.",
     "taraweeh": "This Ramadan you'll stand for about 20 hours of taraweeh. Here's how to understand any of it.",
     "fatiha17": "You'll say al-Fatiha over 500 times this Ramadan. Do you know what it means?",
     "10min": "If you start 10 minutes a day today, by Ramadan you'll understand half of your salah.",
     "imam": "Last Ramadan the imam cried in taraweeh and I didn't know why. This year I will.",
     "list": "3 things to do before Ramadan so it's not the same as last year. Number 2 changed my salah.",
     "first_word": "The first word you'll hear in taraweeh this Ramadan. Most people don't know what it means."}
WHO = {"uk20": "a 23-year-old British Muslim scrolling Instagram", "uk30": "a 34-year-old British Muslim parent scrolling Instagram",
       "revert": "a 28-year-old revert in the UK"}
Q = {"stay": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to keep watching past the first 3 seconds?",
              "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "share": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to share or save it?",
               "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(H, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:11} stay {s['stay']:.2f}  share {s['share']:.2f}  total {sum(s.values()):.2f}   {H[k]}")
