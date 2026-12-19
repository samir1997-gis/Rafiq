# Next word-change quizzes (owner, 15 Dec 2026: "a few quiz style videos like the he eats she eats… different words and some other concepts
# than he/she"). Done already: I/she (g6), we (g7), you m/f (g8), past I/you (g9), they (g10), the dual (g11), the future (g12).
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
CTX = ("A 60-second TikTok quiz by Rafiq, an app teaching Arabic to Muslims: it teaches ONE small change to an Arabic word with three examples, "
       "states the rule, then quizzes the viewer twice (pick 1 of 3, 3-2-1 countdown) and asks 'how many did you get?'. Concept: ")
WHO = {"b": "a 26-year-old UK Muslim beginner learning Arabic for salah", "i": "a 33-year-old who knows the alphabet and some words", "p": "a 40-year-old parent learning with their kids"}
C = {"not":   "Negation: لا before a verb means 'don't'. أَفْهَمُ I understand → لا أَفْهَمُ I don't understand",
     "fem":   "Feminine: add ة to an adjective for a feminine noun. بَيْتٌ كَبِيرٌ a big house → سَيّارَةٌ كَبِيرَةٌ a big car",
     "the":   "'The': add ال to the front. كِتاب a book → الْكِتاب the book (and the sun letters: الشَّمْس, the ل goes silent)",
     "plural":"Plurals of people: مُسْلِم a Muslim → مُسْلِمُونَ Muslims; مُعَلِّم teacher → مُعَلِّمُونَ teachers",
     "order": "Commands: تَكْتُبُ you write → اُكْتُبْ write! ; تَقْرَأُ you read → اِقْرَأْ read! (the first word revealed of the Qur'an)",
     "past_we":"The past 'we': كَتَبَ he wrote → كَتَبْنا we wrote; ـنا on the end"}
Q = {"want": {"type": "score", "instructions": "`ctx``h` Viewer: `who`. How likely are they to watch to the end and try the quiz?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "useful": {"type": "score", "instructions": "`ctx``h` Viewer: `who`. How useful is this rule to them right now?", "criteria": ["Not useful", "A little", "Useful", "Very useful"]}}
jobs = [(k, w) for k in C for w in WHO]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"ctx": CTX, "h": C[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
rows = sorted(((k, sum(r[(k, w)][q]["score"] for w in WHO for q in Q) / 3) for k in C), key=lambda x: -x[1])
for k, v in rows: print(k, round(v, 2), {q: round(sum(r[(k, w)][q]["score"] for w in WHO) / 3, 2) for q in Q})
