# Muad'Dib reel (h6-muaddib, Dune Messiah week): which post caption gets saves, comments and shares? Run 15 Dec 2026.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX="The caption under a TikTok reel, the week Dune: Part Three (Dune Messiah) comes out: Muad'Dib comes from Arabic mu'addib, a teacher of adab (manners); Herbert's Fremen call the mouse 'the instructor of boys'. Posted by Rafiq, an app teaching Arabic."
WHO={"f":"a 24-year-old Dune fan, not Muslim","m":"a 27-year-old UK Muslim who liked the Lisan al-Gaib video","g":"a 30-year-old seeing Dune this week"}
CAP={"a":"Paul's name means TEACHER in Arabic 🏜️ Frank Herbert knew exactly what he was doing. Usul or Shai-Hulud next?\n#dune #dunemessiah #muaddib #arabic #learnarabic",
     "b":"Muad'Dib = مُؤَدِّب, the one who teaches you adab. Watching Dune Messiah this week? Which word should we do next 👇\n#dune #dunemessiah #muaddib #arabic #learnarabic"}
Q={"eng":{"type":"score","instructions":"`ctx` Caption: `h`. Viewer: `who`. How likely are they to like, save, comment or share?","criteria":["Very unlikely","Unlikely","Likely","Very likely"]}}
jobs=[(k,w) for k in CAP for w in WHO]
with ThreadPoolExecutor(6) as ex: r=dict(ex.map(lambda j:(j,ask({"ctx":CTX,"h":CAP[j[0]],"who":WHO[j[1]]},Q)["answers"]),jobs))
for k in CAP: s={w:round(r[(k,w)]["eng"]["score"],2) for w in WHO}; print(k,s,round(sum(s.values())/3,2))
