# The three quizzes of 15 Dec 2026 (g13 the, g14 past we, g15 plurals of people): is each script clear and correct for a beginner?
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
import json
L = {}
for l in json.load(open("brag-quiz/voice/dec15-lines.json")):
    if l["voice"].startswith("N2l"): L.setdefault(l["file"][:3], []).append(l["text"])
SHOWN = {"g13": "On screen: كِتاب a book → الْكِتابُ the book → الشَّمْسُ the sun (the ل is silent). Quiz: بَيْت a house → the house? [بَيْتِي, الْبَيْتُ ✓, بُيُوت]; رَجُل a man → the man? [الرَّجُلُ ✓, رِجال, رَجُلانِ]",
         "g14": "On screen: كَتَبَ he wrote → كَتَبْتُ I wrote → كَتَبْنا we wrote. Quiz: ذَهَبَ he went → we went? [ذَهَبْتُ, ذَهَبْنا ✓, ذَهَبُوا]; سَمِعَ he heard → we heard? [سَمِعْنا ✓, سَمِعَتْ, سَمِعْتُ] (as in سَمِعْنا وَأَطَعْنا, 2:285)",
         "g15": "On screen: مُسْلِم a Muslim → مُسْلِمُونَ Muslims → مُعَلِّمُونَ teachers. Quiz: مُهَنْدِس an engineer → engineers? [مُهَنْدِسُونَ ✓, مُهَنْدِسِي, مُهَنْدِسَة]; مُؤْمِن a believer → believers? [مُؤْمِنانِ, مُؤْمِنُونَ ✓, مُؤْمِنَة]"}
Q = {"clear": {"type": "score", "instructions": "A 45-second TikTok Arabic quiz for UK Muslim beginners. Voiceover: `vo`\n`shown`\nHow clear is the rule to a beginner?", "criteria": ["Confusing", "Somewhat clear", "Clear", "Very clear"]},
     "right": {"type": "noul", "instructions": "Voiceover: `vo`\n`shown`\nIs every Arabic form and its English meaning correct, with exactly one right answer per quiz question?"},
     "try":   {"type": "score", "instructions": "Voiceover: `vo`\n`shown`\nHow likely is a beginner scrolling TikTok to try answering both questions?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]}}
for v in L:
    a = ask({"vo": " ".join(L[v]), "shown": SHOWN[v]}, Q)["answers"]
    print(v, {k: a[k].get("score", a[k].get("value", a[k])) for k in a})
