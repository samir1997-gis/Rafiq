# Fourth cut (23 Dec 2026), after the trial reel: 51% left at 3 s, 27% at 8 s, then flat to 31 s. Does starting the camel dilemma at 3 s read better?
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/tawakkul_v4.py
exec(open("tools/typesafe-exp/tawakkul_hook2.py").read().split("H = {")[0])
CTX = "The start of a cinematic Reel teaching UK Muslims Arabic, about a camel in the desert at night. The first 8 seconds of voiceover: "
WHO = {"uk22": "a 22-year-old British Muslim scrolling fast through Instagram", "uk34": "a 34-year-old British Muslim learning Arabic", "revert": "a 28-year-old revert in the UK"}
H = {"posted": "NEVER confuse tawakkul with THIS word! It sounds almost the same, and it might be the one you've got. But a man asked the Prophet, peace be upon him,",
     "camel": "NEVER confuse tawakkul with THIS word! One keeps your camel. One LOSES it. 'Do I tie my camel, or just trust Allah?' A man asked the Prophet, peace be upon him, exactly that.",
     "cost": "NEVER confuse tawakkul with THIS word! It could cost you your camel. 'Do I tie it, or just trust Allah?' A man asked the Prophet, peace be upon him, exactly that.",
     "question": "Do you tie your camel... or just trust Allah? MOST people get this wrong. A man asked the Prophet, peace be upon him, exactly that.",
     "lost": "This camel is GONE. Because its owner mixed up two Arabic words. Do I tie it, or just trust Allah? A man asked the Prophet, peace be upon him, exactly that.",
     "one": "ONE wrong sound, and this camel is gone. Do I tie it, or just trust Allah? A man asked the Prophet, peace be upon him, exactly that."}
Q = {k: {"type": "score", "instructions": f"`ctx` `h` Viewer: `who`. {q}", "criteria": c} for k, q, c in (
    ("stay3", "Hearing only the first sentence, how likely are they to keep watching?", ["Swipe away", "Probably swipe", "Probably stay", "Stay"]),
    ("stay8", "At the end of these 8 seconds, how likely are they to keep watching for the answer?", ["Swipe away", "Probably swipe", "Probably stay", "Stay"]),
    ("respect", "How respectful is it of the religion?", ["Disrespectful", "Somewhat flippant", "Respectful", "Very respectful"]))}
jobs = [(k, w, n) for k in H for w in WHO for n in range(2)]
with ThreadPoolExecutor(12) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": H[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in H: print(k, {q: round(sum(a[q]["score"] for (kk, w, n), a in res if kk == k) / 6, 2) for q in Q})
