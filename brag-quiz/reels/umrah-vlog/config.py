#!/usr/bin/env python3
"""Fills in the template's config.json for both cuts of the Madinah vlog from one list, with times given in each source clip
(clip, seconds) and mapped onto the cut through WORK/segs.json. Run after reel.py WORK plan; then zoom, masks, layers, mix.

  python3 config.py WORK full|benefits
"""
import json, sys
W, CUT = sys.argv[1], sys.argv[2]
S = json.load(open(f"{W}/segs.json")); C = json.load(open(f"{W}/config.json"))
OFF = []; t = 0
for c, a, b in S: OFF.append((c, a, b, t - a)); t += b - a
def m(clip, s, slack=0.05):
    for c, a, b, o in OFF:
        if c == clip and a - slack <= s <= b + slack: return round(min(max(s, a), b) + o, 2)   # an edge just past a cut is held at it
    return None
END = round(t, 2)

# The Arabic as it should read (the course's spelling: أَقْرَبُ + an indefinite noun, as unit 15 teaches), lit word by word as it's said.
PANELS = [
    (("0145", 66.2), ("0145", 68.5), "HOW MUCH · TO A TAXI", [("بِكَمْ", "how much", ("0145", 66.4)), ("إِلى", "to", ("0145", 66.98)), ("فُنْدُقِ هِيلْتون؟", "the Hilton hotel", ("0145", 67.6))],
     "“How much to the Hilton hotel?” · bikam ila funduq Hilton?"),
    (("0140", 2.9), ("0140", 6.1), "ASKING WHERE SOMETHING IS", [("لَوْ سَمَحْتَ", "excuse me", ("0140", 3.08)), ("أَيْنَ", "where is", ("0140", 4.18)), ("…؟", "the thing?", ("0140", 4.9))],
     "law samaḥt, ayna …?"),
    (("0140", 8.1), ("0140", 9.84), "THE MARKET", [("لَوْ سَمَحْتَ", "excuse me", ("0140", 8.28)), ("أَيْنَ", "where is", ("0140", 8.94)), ("السُّوقُ؟", "the market?", ("0140", 9.26))],
     "“Excuse me, where's the market?” · law samaḥt, ayna s-sūq?"),
    (("0141", 3.8), ("0141", 8.28), "THE NEAREST TOILET", [("لَوْ سَمَحْتَ", "excuse me", ("0141", 3.94)), ("أَيْنَ", "where is", ("0141", 5.2)), ("أَقْرَبُ", "the nearest", ("0141", 5.36)), ("حَمّامٍ؟", "toilet?", ("0141", 6.1))],
     "“Where's the nearest toilet?” · ayna aqrab ḥammām?"),
    (("0141", 9.6), ("0141", 14.16), "THE NEAREST RESTAURANT", [("أَيْنَ", "where is", ("0141", 9.82)), ("أَقْرَبُ", "the nearest", ("0141", 9.96)), ("مَطْعَمٍ؟", "restaurant?", ("0141", 10.46))],
     "“Where's the nearest restaurant?” · ayna aqrab maṭʿam?"),
    (("0145", 12.85), ("0145", 14.66), "WHAT TIME IS…", [("مَتى", "when is", ("0145", 12.94)), ("صَلاةُ", "the prayer", ("0145", 13.18)), ("الْمَغْرِبِ؟", "of Maghrib?", ("0145", 13.66))],
     "“What time is Maghrib?” · matā ṣalāt al-maghrib?"),
]
TITLES = [  # (from, to, small line, BIG WORD, size): only where he's on camera
    (("0136", 16.26), ("0136", 23.49), "THE SUN RISES IN", "MADINAH", 250),
    (("0139", 0.3), ("0139", 6.0), "IT'S REALLY", "CHILLY", 320),
    (("0139", 12.66), ("0139", 16.0), "YOU CAN FEEL THE", "PEACE", 330),
    (("0139", 27.56), ("0139", 31.5), "KEY PHRASES FOR", "MADINAH", 250),
    (("0139", 33.42), ("0139", 35.6), "MOST PEOPLE DON'T SPEAK", "ENGLISH", 250),
    (("0139", 43.3), ("0139", 47.0), "HOW MUCH?", "بِكَمْ", 300),
    (("0145", 62.05), ("0145", 66.15), "TO YOUR", "TAXI", 330),
    (("0145", 39.5), ("0145", 43.2), "NO MORE", "TOURIST PRICES", 190),
    (("0145", 43.2), ("0145", 46.7), "YOU'LL GET THE", "LOCAL PRICE", 210),
    (("0145", 0.0), ("0145", 4.95), "THE LAST ONE", "WHAT TIME?", 240),
    (("0140", 0.0), ("0140", 2.85), "ASKING", "WHERE", 320),
    (("0140", 6.15), ("0140", 8.05), "LOOKING FOR A", "MALL?", 330),
    (("0141", 0.0), ("0141", 3.75), "WHERE'S THE", "NEAREST", 290),
]
PUNCH = [("0136", 11.9, 12.4), ("0136", 22.5, 23.0), ("0139", 0.92, 1.4), ("0139", 13.6, 13.9), ("0139", 35.06, 35.5), ("0139", 43.46, 43.9), ("0145", 44.9, 45.3), ("0145", 46.0, 46.3)]
SKIP = {"umbrella's": "umbrellas", "Salah": "salah", "Saleh": "salah", "al -Nabawi.": "an-Nabawi.", "Funduk.": "funduq.", "-Funduk.": "funduq."}

def tm(x): return m(*x, slack=1.0)
P = []
for a, b, title, words, line in PANELS:
    if tm(a) is None: continue
    P.append([tm(a), tm(b), "words", {"title": title, "ar": 78 if len(words) > 3 else 92,
                                       "words": [[ar, en, tm(at)] for ar, en, at in words], "line": line}])
T = [[tm(a), tm(b), s, w, z] for a, b, s, w, z in TITLES if tm(a) is not None and tm(b) is not None]
inpanel = lambda s, e: any(s < p[1] and e > p[0] for p in P)
caps = []
for s, e, ws in C["caps"]:
    if inpanel(s, e): continue
    caps.append([s, e, [[SKIP.get(w, w), t0, pop] for w, t0, pop in ws]])
first = 2.4
if CUT == "full":
    flicks = [[0, first, "AFTER FAJR", 170], [END - 1.6, END, "SAVE THIS", 220]]
    sections = [[0, tm(("0142", 1.1))], [tm(("0142", 1.1)), tm(("0139", 27.56))], [tm(("0139", 27.56)), END]]
else:
    flicks = [[0, first, "KEY PHRASES", 170], [END - 1.6, END, "SAVE THIS", 220]]
    sections = []
punch = [[m(c, a), m(c, b)] for c, a, b in PUNCH if m(c, a) is not None]
punch = [p for p in punch if p[0] > first and not inpanel(*p) and not any(f[0] <= p[0] <= f[1] for f in flicks)]
C.update(panels=P, titles=[x for x in T if x[0] >= first - 0.1], caps=caps, flicks=flicks, punch=punch, sections=sections, split=None, steps=[], end=END)
json.dump(C, open(f"{W}/config.json", "w"), ensure_ascii=False, indent=1)
print(CUT, "end", END, "· panels", [(p[0], p[1]) for p in P], "· titles", len(C["titles"]), "· punch", len(punch))
