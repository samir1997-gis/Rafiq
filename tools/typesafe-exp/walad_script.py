# The whole h14-walad script, beat by beat (#406): does each beat keep them, is it clear, is it respectful?
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/walad_script.py
exec(open("tools/typesafe-exp/tawakkul_hook2.py").read().split("H = {")[0])
CTX = "An animated Reel by an account teaching the Arabic of the Qur'an. `sofar` is what they have heard, `line` is what comes next."
WHO = {"uk22": "a 22-year-old British Muslim scrolling fast through Instagram", "revert": "a 28-year-old revert in the UK with a Christian family", "christian": "a friendly British Christian whose Muslim friend shared it"}
S = [("hook", "Muslims LOVE Jesus. So why don't we celebrate his BIRTHDAY?"), ("heavy", "The answer is ONE Arabic word. So heavy that when people say it about Allah, the mountains almost COLLAPSE."),
     ("palm", "Maryam is alone, about to give birth. Her baby has no father. Allah had simply said: Be."), ("accuse", "She carries him home, and her people ACCUSE her. She just points at the baby."), ("speaks", "And the baby SPEAKS."),
     ("first", "The first thing he tells them?"), ("servant", "[Recitation, with translation on screen] I am the servant of Allah. He gave me the Scripture and made me a prophet."), ("ask", "So what's that heavy word? WALAD. (on screen: a child, a son)"),
     ("almost", "When people say Allah has a son, the sky almost TEARS. The earth almost SPLITS. And the mountains almost come crashing DOWN."), ("why1", "To Christians, Christmas marks the birth of God's son."),
     ("ikhlas", "And you already know Allah's answer by heart. [Recitation] lam yalid wa lam yulad. (on screen: He has no child, and was never born)"), ("root", "The SAME root! (on screen: walad, yalid, yulad)"), ("why", "So we don't celebrate it. Not because we love Jesus LESS, but because we believe what he SAID. Peace be upon him."), ("end", "So what was the first thing he told them? Comment below!")]
Q = {k: {"type": "score", "instructions": f"`ctx` `sofar` `line` Viewer: `who`. {q}", "criteria": c} for k, q, c in (
    ("stay", "After `line`, how likely are they to keep watching?", ["Swipe away", "Probably swipe", "Probably stay", "Stay"]),
    ("clear", "How clear is `line` to them on one hearing?", ["Lost", "Partly", "Clear"]), ("respect", "How respectful does `line` feel to them?", ["Insulting", "Somewhat harsh", "Respectful", "Very respectful"]))}
jobs = [(i, w) for i in range(len(S)) for w in WHO]
with ThreadPoolExecutor(12) as ex: res = dict(zip(jobs, ex.map(lambda j: ask({"ctx": CTX, "sofar": " ".join(x for _, x in S[:j[0]]), "line": S[j[0]][1], "who": WHO[j[1]]}, Q)["answers"], jobs)))
for i, (n, _) in enumerate(S): print(f"{n:8}", {w: [round(res[i, w][q]["score"], 2) for q in Q] for w in WHO})
