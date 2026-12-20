# Caption for the evening vlog in Arabic (20 Dec 2026). Run: python3 this.
# Result (20 Dec, 3 UK viewers x 2): tryit 4.30 > friend 4.25 > words 4.06 > count 3.81. "tryit" promises a reply to every comment: the owner's call.
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A 30-second Instagram reel: a young British Muslim man, still learning Arabic, tells his evening in simple Arabic at dusk (visited a friend "
       "on the seventh floor, tea, prayed Maghrib, alhamdulillah for a good friend), English captions big, Arabic under. Caption under it: ")
T = "#learnarabic #arabic #muslim #arabicforbeginners #ukmuslims"
C = {"count": f"How much did you understand before reading the English? Comment a number out of 5 👇 {T}",
     "words": f"5 sentences, all beginner Arabic: ṣadīqī (my friend), shaqqa (a flat), ṭābiq (floor). Which one did you know? 👇 {T}",
     "friend": f"Alhamdulillah for good friends 🤍 Tag the friend you'd pray Maghrib with, and tell me how much of my Arabic you understood 👇 {T}",
     "tryit": f"Try it yourself: say your evening in 3 Arabic sentences in the comments 👇 I'll reply to every one. {T}"}
WHO = {"uk22": "a 22-year-old British Muslim scrolling Instagram", "uk34": "a 34-year-old British Muslim learning Arabic", "revert": "a 28-year-old revert in the UK"}
Q = {"comment": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. How likely are they to comment?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "share": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. How likely are they to share or save it?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in C for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "c": C[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(C, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:7} comment {s['comment']:.2f}  share {s['share']:.2f}  total {sum(s.values()):.2f}")
