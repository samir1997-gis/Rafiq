# Caption for the door scene (3 Dec 2026, #397): a 40 s listening scene, three voices (father, son, visitor): a knock, "open the door",
# as-salāmu ʿalaykum, who is it, "I'm your father's friend", come in, close the door, into the living room. Hook: can you follow this
# Arabic conversation and understand it? Every word but one (أَغْلِقْ, close) is already in Rafiq. Caption adds to the video, no clickbait.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/doorscene_caption.py
# Result (3 Dec; comment / share / trust): count 2.27 / 1.71 / 2.28 = 6.26 (chosen) · guest 6.07 · salam 6.02 · share 5.75.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A TikTok/Instagram Reel from a small account teaching the Arabic Muslims use. A 40-second animated scene with no English voice: "
       "someone knocks, a father on the sofa says 'open the door', the son opens it, the visitor says as-salamu alaykum, 'who is it?', "
       "'I'm your father's friend', 'come in', 'close the door', 'come into the living room'. Each line is shown in Arabic with English. "
       "Hook: 'Can you follow this Arabic conversation and understand it?' Caption under it: ")
WHO = {"target": "a 27-year-old UK Muslim who prays but doesn't understand the Arabic", "revert": "a 31-year-old revert learning Arabic"}
C = {
 "count": "How much did you understand before the English showed up? 👇 Every word here but one is a first-month word. Which one was new? #learnarabic #arabic #arabicconversation #muslim",
 "guest": "Next time a guest knocks, you'll know exactly what to say 🚪 Save this for when you need it. Which line did you already know? 👇 #learnarabic #arabic #arabicconversation #muslim",
 "share": "Send this to the one who says they speak Arabic 😅 Could they follow all of it? #learnarabic #arabic #arabicconversation #muslim",
 "salam": "The greeting at the door isn't just 'hello': السَّلامُ عَلَيْكُمْ means 'peace be upon you', and the reply is a duʿā too 🤍 Which word did you not catch? 👇 #learnarabic #arabic #arabicconversation #muslim",
}
Q = {"comment": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. How likely are they to comment?",
                 "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "share": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. How likely are they to send it to a friend?",
               "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "trust": {"type": "score", "instructions": "`ctx` `c` Viewer: `who`. Does the caption feel honest and interesting rather than clickbait?",
               "criteria": ["Clickbait", "A bit", "Mostly honest", "Honest and interesting"]}}
if __name__ == "__main__":
    jobs = [(k, w) for k in C for w in WHO for _ in range(2)]
    with ThreadPoolExecutor(20) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "c": C[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
    for k in C:
        s = {q: sum(a[q]["score"] for (kk, _), a in res if kk == k) / 4 for q in Q}
        print(f"{k:10} comment {s['comment']:.2f}  share {s['share']:.2f}  trust {s['trust']:.2f}  total {sum(s.values()):.2f}")
