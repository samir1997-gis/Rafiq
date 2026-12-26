# h15-kahf (#408): the rehook halfway, judged on itself and on the recitation that follows it.
# Result (26 Dec 2026): "story" holds best and keeps the recitation's weight (2.37, then 2.35 and 2.01 sincere); "listen" makes the ayah feel like a gimmick (1.93). Its ending changed to "running to save their faith".
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/kahf3d_rehook.py
exec(open("tools/typesafe-exp/kahf3d_fight.py").read().split('if __name__')[0])
R = {"listen": RE[1], "young": S[4][1], "both": "And when everyone around you is fooled? Do what these young men did. And listen closely... they'll tell you WHICH ten.", "story": "But WHICH ten? It starts with a few young men... with nowhere left to run.",
     "story2": "But WHICH ten ayat? The clue is where these young men RAN.", "one": "But one question is left. WHICH ten? These young men will show you."}
pre = " ".join(x for _, x in B_[:6]); rows = []
for k, v in R.items(): rows += [(k, pre, v), (" +dua", pre + " " + v, S[5][1]), (" +kahf", pre + " " + v + " " + S[5][1], S[6][1])]
if __name__ == "__main__": table(rows)
