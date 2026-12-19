# The App Store launch Instagram story (13 Dec 2026): the headline. The offer line is the same in each.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/appstore_story.py
# Result (13 Dec, 3 viewers x 2): appstore 4.60 (clearest) > salah 4.44 > pocket 4.14 > iphone 3.19. Chosen: "Rafiq is now on the App Store".
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("An Instagram story from Rafiq, a small account teaching Muslims Arabic (salah word by word, everyday Arabic). The story shows the app icon, "
       "a phone with the app, a link sticker, and under the headline: 'The first 10 to subscribe to Complete get a month free (code COMPLETE10 or RAFIQ10)'. Headline: ")
H = {"appstore": "Rafiq is now on the App Store", "iphone": "Rafiq is now on iPhone", "salah": "Understand your salah, now on iPhone",
     "pocket": "Your Arabic companion, now in your pocket"}
WHO = {"follower": "a 27-year-old UK Muslim who follows the account", "lapsed": "someone who tried Rafiq on the website and stopped",
       "revert": "a 33-year-old revert interested in Arabic"}
Q = {"tap": {"type": "score", "instructions": "`ctx` `h`. Viewer: `who`. How likely are they to tap the link?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "clear": {"type": "score", "instructions": "`ctx` `h`. Viewer: `who`. In a 3-second glance, do they understand what's new?", "criteria": ["No", "Barely", "Mostly", "Clearly"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in sorted(H, key=lambda k: -sum(a[q]["score"] for (kk, w, n), a in res if kk == k for q in Q)):
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        print(f"{k:9} tap {s['tap']:.2f}  clear {s['clear']:.2f}  total {sum(s.values()):.2f}   {H[k]}")
