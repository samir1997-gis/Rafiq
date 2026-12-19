# Kahf 1-10 reel (k1-kahf): which post caption gets saves and shares, respectfully? Run 15 Dec 2026.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX="The caption under a 2-minute reel by Rafiq (an app teaching Arabic): the first ten ayat of al-Kahf, why the Prophet (peace be upon him) said memorise them (Muslim 809), how they answer the Dajjal's fitnah, with al-Husary reciting 18:7 and the dua of 18:10."
WHO={"m":"a 25-year-old UK Muslim who reads al-Kahf some Fridays","r":"a recent revert","p":"a 40-year-old Muslim parent"}
CAP={"a":"Ten ayat the Prophet ﷺ told us to memorise, and what's actually in them 🤍 Save this for Friday.\n#alkahf #surahkahf #jummah #quran #islam",
     "b":"Do you know the first ten ayat of al-Kahf? Here's what they mean and why they protect you from the Dajjal. Comment “done” when you've memorised them 🤍\n#alkahf #surahkahf #jummah #quran #islam"}
Q={"eng":{"type":"score","instructions":"`ctx` Caption: `h`. Viewer: `who`. How likely are they to save, share or comment?","criteria":["Very unlikely","Unlikely","Likely","Very likely"]},
   "resp":{"type":"score","instructions":"`ctx` Caption: `h`. Is it respectful and accurate, free of clickbait?","criteria":["No","Somewhat","Mostly","Fully"]}}
jobs=[(k,w) for k in CAP for w in WHO]
with ThreadPoolExecutor(6) as ex: r=dict(ex.map(lambda j:(j,ask({"ctx":CTX,"h":CAP[j[0]],"who":WHO[j[1]]},Q)["answers"]),jobs))
for k in CAP: print(k,{q:round(sum(r[(k,w)][q]["score"] for w in WHO)/3,2) for q in Q})
