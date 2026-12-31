# Selling the workbook before Ramadan (owner, 31 Dec 2026: 300-400 copies): which offer works on creators, mosques and stall visitors.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
BOOK = "'Understand Your Salah', a new full-colour 30 day Ramadan workbook, £14.99, from a small unknown brand, Rafiq Arabic: one line of the prayer a day, its words explained, traced and heard in an app that's free until Eid."
G = {"creator": ({"mum": "a UK Muslim mum with 8,000 TikTok followers who posts home and Ramadan ideas", "student": "a UK Muslim student with 3,000 followers who posts deen reminders", "big": "a UK Muslim creator with 90,000 followers who gets many free products"},
  {"free": "A free copy, no strings.", "c15": "A free copy and 15% of every sale through their TikTok Shop link (£2.25 a book).", "c25": "A free copy and 25% of every sale through their TikTok Shop link (£3.75 a book).", "c20give": "A free copy, 20% of every sale (£3 a book), and 3 copies to give away to their followers.", "charity": "A free copy, and £2 of every sale goes to a charity they pick."}, "post a video showing the book"),
 "mosque": ({"imam": "the imam of a mid-size UK mosque", "madrasa": "the head teacher of a UK evening madrasa with 80 children", "sisters": "a volunteer who runs a weekly sisters' circle of 25 at a UK mosque"},
  {"one": "Copies at full price, £14.99 each.", "ten": "10 copies for £90 (£9 each), delivered.", "ten_free": "A free copy to look through first, then 10 copies for £90 (£9 each), delivered.", "raise": "A free copy first, then copies at £9 which they sell at £14.99, keeping £5.99 a book for the mosque.", "sale": "20 copies on sale or return: they pay £9 for each one sold and send back the rest."}, "take up the offer for at least 10 copies"),
 "stall": ({"mum": "a UK Muslim mum with two children at a pre-Ramadan shopping festival", "couple": "a young married couple at the festival", "teen": "a 19-year-old at the festival with friends"},
  {"full": "£14.99.", "s12": "Festival price £12.", "two": "£12 each or 2 for £20.", "pair": "£12, or 2 for £20: 'one for you, one for someone you love'.", "gift": "£14.99 with a free pen and gift bag."}, "buy at least one copy")}
L = ["Very unlikely", "Unlikely", "Likely", "Very likely"]
def one(j):
    g, k, w = j; who, off, act = G[g]
    return j, ask({"b": BOOK, "o": off[k], "who": who[w]}, {"q": {"type": "score", "instructions": f"Book: `b` Offer: `o` Person: `who`. How likely are they to {act}?", "criteria": L}})["answers"]["q"]["score"]
jobs = [(g, k, w) for g, (who, off, _) in G.items() for k in off for w in who]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(one, jobs))
for g, (who, off, _) in G.items():
    print(g, list(who))
    for k in sorted(off, key=lambda k: -sum(r[(g, k, w)] for w in who)): print(f"  {k:9}{sum(r[(g, k, w)] for w in who) / len(who):5.2f}  ", [round(r[(g, k, w)], 2) for w in who])
