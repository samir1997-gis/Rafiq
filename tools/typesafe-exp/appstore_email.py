# The App Store launch email (13 Dec 2026): subject line, and whether to add an offer (owner's idea: first 10 to subscribe get a month free).
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/appstore_email.py
# Result (13 Dec, 4 readers x 2): subject "new" 2.94 > salam 2.88 > plain 2.79 > phone 2.75 > offer 2.43 (the offer in the subject reads as spam).
# Offer in the body: first10_plain 5.61 (subscribe 1.31, trust 2.25) > none 5.53 (trust 2.46) > week 5.24 > first10 5.20. Chosen: "new" + first10_plain.
# Apple custom codes start at 500 uses, so re-tested: first10_reply 5.75 (10 one-time codes, sent to the first 10 who reply) ~ thanks_all_week 5.70
#   (everyone, code RAFIQ10 until 20 Dec; best subscribe 1.39) > first10_plain 5.62 > none 5.56.
from concurrent.futures import ThreadPoolExecutor
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
WHO = {"active": "a 29-year-old UK Muslim who uses Rafiq on the website a few times a week",
       "lapsed": "a 35-year-old UK Muslim who signed up to Rafiq two months ago, did two lessons and stopped",
       "revert": "a 31-year-old revert who signed up to Rafiq and did lessons for a few weeks",
       "freeweek": "a 24-year-old whose free week of Rafiq ended without choosing a plan"}
CTX = ("An email from Samir, who made Rafiq (an app teaching Muslims Arabic: salah word by word, everyday Arabic), to everyone with a Rafiq account. ")
SUBJ = {"plain": "Rafiq is now on the App Store",
        "phone": "Rafiq is now on your iPhone 📱",
        "salam": "Assalamu alaikum: Rafiq is now an iPhone app",
        "new": "Rafiq's iPhone app is here, plus what's new",
        "offer": "Rafiq is on the App Store: a free month for the first 10"}
BODY = ("Rafiq is now an iPhone app (link to the App Store). Same account, same progress: sign in with the email you already use. What's new: the app works "
        "offline with a daily reminder; your salah word by word with Pray along and ten short surahs; a reading starter from the first letter; four new "
        "units (16 in all, 875 words with audio); Ask Rafiq, an AI tutor; Sign in with Apple. Reply if anything feels off, I read every message. Samir")
OFFER = {"none": "",
         "first10": " Also: the first 10 people to subscribe in the app get their first month free with the code RAFIQ10 (one tap on the link below).",
         "week": " Also: subscribe in the app this week and your first month is free (code in the email).",
         "first10_plain": " As a thank you for being early: the first 10 people to subscribe in the app get a month free. Use the code RAFIQ10."}
QS = {"open": {"type": "score", "instructions": "`ctx` Subject line: `s`. Reader: `who`. How likely are they to open it?",
               "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
      "spam": {"type": "score", "instructions": "`ctx` Subject line: `s`. Reader: `who`. Does it feel like a personal note from a founder or like marketing spam?",
               "criteria": ["Spam", "Mostly marketing", "Mostly personal", "Personal"]}}
QB = {"download": {"type": "score", "instructions": "`ctx` The email: `b` Reader: `who`. How likely are they to download the app?",
                   "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
      "subscribe": {"type": "score", "instructions": "`ctx` The email: `b` Reader: `who`. How likely are they to choose a paid plan in the next week?",
                    "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
      "trust": {"type": "score", "instructions": "`ctx` The email: `b` Reader: `who`. Does it feel genuine, or like a gimmick?",
                "criteria": ["Gimmick", "A bit pushy", "Mostly genuine", "Genuine"]}}
def run(items, key, qs):
    jobs = [(k, w, n) for k in items for w in WHO for n in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, key: items[j[0]], "who": WHO[j[1]]}, qs)["answers"]), jobs))
    out = {}
    for k in items:
        out[k] = {q: sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / (2 * len(WHO)) for q in qs}
        out[k]["by"] = {w: sum(sum(a[q]["score"] for q in qs) for (kk, ww, n), a in res if kk == k and ww == w) / 2 for w in WHO}
    for k, s in sorted(out.items(), key=lambda x: -sum(v for q, v in x[1].items() if q != "by")):
        print(f"{k:14}" + "".join(f"{q} {s[q]:.2f}  " for q in qs) + f"total {sum(s[q] for q in qs):.2f}   by reader: " + ", ".join(f"{w} {v:.1f}" for w, v in s['by'].items()))
if __name__ == "__main__":
    print("== subject lines"); run(SUBJ, "s", QS)
    print("== the offer (same email, offer line added)"); run({k: BODY + v for k, v in OFFER.items()}, "b", QB)
