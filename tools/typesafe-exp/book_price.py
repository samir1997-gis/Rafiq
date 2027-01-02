# The price of "Understand Your Salah" (owner, 31 Dec 2026: "Check the price with jev"), on Amazon UK beside its rivals' prices and on TikTok.
# Profit a copy: Amazon 60% less £2.33 printing (KDP's rates); TikTok Shop less 9% fee, £3.94 printing (Ex Why Zed, 100 copies) and about £2.70 postage.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
BOOK = ("'Understand Your Salah: 30 Day Ramadan Challenge', a 74-page full-colour A5 paperback workbook. One line of the prayer a day: every word explained, trace and write it, "
        "quizzes, a certificate, and codes to scan to hear each line. It includes the Rafiq Arabic app free until Eid (normally £11.99 a month). A new book from a small brand, no reviews yet.")
SEEN = {"amazon": "They find it on Amazon UK searching for a Ramadan book. Beside it: Ramadan planners and journals at £4.63, £6.19, £6.97, £9.99 and £11.99, some with many reviews. None of those teach what the prayer means.",
        "tiktok": "They see a 30-second TikTok showing the inside of the book and one line being learnt, with a Shop button. No other books are shown."}
WHO = {"learner": "a 28-year-old UK Muslim who prays but doesn't understand the Arabic", "parent": "a 37-year-old UK Muslim parent of two, careful with money", "convert": "a 31-year-old recent convert to Islam in the UK",
       "gift": "a 24-year-old UK Muslim looking for a Ramadan gift for their mum"}
PRICES = [7.99, 8.99, 9.99, 11.99, 12.99, 14.99]
Q = {"buy": {"type": "noul", "instructions": "Book: `book` Price: `price` Where: `seen` Shopper: `who`. Do they buy it?"},
     "value": {"type": "score", "instructions": "Book: `book` Price: `price` Where: `seen` Shopper: `who`. How does the price feel for what it is?", "criteria": ["Overpriced", "A bit expensive", "Fair", "Great value"]},
     "trust": {"type": "score", "instructions": "Book: `book` Price: `price` Where: `seen` Shopper: `who`. Going by the price, how good do they expect the book to be?", "criteria": ["Poor", "Ordinary", "Good", "Excellent"]}}
jobs = [(s, p, w) for s in SEEN for p in PRICES for w in WHO]
st = lambda j: {"book": BOOK, "price": f"£{j[1]:.2f}", "seen": SEEN[j[0]], "who": WHO[j[2]]}
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask(st(j), Q)["answers"]), jobs))
print("sample:", json.dumps(r[jobs[0]])[:400])
num = lambda a: a["score"] if "score" in a else next(a[k] for k in ("probability", "p", "yes", "noul", "value") if isinstance(a.get(k), (int, float)))
keep = {"amazon": lambda p: .6 * p - 2.33, "tiktok": lambda p: .91 * p - 3.94 - 2.70}
for s in SEEN:
    print(f"\n{s:8}  buy  value trust  keep£  keep per 100 viewers-who'd-consider   buy by shopper")
    for p in PRICES:
        m = {q: sum(num(r[(s, p, w)][q]) for w in WHO) / len(WHO) for q in Q}; k = keep[s](p)
        print(f"£{p:<6} {m['buy']:6.3f} {m['value']:5.2f} {m['trust']:5.2f} {k:6.2f} {100 * m['buy'] * k:8.0f}      ", {w: round(num(r[(s, p, w)]['buy']), 2) for w in WHO})
