# The workbook's launch video (owner, 31 Dec 2026): which spoken hook, and which closing ask.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
WHO = {"learner": "a 28-year-old UK Muslim who prays but doesn't understand the Arabic", "parent": "a 37-year-old UK Muslim parent of two", "scroller": "a 22-year-old UK Muslim scrolling for fun", "convert": "a 31-year-old recent convert to Islam"}
VID = "A 28-second TikTok/Instagram reel. Two tall green and gold doors, shut, with the words said in sujood in Arabic, subhana rabbiyal a'la, across them. They swing open onto light, the three words are explained, then we look inside a new book, Understand Your Salah, a 30 day Ramadan challenge."
HOOK = {"hundred": "You say this a HUNDRED times a day. Do you know what it means?",
        "face": "Your FACE is on the ground, and you're saying this. What does it mean?",
        "years": "You've prayed your WHOLE LIFE. What are you saying in sujood?",
        "ramadan": "THIRTY days from now you could understand every word of your salah.",
        "stop": "STOP saying this in sujood without knowing what it means.",
        "last": "DON'T start another Ramadan without knowing what you're saying in salah."}
ASK = {"comment": "Comment SALAH and we'll send you the link.", "site": "Get it before Ramadan. Link in bio.", "who": "Who are you doing it with? Tag them below.",
       "both": "Comment SALAH for the link, and send this to the person you'll do it with."}
L = ["Very unlikely", "Unlikely", "Likely", "Very likely"]
QH = {"stop": {"type": "score", "instructions": "Video: `v` Spoken and on-screen opening line: `h` Viewer: `who`. How likely are they to keep watching past 3 seconds?", "criteria": L},
      "curious": {"type": "score", "instructions": "Video: `v` Opening line: `h` Viewer: `who`. How much do they want to know the answer?", "criteria": ["Not at all", "A little", "A lot", "Very much"]},
      "kind": {"type": "score", "instructions": "Video: `v` Opening line: `h` Viewer: `who`. How does it make them feel about their own prayer?", "criteria": ["Shamed", "Slightly told off", "Neutral", "Encouraged"]}}
QA = {"act": {"type": "score", "instructions": "Video: `v` Closing line: `h` Viewer: `who`, who liked the video. How likely are they to do what it asks?", "criteria": L},
      "buy": {"type": "score", "instructions": "Video: `v` Closing line: `h` Viewer: `who`, who liked the video. How likely are they to end up at the page that sells the book?", "criteria": L}}
def run(opts, Q):
    jobs = [(k, w) for k in opts for w in WHO]
    with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"v": VID, "h": opts[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    rows = [(k, [sum(r[(k, w)][q]["score"] for w in WHO) / len(WHO) for q in Q]) for k in opts]
    print(f"{'':9}" + "".join(f"{q:>9}" for q in Q))
    for k, v in sorted(rows, key=lambda x: -sum(x[1])): print(f"{k:9}" + "".join(f"{x:9.2f}" for x in v))
run(HOOK, QH); run(ASK, QA)
