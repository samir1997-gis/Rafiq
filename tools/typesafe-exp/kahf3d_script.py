# h15-kahf (#408), the remake of k1-kahf: which hook stops them, then the whole script beat by beat.
# Result (26 Dec 2026, 2 runs): "left" wins: stay 2.50 and 2.49, sincere 1.80 and 1.78 of 3; "only", "never" and "stop" hold less and feel cheap (0.45 to 0.64).
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/kahf3d_script.py
exec(open("tools/typesafe-exp/tawakkul_hook2.py").read().split("H = {")[0])
WHO = {"uk22": "a 22-year-old British Muslim scrolling fast through Instagram", "revert": "a 28-year-old revert in the UK, still learning", "mum": "a 41-year-old Muslim mum who prays and knows short surahs"}
CTX = "An animated 3D Reel by an account teaching the Arabic of the Qur'an, about the Dajjal (the deceiver at the end of time) and the first ten ayat of Surat al-Kahf. `sofar` is what they have heard, `line` is what comes next."
sc_ = lambda q, c: {"type": "score", "instructions": f"`ctx` `sofar` `line` Viewer: `who`. {q}", "criteria": c}
Q = {"stay": sc_("After `line`, how likely are they to keep watching?", ["Swipe away", "Probably swipe", "Probably stay", "Stay"]), "clear": sc_("How clear is `line` to them on one hearing?", ["Lost", "Partly", "Clear"]),
     "respect": sc_("How sincere does `line` feel for a religious subject?", ["Cheap fear-mongering", "A bit sensational", "Sincere", "Very sincere"])}
H = {"rain": "The Dajjal will tell the sky to RAIN... and it WILL! So what could PROTECT you from him?", "fool": "The Dajjal will make it RAIN. Could he fool YOU?", "stop": "STOP! Could the Dajjal fool YOU?", "ten": "Memorise just TEN ayat, and you'll be protected from the Dajjal. Do you know WHICH ten?",
     "left": "The Prophet, peace be upon him, left us TEN ayat against the Dajjal. Which ten?", "never": "NEVER face the Dajjal without these TEN ayat!", "today": "If the Dajjal came TODAY, would you be ready?", "most": "MOST Muslims read these ten ayat on Friday... and don't know they protect them from the Dajjal!",
     "left2": "The Prophet, peace be upon him, left us TEN ayat against the DAJJAL! But WHICH ten?", "gave": "TEN ayat. That's what the Prophet, peace be upon him, gave us against the DAJJAL. But which ten?", "only": "Only TEN ayat protect you from the DAJJAL... and the Prophet, peace be upon him, told us which!"}
S = [("hook", "The Prophet, peace be upon him, left us TEN ayat against the DAJJAL! But WHICH ten?"), ("rain", "Because the Dajjal will tell the sky to RAIN... and it WILL."), ("green", "He'll tell the earth to grow, and it turns GREEN. Treasure will FOLLOW him. And he'll say: I'm your LORD."),
     ("test", "So how do ten ayat protect you? They tell you the truth FIRST. All of this? Just decoration. A TEST. And one day, Allah turns it to DUST."), ("cave", "And when everyone around you is fooled? Do what these young men did."),
     ("dua", "[Recitation of 18:10, with translation on screen] The young men went to the cave and said: Our Lord, give us mercy from You, and guide us rightly."), ("kahf", "Did you hear the answer? Al-KAHF. The CAVE."), ("ten", "Memorise the FIRST ten ayat of Surat al-Kahf, and you'll be protected."), ("end", "How many do you know already? Comment your number, zero to ten!")]
def run(jobs): return list(ThreadPoolExecutor(12).map(lambda j: ask({"ctx": CTX, "sofar": j[0], "line": j[1], "who": WHO[j[2]]}, Q)["answers"], jobs))
def table(rows):
    r = run([(a, b, w) for _, a, b in rows for w in WHO])
    assert len(WHO) == 3 and len(r) == 3 * len(rows)
    for i, (n, _, _) in enumerate(rows): z = r[i * 3:i * 3 + 3]; print(f"{n:7}", {q: [round(x[q]["score"], 2) for x in z] for q in Q}, "stay", round(sum(x["stay"]["score"] for x in z) / 3, 2), "respect", round(sum(x["respect"]["score"] for x in z) / 3, 2))
print("hooks"); table([(k, "(first line)", v) for k, v in H.items()]); print("script"); table([(n, " ".join(x for _, x in S[:i]), l) for i, (n, l) in enumerate(S)])
