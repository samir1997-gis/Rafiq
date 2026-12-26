# h15-kahf (#408): where a reason to share and a reason to comment fit in the MIDDLE (owner, 26 Dec 2026). Judged on staying, and on whether people would act.
# Result (26 Dec 2026): blunt "send them this" feels cheap (0.3 to 0.5 of 3 sincere). "Who came to your mind just now? Make sure THEY know these ten too." after "the truth FIRST"
# keeps them (2.07, next line 2.03) and stays sincere (1.61). The reward hadith (Muslim 1893) is sincere but the line after it drops to 1.61. Asking for a guess aloud did not raise comments.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/kahf3d_share.py
import sys
exec(open("tools/typesafe-exp/kahf3d_fight.py").read().split('if __name__')[0])
D = dict(A); hook, rain, green, how, why = (D[k] for k in ("hook", "rain", "green", "ask", "why")); young = "It starts with a few young men... running to save their faith."
Q["share"] = sc_("After `line`, how likely are they to send this Reel to someone?", ["No reason to", "Might think about it", "Likely", "They'd send it now"])
Q["comment"] = sc_("After `line`, how likely are they to write a comment?", ["No reason to", "Might think about it", "Likely", "They'd comment now"])
SH = {"lord:believe": ([hook, rain, green], "And people will BELIEVE him. Think of ONE person you'd want protected from him. Send them this."), "lord:short": ([hook, rain, green], "Who would you want SAFE from him? Send them this."),
      "ask:protect": ([hook, rain, green, how], "Who do you want protected? Send them this NOW."), "dust:one": ([hook, rain, green, how, why], "Think of ONE person who needs to know this before he comes. Send it to them."), "none": ([hook, rain, green], how)}
CO = {"guess": "But WHICH ten? Comment your guess before you hear it.", "guess2": "But WHICH ten? Pause. Comment your guess.", "know": "But WHICH ten? If you know, comment it. Don't spoil it for everyone else... just the surah's first letter.", "plain": "But WHICH ten?"}
rows = [(k, " ".join(p), l) for k, (p, l) in SH.items()] + [(" next", " ".join(p) + " " + l, how if k.startswith("lord") else why if k.startswith("ask") else "But WHICH ten? " + young) for k, (p, l) in SH.items() if k != "none"]
pre = " ".join([hook, rain, green, how, why]); rows += [(k, pre, l) for k, l in CO.items()] + [(" next", pre + " " + l, young) for l in CO.values()]
G = {"reward": "And the Prophet, peace be upon him, said: whoever guides someone to good gets the SAME reward. So who will you send this to?", "reward2": "Who do you love enough to send this to? Guide them to it, and you get the SAME reward.",
     "family": "The Prophet, peace be upon him, warned his companions about him again and again. So who will YOU warn?", "love": "Who came to your mind just now? Make sure THEY know these ten too.", "reward3": "Teach them to someone, and you share their reward. Who will it be?"}
late = pre + " But WHICH ten? " + young + " " + S[5][1] + " " + S[6][1] + " " + S[7][1]
if "2" in sys.argv: rows = [(f"{w}:{k}", p, l) for w, p in (("lord", " ".join([hook, rain, green])), ("how", " ".join([hook, rain, green, how])), ("late", late)) for k, l in G.items()] + [(" >how " + k, " ".join([hook, rain, green, how, l]), why) for k, l in G.items()]
if __name__ == "__main__": 
    r = run([(a, b, w) for _, a, b in rows for w in WHO]); assert len(r) == 3 * len(rows)
    for i, (n, _, l) in enumerate(rows): print(f"{n:13}", {q: round(sum(x[q]["score"] for x in r[i * 3:i * 3 + 3]) / 3, 2) for q in ("stay", "respect", "share", "comment")}, l[:70])
