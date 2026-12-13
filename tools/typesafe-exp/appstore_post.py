# The App Store launch post (13 Dec 2026): which format. Our data (#383): direct promos get 125-650 views; "learn this now" content travels.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/appstore_post.py
# Result (13 Dec, 3 viewers x 2): content_demo 6.84 > founder 6.58 (best with strangers, 5.2) > carousel 5.48 > animated 4.87 > still 4.36.
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("An Instagram/TikTok post from Rafiq, a small account (about 2,000 followers) teaching Muslims Arabic, announcing its new iPhone app. Post: ")
FMT = {"still": "a single still image: the app icon and three phone screens, 'Rafiq is now on the App Store', link in bio.",
       "carousel": "a carousel of the six App Store screenshots (5 minutes a day, your salah word by word, Ask Rafiq...), last slide 'now on the App Store, link in bio'.",
       "animated": "a 20-second animated reel in the account's usual style: phone screens swoosh in, words appear one at a time as a voice says what the app does, ends 'now on the App Store'.",
       "founder": "a 30-second talking-head video by the founder, Samir: 'I built Rafiq because I prayed for years without understanding a word. Today it's on the App Store', with captions and clips of the app.",
       "content_demo": "a 25-second reel that teaches first: 'What you actually say in ruku', each word lit up with its meaning inside the app on a phone, ending 'every word of your salah, now on the App Store'."}
WHO = {"follower": "a 27-year-old UK Muslim who already follows the account", "stranger": "a 22-year-old UK Muslim scrolling who has never seen the account",
       "revert": "a 33-year-old revert interested in learning Arabic"}
Q = {"watch": {"type": "score", "instructions": "`ctx` `p` Viewer: `who`. How likely are they to stop and watch or look through it?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "share": {"type": "score", "instructions": "`ctx` `p` Viewer: `who`. How likely are they to like, save or share it?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "download": {"type": "score", "instructions": "`ctx` `p` Viewer: `who`. How likely are they to download the app?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
if __name__ == "__main__":
    jobs = [(k, w, n) for k in FMT for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "p": FMT[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    rows = []
    for k in FMT:
        s = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6 for q in Q}
        st = sum(sum(a[q]["score"] for q in Q) for (kk, w, n), a in res if kk == k and w == "stranger") / 2
        rows.append((k, s, st))
    for k, s, st in sorted(rows, key=lambda x: -sum(x[1].values())):
        print(f"{k:13}" + "".join(f"{q} {s[q]:.2f}  " for q in Q) + f"total {sum(s.values()):.2f}   strangers {st:.1f}")
