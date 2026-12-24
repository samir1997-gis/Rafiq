# Talking reel on Christmas and ʿĪsā (24 Dec 2026), built round the word walad (Maryam 19:88-92). Which opening holds people, and stays respectful?
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/walad_hook.py
exec(open("tools/typesafe-exp/tawakkul_hook2.py").read().split("H = {")[0])
CTX = "The opening line a British Muslim man says to camera in a Reel posted at Christmas, for an account teaching the Arabic of the Qur'an."
WHO = {"uk22": "a 22-year-old British Muslim scrolling fast through Instagram", "revert": "a 28-year-old revert in the UK with a Christian family", "christian": "a friendly British Christian whose Muslim friend shared it"}
H = {"mountains": "One Arabic word almost makes the mountains collapse. And you'll hear it everywhere this week.",
     "claim": "The Qur'an says the mountains almost collapse when people say this ONE thing.",
     "why": "Why don't Muslims celebrate Christmas? The answer is one Arabic word.",
     "love": "Muslims love Jesus. So why don't we celebrate his birthday? The answer is one Arabic word.",
     "love2": "I love Jesus. I don't celebrate Christmas. And one Arabic word explains why."}
Q = {k: {"type": "score", "instructions": f"`ctx` `h` Viewer: `who`. {q}", "criteria": c} for k, q, c in (
    ("stay", "How likely are they to keep watching for the answer?", ["Swipe away", "Probably swipe", "Probably stay", "Stay"]),
    ("respect", "How respectful does it feel to them?", ["Insulting", "Somewhat harsh", "Respectful", "Very respectful"]))}
jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
with ThreadPoolExecutor(12) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in H: print(k, {(w, q): round(sum(a[q]["score"] for (kk, ww, n), a in res if kk == k and ww == w) / 2, 2) for w in WHO for q in Q})
