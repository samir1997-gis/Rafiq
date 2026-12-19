# Muad'Dib reel (Dune Messiah week): which spoken hook keeps viewers? Run 15 Dec 2026: a 2.61, b 2.53, c 2.46 (a used).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX="The first 4 seconds of a TikTok reel, spoken calmly over a drawn desert under two moons, in the week Dune: Part Three (Dune Messiah) comes out. Posted by Rafiq, an app teaching Arabic. The video reveals that Muad'Dib comes from Arabic mu'addib, a teacher of manners (adab)."
WHO={"f":"a 24-year-old Dune fan, not Muslim, scrolling TikTok","m":"a 27-year-old UK Muslim who liked the Lisan al-Gaib video","g":"a 30-year-old casual moviegoer seeing Dune this week"}
H={"a":"Everyone calls Paul Muad'Dib... but in Arabic, it means something nobody expects.",
   "b":"Paul's Fremen name, Muad'Dib, is real Arabic... and Frank Herbert hid its meaning in the book.",
   "c":"Muad'Dib isn't just a desert mouse. In Arabic, it's a job... and Paul's had one all his life."}
Q={"stay":{"type":"score","instructions":"`ctx` Opening line: `h`. Viewer: `who`. How likely are they to keep watching past the first few seconds?","criteria":["Very unlikely","Unlikely","Likely","Very likely"]}}
jobs=[(k,w) for k in H for w in WHO]
with ThreadPoolExecutor(9) as ex: r=dict(ex.map(lambda j:(j,ask({"ctx":CTX,"h":H[j[0]],"who":WHO[j[1]]},Q)["answers"]),jobs))
for k in H: s={w:round(r[(k,w)]["stay"]["score"],2) for w in WHO}; print(k, s, round(sum(s.values())/3,2), H[k])
