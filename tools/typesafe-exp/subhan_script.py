# The SubhanAllah reel (#410): the owner's reference (taalam.institute) made our own. Hook, then the script beat by beat.
# Run: TYPE_SAFE_KEY=... python3 tools/typesafe-exp/subhan_script.py
import sys
exec(open("tools/typesafe-exp/kahf3d_script.py").read().split('print("hooks")')[0])
CTX = "A whispered, animated 3D Reel by an account teaching the Arabic of the Qur'an, about what SubhanAllah means. `sofar` is what they have heard, `line` is what comes next."
Q["share"] = sc_("After `line`, how likely are they to send this Reel to someone?", ["No reason to", "Might think about it", "Likely", "They'd send it now"])
Q["comment"] = sc_("After `line`, how likely are they to write a comment?", ["No reason to", "Might think about it", "Likely", "They'd comment now"])
H = {"hiding": "You've said SubhanAllah your whole life. But do you know what's HIDING inside it?", "swim": "There's a SWIMMER hiding inside the word SubhanAllah.", "drown": "Say SubhanAllah when you're DROWNING. Here's why.", "whale": "Why did Yunus, peace be upon him, say SubhanAllah from inside a WHALE?", "wrong": "You're saying SubhanAllah... and missing what's INSIDE it."}
S = [("hook", H["hiding"]), ("glory", "We translate it as 'glory be to Allah'. But look at its root. Sabaha. To SWIM."), ("orbit", "Allah uses it for the sun and the moon. Each one, swimming in its orbit."), ("far", "And from that same root comes tasbih: saying Allah is FAR above every flaw. Far above every problem you have."),
     ("share", "Who do you know that's drowning right now? This next part is for THEM."), ("REHOOK", "Because one man said it from the darkest place on earth. Under the night. Under the sea. Inside a WHALE."),
     ("dua", "[Recitation of the ayah 21:87, translation on screen] He called out in the darkness: There is no god but You. SubhanaK. I was one of the wrongdoers."), ("above", "He didn't even ask to get out. He just said: You are FAR above this. The mistake was mine."),
     ("answer", "And Allah SAVED him. Then the ayah says: and THIS is how We save the believers. Not just him. YOU."), ("promise", "The Prophet, peace be upon him, said: no Muslim ever calls on Allah with these words, except that Allah ANSWERS him."), ("end", "So what are you asking Allah for? Say it now... and comment ameen for everyone else drowning tonight.")]
ALT = [("share2", " ".join(x for _, x in S[:4]), "Someone you know is going under right now. Send them this. The next part is for THEM."), ("share3", " ".join(x for _, x in S[:10]), "Someone you know needs this du'a tonight. Send it to them."), ("end2", " ".join(x for _, x in S[:10]), "So next time you're going under... don't just say it. MEAN it.")]
M = [*S[:4], ("REHOOK", "But there's ONE du'a with SubhanAllah inside it. The Prophet, peace be upon him, said: no Muslim ever calls on Allah with it... except that Allah ANSWERS him."), ("share", "Someone you know needs it tonight. Send it to them."), ("whale", "It was first said in the darkest place on earth. Under the night. Under the sea. Inside a WHALE."),
     S[6], S[7], S[8], ("end", "So... what are you asking Allah for? Say it now. And comment ameen, for everyone else asking tonight.")]      # the promise moved to the middle: rehook, and the reason to share
if "2" in sys.argv: S, H, ALT = M, {}, []
if __name__ == "__main__":
    rows = [(k, "(first line)", v) for k, v in H.items()] + [(n, " ".join(x for _, x in S[:i]), l) for i, (n, l) in enumerate(S)] + ALT; r = run([(a, b, w) for _, a, b in rows for w in WHO]); assert len(r) == 3 * len(rows)
    for i, (n, _, l) in enumerate(rows): print(f"{n:8}", {q: round(sum(x[q]["score"] for x in r[i * 3:i * 3 + 3]) / 3, 2) for q in Q}, l[:60])
