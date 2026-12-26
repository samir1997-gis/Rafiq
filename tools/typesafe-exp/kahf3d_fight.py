# h15-kahf (#408), the owner's second hook ("are you prepared to fight the Dajjal?") and the order he asked for: hook, build, rehook halfway.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/kahf3d_fight.py
exec(open("tools/typesafe-exp/kahf3d_script.py").read().split('print("hooks")')[0])
P = "The Prophet, peace be upon him, "
H2 = {"left": H["left"], "fight": "Are you prepared to FIGHT the Dajjal?", "fight+ten": "Are you prepared to FIGHT the Dajjal? " + P + "left us with TEN ayat.", "fight+away": "Are you prepared to FIGHT the Dajjal? Don't even try. " + P + "said: stay AWAY from him.",
      "fight+away2": "Are you prepared to FIGHT the Dajjal? " + P + "told us to do the OPPOSITE.", "face": "Are you prepared to FACE the Dajjal?", "face+ten": "Are you prepared to FACE the Dajjal? " + P + "left us TEN ayat."}
BUILD = [("rain", "He'll tell the sky to RAIN... and it WILL."), ("green", "He'll tell the earth to grow, and it turns GREEN. Treasure will FOLLOW him. And he'll say: I'm your LORD.")]
WHY = ("why", "All of this? Just decoration. A TEST. And one day, Allah turns it all to DUST."); RE = ("REHOOK", "But WHICH ten? The answer is hidden in THIS ayah. LISTEN."); REST = [RE, *S[5:]]
A = [("hook", H["left"]), *BUILD, ("ask", "So how do ten ayat protect you? Scholars say: they show you the truth FIRST."), WHY, *REST]
B_ = [("hook", "Are you prepared to FIGHT the Dajjal?"), ("away", P + "told us to do the OPPOSITE. Stay AWAY from him. Because..."), *BUILD, ("ten", "But the Prophet left us TEN ayat that protect you. Scholars say: they show you the truth FIRST."), WHY, *REST]
if __name__ == "__main__":
    print("hooks"); table([(k, "(first line)", v) for k, v in H2.items()])
    for n, s in (("A", A), ("B", B_)): print(n); table([(k, " ".join(x for _, x in s[:i]), l) for i, (k, l) in enumerate(s)])
