# Kahf 1-10 reel (owner, 15 Dec 2026): which spoken hook keeps viewers, and stays respectful?
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX="The first 4 seconds of a TikTok reel by Rafiq, an app teaching Arabic: a calm explainer of the first ten ayat of Surat al-Kahf, why the Prophet (peace be upon him) said to memorise them (Sahih Muslim 809), and how they protect from the Dajjal. Drawn visuals, licensed recitation."
WHO={"m":"a 25-year-old UK Muslim who reads al-Kahf some Fridays","r":"a recent revert","y":"a 19-year-old Muslim student scrolling at night"}
H={"a":"The Prophet ﷺ said: memorise ten ayat, and you'll be protected from the Dajjal. Do you know which ten?",
   "b":"There are ten ayat that protect you from the Dajjal... and most of us have never asked why.",
   "c":"If the Dajjal came tomorrow, the Prophet ﷺ told you exactly what to have memorised."}
Q={"stay":{"type":"score","instructions":"`ctx` Opening line: `h`. Viewer: `who`. How likely are they to keep watching?","criteria":["Very unlikely","Unlikely","Likely","Very likely"]},
   "resp":{"type":"score","instructions":"`ctx` Opening line: `h`. Is it respectful and free of clickbait or fear-mongering?","criteria":["No","Somewhat","Mostly","Fully"]}}
jobs=[(k,w) for k in H for w in WHO]
with ThreadPoolExecutor(9) as ex: r=dict(ex.map(lambda j:(j,ask({"ctx":CTX,"h":H[j[0]],"who":WHO[j[1]]},Q)["answers"]),jobs))
for k in H: print(k,{q:round(sum(r[(k,w)][q]["score"] for w in WHO)/3,2) for q in Q},H[k])
