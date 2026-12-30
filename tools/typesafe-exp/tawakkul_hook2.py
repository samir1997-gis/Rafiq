# Tawakkul vs tawākul, round 2 (19 Dec 2026): the owner's idea ("most people have tawākul, not tawakkul") against round 1's hooks,
# for a 30-second reel built hook → lock-in → body → rehook → body → CTA. UK viewers.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/tawakkul_hook2.py
# Result (19 Dec, 3 UK viewers x 2): might 7.26 ~ camel 7.24 ~ most 7.19 > fake 7.16 > one_mark 6.74 > exam 6.62
# (one_mark and exam keep people watching but read as flippant: respect 1.8). Chosen: "might".
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A 30-second Reel from Rafiq, a small account teaching UK Muslims the Arabic they use. It shows tawakkul (trusting Allah after doing "
       "your part) and tawaakul (leaving it all and doing nothing): one mark changes (a doubled k versus a long aa). The camel hadith: "
       "'Tie it, and trust' (al-Tirmidhi 2517). The hook, said to camera and big on screen: ")
H = {"most": "Most people think they have tawakkul. They actually have tawākul.",
     "might": "You might not have tawakkul. You might have tawākul, and they're not the same.",
     "one_mark": "ONE mark turns trusting Allah into being LAZY.",
     "fake": "Half the people saying 'I've got tawakkul' actually mean a DIFFERENT word.",
     "exam": "You didn't revise and said 'I'll put my trust in Allah'? Arabic has a word for that, and it's NOT tawakkul.",
     "camel": "Should you tie your camel, or trust Allah? The Prophet ﷺ gave a two-word answer."}
WHO = {"uk22": "a 22-year-old British Muslim scrolling Instagram", "uk34": "a 34-year-old British Muslim learning Arabic", "revert": "a 28-year-old revert in the UK"}
Q = {"stay": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to keep watching past the first 3 seconds?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "respect": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How respectful is it of the religion?", "criteria": ["Disrespectful", "Somewhat flippant", "Respectful", "Very respectful"]},
     "engage": {"type": "score", "instructions": "`ctx` `h` Viewer: `who`. How likely are they to comment, save or share by the end?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(H, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:9} stay {s['stay']:.2f}  respect {s['respect']:.2f}  engage {s['engage']:.2f}  total {sum(s.values()):.2f}   {H[k]}")
