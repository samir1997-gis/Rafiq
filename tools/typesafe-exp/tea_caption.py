# Caption for the 9 s tea clip (21 Dec 2026). Run: python3 this.
# Result (21 Dec, 3 UK viewers x 2): tag 4.36 > order 4.32 > shay 4.16. Close: "tag" wins on shares, "order" on comments.
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A 9-second Instagram reel: a young British Muslim man in a café, still learning Arabic, holds up his tea and says in simple Arabic "
       "'ashrabu ash-shāy' (I'm drinking tea) and 'hādhā kūb' (this is a cup), sips, 'aah'. English captions big, Arabic under. Caption under it: ")
T = "#learnarabic #arabic #muslim #arabicforbeginners #ukmuslims"
C = {"order": f"Two Arabic sentences you can say at your next tea ☕ Now you: how do you order your tea, in Arabic? 👇 {T}",
     "shay":  f"شاي (shāy) is tea in Arabic, and in Urdu, Turkish, Swahili and Russian too ☕ What do you call it at home? 👇 {T}",
     "tag":   f"Simple Arabic you can use today ☕ Send this to your tea friend and say it to them next time 👇 {T}"}
WHO = {"uk22": "a 22-year-old British Muslim scrolling Instagram", "uk34": "a 34-year-old British Muslim learning Arabic", "revert": "a 28-year-old revert in the UK"}
Q = {"comment": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. How likely are they to comment?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "share": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. How likely are they to share or save it?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in C for w in WHO for n in range(2)]
    with ThreadPoolExecutor(18) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "c": C[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(C, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:6} comment {s['comment']:.2f}  share {s['share']:.2f}  total {sum(s.values()):.2f}")
