# The re-cut (22 Dec 2026): hooks that don't give the answer away, and the whole script, first cut against re-cut.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/tawakkul_hook4.py
src = open("tools/typesafe-exp/tawakkul_hook2.py").read(); run = "WHO = {" + src.split("WHO = {")[1]; exec(src.split("H = {")[0])
CTX = "A 35-second animated Reel from Rafiq, teaching UK Muslims Arabic. It opens on a loose camel walking through a moonlit desert. The spoken hook, big on screen: "
H = {"never": "NEVER say you have tawakkul until you've heard this!", "stop": "STOP! That might NOT be tawakkul!",
     "never_mix": "NEVER mix up tawakkul with the word that sounds just like it.",
     "never_confuse": "NEVER confuse tawakkul with THIS word. It sounds almost the same.",
     "never_camel": "NEVER answer this too quickly: do you tie your camel, or do you trust Allah?",
     "tie": "Do you tie your camel... or trust Allah? MOST people get this wrong.",
     "one": "ONE sound separates tawakkul from something you do NOT want.",
     "think": "What YOU think is tawakkul might be something else completely.",
     "stop_think": "STOP! What you call tawakkul might be something else completely.",
     "stop_wait": "STOP calling it tawakkul! It might be the word that sounds just like it.",
     "stop_taw": "STOP having tawaakul! I did NOT say tawakkul.",
     "never_old": "NEVER leave your camel untied and call it tawakkul.", "stop_old": "STOP having tawakkul! You left your camel untied. That's NOT tawakkul!"}
exec(run)
o = open("tools/typesafe-exp/tawakkul_order.py").read(); a, b = o.index("H = {"), o.index("WHO = {")
CTX = "The full script of a 35-second animated Reel teaching UK Muslims Arabic. "
H = {"cut1": "NEVER leave your camel untied and call it tawakkul. Arabic has a different word for that. And by the end you'll know which one you've got. Tawakkul: you do your part, then trust Allah with the result. Tawaakul: stretch one sound, and now you do nothing and call it trust. But a man asked the Prophet: should I tie my camel, or leave it loose and trust Allah? Tie it, and trust. Which one was your week? Comment below, and send this to the friend who never ties the camel.",
     "cut2": "NEVER say you have tawakkul until you've heard this! There's another word that sounds almost the same. And it might be the one you've got. A man asked the Prophet: should I tie my camel, or leave it loose and trust Allah? Trusting Allah means you leave it loose, right? No! He said: tie it, and trust. Tawakkul: you do your part, then you trust Allah with the result. So what do you call it when you don't tie it? Tawaakul. One stretched sound. You do nothing, and call it trust. So which one was your week? Comment below, and send this to the friend who never ties the camel."}
exec(o[b:])
