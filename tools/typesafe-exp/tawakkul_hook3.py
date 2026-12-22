# Tawakkul vs tawākul, round 3 (22 Dec 2026): hooks for the animated reel (h12-tawakkul), self-interest first, against round 2's winner ("might").
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/tawakkul_hook3.py
src = open("tools/typesafe-exp/tawakkul_hook2.py").read()
exec(src.split("H = {")[0])
CTX = ("A 30-second animated Reel from Rafiq, a small account teaching UK Muslims the Arabic they use. It opens on a camel walking off into a moonlit desert, "
       "its rope untied. It shows tawakkul (trusting Allah after doing your part) and tawaakul (doing nothing and calling it trust), one sound apart, then the "
       "camel hadith: 'Tie it, and trust' (al-Tirmidhi 2517). The spoken hook, big on screen: ")
H = {"stop_b": "STOP having tawakkul! You left your camel untied. That's NOT tawakkul!",
     "might": "You might not have tawakkul. You might have tawaakul, and they're not the same.",
     "stop": "STOP saying you have tawakkul... until you've heard this one word.",
     "not": "That's NOT tawakkul! If you do nothing and just say 'Allah will sort it out', Arabic has another word for it.",
     "camel": "NEVER leave your camel untied and call it tawakkul. Arabic has a different word for that.",
     "wrong": "You could be doing tawakkul WRONG, and one sound in Arabic shows you why.",
     "real": "Is your tawakkul REAL? One sound in Arabic will tell you.",
     "most": "MOST of us think we have tawakkul. We might actually have tawaakul."}
exec("WHO = {" + src.split("WHO = {")[1])

