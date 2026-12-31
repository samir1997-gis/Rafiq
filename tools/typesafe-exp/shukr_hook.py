# Hooks for the owner's on-camera reel on shukūr at the end of the year (31 Dec 2026).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("The first line, said to camera by the founder of a small account teaching the Arabic Muslims use, in a 60-second Instagram reel posted on 31 December. The reel: "
       "the Arabic word shukur (gratitude) comes from a root the Arabs used for an animal that eats a little and still shows it by filling out; so shukr is a blessing that shows on you; "
       "Qur'an 25:62, night and day follow each other for whoever wants to remember or wants shukur; the Prophet's feet swelled in prayer: 'should I not be a thankful servant?'; "
       "it asks the viewer to name one blessing from this year.")
WHO = {"scroller": "a 22-year-old UK Muslim scrolling for fun", "learner": "a 34-year-old who has tried to learn Arabic before and given up", "revert": "a 30-year-old revert"}
CAP = {"animal": "Arabs used the word shukr for an ANIMAL before you go into the new year, you need to know why.",
       "wrong": "You said Alhamdulillah all year. But was it shukr?",
       "gone": "365 days just left your life. Allah tells you what they were for.",
       "one": "Before this year ends, there's one Arabic word you need.",
       "enough": "Saying Alhamdulillah isn't shukr. Not on its own."}
Q = {"stop": {"type": "score", "instructions": "`ctx` Opening line: `h`. Viewer: `who`. How likely are they to keep watching past the first 3 seconds?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "sincere": {"type": "score", "instructions": "`ctx` Opening line: `h`. Does it sound sincere and respectful, and true to the video?", "criteria": ["Not at all", "Partly", "Mostly", "Fully"]}}
jobs = [(k, w) for k in CAP for w in WHO for _ in range(2)]
with ThreadPoolExecutor(24) as ex: res = list(ex.map(lambda j: (j, ask({"ctx": CTX, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
for k in CAP: print(f"{k:9}", {q: round(sum(a[q]["score"] for (kk, _), a in res if kk == k) / 6, 2) for q in Q})
