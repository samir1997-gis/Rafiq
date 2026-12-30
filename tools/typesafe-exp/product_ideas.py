# Physical product ideas (owner, 30 Dec 2026: "a draught proof kit… sell on tiktok, eBay, Amazon"): the kit, sharper versions of it, and products for Rafiq's own audience.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
IDEAS = {
 "kit":      "A generic draught-proofing kit, £24.99: foam and rubber seal strips for doors and windows, a door brush, a letterbox brush. 'Keep the heat in, cut your bills.' Similar strips cost £5 to £10 each at B&Q or on Amazon.",
 "renter":   "A renter's draught-proofing kit, £24.99: everything peels off without marks, no drilling, sized for a 2-bed flat, with a card showing where to stick each piece. Similar strips cost £5 to £10 each at B&Q or on Amazon.",
 "finder":   "A find-and-fix draught kit, £27.99: smoke pens to see exactly where cold air gets in, plus the strips and brushes to seal it. The parts can be bought separately for less.",
 "cards":    "Salah word cards, £14.99: a boxed deck of the 50 most repeated Arabic words in the prayer, with meanings and a QR code for the audio in the Rafiq app.",
 "ramadan":  "A 30-day Ramadan understand-your-salah workbook, £14.99: one page a day teaching the Arabic words of the prayer, with a QR code for audio in the Rafiq app.",
 "kids":     "A children's Arabic letters box, £19.99: wipe-clean tracing cards and a pen, letter flashcards and a sticker chart, with QR audio."}
UK = {"owner": "a 45-year-old UK homeowner in a draughty older house, worried that energy bills rise 26% in January", "renter": "a 27-year-old UK renter in a cold flat",
      "older": "a 66-year-old UK pensioner watching their heating bill"}
MU = {"learner": "a 28-year-old UK Muslim who prays but doesn't understand the Arabic", "parent": "a 37-year-old UK Muslim parent of two", "convert": "a 31-year-old recent convert to Islam in the UK"}
Q = {"stop":  {"type": "score", "instructions": "Product: `p` Shopper: `who`. They see a 20-second TikTok demo of it. How likely are they to watch to the end?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "buy":   {"type": "score", "instructions": "Product: `p` Shopper: `who`. They see it on TikTok at this price. How likely are they to buy it?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "ours":  {"type": "score", "instructions": "Product: `p` Shopper: `who` wants something like this. How likely are they to buy this one rather than a cheaper alternative from a known shop or Amazon?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
S = {"moat":  {"type": "score", "instructions": "Product: `p` Seller: `seller` How hard would it be for a rival seller to copy this and undercut them?", "criteria": ["Trivial", "Easy", "Hard", "Very hard"]},
     "fit":   {"type": "score", "instructions": "Product: `p` Seller: `seller` How much do the seller's existing audience and skills help them sell this?", "criteria": ["Not at all", "A little", "A lot", "Decisively"]}}
SELLER = "A small UK team with no experience of physical products. They run Rafiq, a live app teaching Arabic to Muslims, make short videos well, and have a Muslim audience on TikTok and Instagram."
jobs = [(k, w) for k in IDEAS for w in (UK if k in ("kit", "renter", "finder") else MU)]
WHO = {**UK, **MU}
with ThreadPoolExecutor(12) as ex:
    r = dict(ex.map(lambda j: (j, ask({"p": IDEAS[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    t = dict(ex.map(lambda k: (k, ask({"p": IDEAS[k], "seller": SELLER}, S)["answers"]), IDEAS))
print(f"{'':9}" + "".join(f"{q:>7}" for q in (*Q, *S)))
for k in IDEAS:
    ws = [w for i, w in jobs if i == k]
    v = [sum(r[(k, w)][q]["score"] for w in ws) / len(ws) for q in Q] + [t[k][q]["score"] for q in S]
    print(f"{k:9}" + "".join(f"{x:7.2f}" for x in v), "  buy by:", {w: round(r[(k, w)]["buy"]["score"], 2) for w in ws})
