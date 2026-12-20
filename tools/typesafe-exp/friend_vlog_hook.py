# Hook for the evening vlog in Arabic (20 Dec 2026): the owner, still learning, tells his evening in simple Arabic: visited a friend on
# the seventh floor, drank tea, prayed Maghrib, alhamdulillah for a good friend. English captions big, Arabic under. Run: python3 this.
from concurrent.futures import ThreadPoolExecutor
# Result (20 Dec, 3 UK viewers x 2): simple 4.92 > rate 4.56 > understand 4.46 > friend 4.29 > noscript 4.23. Chosen: simple.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A 40-second Instagram reel: a young British Muslim man, still learning Arabic, tells his evening in simple spoken Arabic at dusk "
       "(visited a friend, tea, prayed Maghrib together, alhamdulillah for a good friend), with English captions. The hook on screen: ")
H = {"understand": "I told my evening in Arabic. How much can you understand?",
     "rate": "Rate my Arabic out of 10 (I'm still learning) 👇",
     "noscript": "Speaking Arabic about my day. No script. Can you follow?",
     "simple": "Simple Arabic you can use tonight: my evening, in 40 seconds",
     "friend": "What I said to describe my evening, in Arabic"}
WHO = {"uk22": "a 22-year-old British Muslim scrolling Instagram", "uk34": "a 34-year-old British Muslim learning Arabic", "revert": "a 28-year-old revert in the UK"}
Q = {"stay": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to keep watching past the first 3 seconds?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "engage": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to comment, save or share it?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(H, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:10} stay {s['stay']:.2f}  engage {s['engage']:.2f}  total {sum(s.values()):.2f}   {H[k]}")
