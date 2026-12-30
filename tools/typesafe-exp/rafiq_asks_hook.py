# Hook for "Rafiq asks, Samir answers" (19 Dec 2026): the animated Rafiq tile asks four everyday questions in Arabic; the owner,
# on camera, answers each after a 3-2-1 that lets the viewer answer first. Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/rafiq_asks_hook.py
# Result (19 Dec, 3 UK viewers x 2): 1in10 4.74 ~ ai 4.70 > beat 4.47 > fajr 4.34 > basic 4.27. Chosen: ai ("1 in 10" is a made-up figure).
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A 30-second Instagram reel: a young British Muslim man is asked four everyday questions in Arabic by an animated tutor (a faceless logo "
       "tile called Rafiq): your name, where you're from, when you wake up, what you do after Fajr. Before each answer there's a 3-2-1 for the viewer "
       "to answer out loud first. The first line, said by the man and big on screen: ")
H = {"beat": "Can you answer these 4 Arabic questions before I do?",
     "ai": "My AI Arabic tutor asked me 4 questions. Let's see who answers faster, you or me.",
     "fajr": "Could you tell someone what you do after Fajr… in Arabic?",
     "1in10": "Only 1 in 10 can answer all 4 of these in Arabic. Try before I do.",
     "basic": "4 questions every Arabic learner should be able to answer. Do you know them?"}
WHO = {"uk22": "a 22-year-old British Muslim scrolling Instagram", "uk34": "a 34-year-old British Muslim learning Arabic", "revert": "a 28-year-old revert in the UK"}
Q = {"stay": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to keep watching past the first 3 seconds?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "play": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to try answering out loud and comment their score?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(H, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:7} stay {s['stay']:.2f}  play {s['play']:.2f}  total {sum(s.values()):.2f}   {H[k]}")
