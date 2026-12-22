# Hooks for the owner's own take on tawakkul (version C, 22 Dec 2026), from his idea "you really need to stop having tawakkul, it could be ruining your life".
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/tawakkul_founder_hook.py
src = open("tools/typesafe-exp/tawakkul_hook2.py").read(); exec(src.split("H = {")[0])
CTX = ("A 40-second Reel: Samir, a young British Muslim who founded an Arabic-learning app, talks to camera with animated shots of a camel in the desert. "
       "He explains tawakkul (do your part, then trust Allah) against tawaakul (do nothing and call it trust), with the camel hadith (al-Tirmidhi 2517). His first words: ")
H = {"ruin": "You really need to stop having tawakkul. It could be ruining your life.",
     "twist": "You need to stop having tawaakul. It could be ruining your life. And no, I didn't say tawakkul. Listen again.",
     "think": "What you think is tawakkul could be ruining your life.",
     "not": "You need to stop having tawakkul... because I don't think that's what you've actually got."}
exec("WHO = {" + src.split("WHO = {")[1])
