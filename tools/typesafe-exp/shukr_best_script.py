# The best-of shukr video: which order of the lines already filmed (videos 1-6) works best (1 Jan 2027).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = "The full spoken script of an Instagram reel on gratitude (shukr) to Allah at the new year, said to camera by the founder of a small account teaching the Arabic Muslims use. It is stitched together from lines he filmed in different takes."
WHO = {"scroller": "a 22-year-old UK Muslim scrolling for fun", "learner": "a 34-year-old who has tried to learn Arabic before and given up", "parent": "a 41-year-old Muslim parent"}
DES = "You don't deserve a better 2027, and neither do I, because we didn't deserve 2026 either. You didn't earn your eyes, you didn't earn your wealth, you didn't earn your mum, you didn't earn waking up this morning. He just gave it to you. And what did we do? We got to the end of 2026 and we wrote down the list of what more we want. "
DES0 = "You don't deserve a better 2027, and neither do I, because we didn't deserve 2026 either. "
ANI = "An animal is more grateful than you are, and I can prove it with one Arabic word: shukur. The Arabs use the word shukur to describe an animal, that when you feed it a little bit it shows on the animal, because it grows, it fills out, you can see the effect of the feeding. "
FED = "Now look at us going into 2027. Allah fed us for 365 days in 2026. He woke us up 365 times, for some of you even more. "
LOOK = "And if someone looked at you, would they know it? Would they see the shukr on you? "
EYES = "Allah gave you eyes, did it show in what you watched? Allah gave you money, did it show in what you spent it on? "
PRA = "You prayed all year and you still didn't thank Allah, because the Prophet ﷺ said that the one who hasn't thanked the people hasn't thanked Allah. "
PPL = "So before you think about 2027, think about 2026, all the people who supported you and aided you. That person who drove you somewhere, that person who fed you, the person who made dua for you, who picked up the phone when you were at your lowest. I'm sure somebody's face just came in your mind. Did you thank that person? Send them this video and they'll know. "
MER = "But here's the mercy in it. He didn't say deserve it and I will give you. He didn't say be worthy of it and I'll give you. He said, la'in shakartum la'azidannakum: be thankful, and surely I'll give you more. Not perfect, not brilliant, just thankful. "
BET = "If you want to have a better 2027, then it's not about making the best plan, it's not about even being the most pious, it's not about being worthy or deserving. It's la'in shakartum la'azidannakum: if you are thankful, I will surely give you more. Not perfect, not brilliant, just thankful. "
ASK = "Pick one blessing from 2026, write it down below in the comments, and this year, in 2027, make sure it shows. Then say Alhamdulillah and actually mean it."
ALH = "Stop saying alhamdulillah if that's where it ends. How was your year? Alhamdulillah. How's your family? Alhamdulillah. How's your job? Alhamdulillah. We say it so fast we don't even hear it. But there's another word, shukur. The Arabs used it for an animal: when you give it a little bit of food, you can see it on the animal, it fills out, it grows. "
ROUND1 = {"deserve_better": DES + ANI + LOOK + PRA + PPL + BET + ASK,
     "deserve_mercy": DES + ANI + LOOK + PRA + PPL + MER + ASK,
     "deserve_eyes": DES0 + ANI + EYES + LOOK + PRA + PPL + BET + ASK,
     "animal_first": ANI + FED + LOOK + PRA + PPL + DES0 + MER + ASK,
     "alhamdulillah_first": ALH + EYES + PRA + PPL + DES0 + MER + ASK}
# round 1: alhamdulillah_first won (13.05 against 12.0 to 12.57), and its last line answers its first. Round 2: its middle.
SHOW = "So shukur is when the blessing shows on you, when you can see it. "
FEET = "The Prophet ﷺ prayed all night until his feet swelled up. The Sahaba asked him, Ya Rasulallah, why are you doing this? He said, should I not be a thankful servant? "
S = {"base": ALH + EYES + PRA + PPL + DES0 + MER + ASK,
     "show": ALH + SHOW + EYES + PRA + PPL + DES0 + MER + ASK,
     "show_earn": ALH + SHOW + EYES + PRA + PPL + DES + MER + ASK,
     "show_feet": ALH + SHOW + EYES + FEET + PRA + PPL + DES0 + MER + ASK,
     "show_look": ALH + SHOW + EYES + LOOK + PRA + PPL + DES0 + MER + ASK,
     "show_better": ALH + SHOW + EYES + PRA + PPL + BET + ASK,
     # round 3, the one cut: straight from the hadith to the people (6 s shorter)
     "FINAL": ALH + SHOW + EYES + PRA + PPL[PPL.index("That person who drove"):] + DES + MER + ASK,
     "deserve_mid": ALH + SHOW + EYES + DES + PRA + PPL + MER + ASK}
Q = {"hook": {"type": "score", "instructions": "`ctx` Script: `s`. Viewer: `who`. How likely are they to keep watching past the first 3 seconds?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "finish": {"type": "score", "instructions": "`ctx` Script: `s`. Viewer: `who`. How likely are they to watch to the end?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "flow": {"type": "score", "instructions": "`ctx` Script: `s`. Does each line follow naturally from the one before, as one talk?", "criteria": ["Disjointed", "Some jumps", "Mostly smooth", "Fully smooth"]},
     "share": {"type": "score", "instructions": "`ctx` Script: `s`. Viewer: `who`. How likely are they to send it to someone?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "moved": {"type": "score", "instructions": "`ctx` Script: `s`. Viewer: `who`. How much does it make them want to be thankful to Allah and to people?", "criteria": ["Not at all", "A little", "Quite a lot", "A great deal"]},
     "respect": {"type": "score", "instructions": "`ctx` Script: `s`. Is it sincere, respectful and true to Islam?", "criteria": ["No", "Partly", "Mostly", "Fully"]}}
jobs = [(k, w) for k in S for w in WHO for _ in range(5)]
with ThreadPoolExecutor(24) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "s": S[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in S:
    r = {q: round(sum(a[q]["score"] for (kk, _), a in res if kk == k) / 15, 2) for q in Q}; print(f"{k:20}", len(S[k].split()), "words", r, "sum", round(sum(r.values()), 2))
