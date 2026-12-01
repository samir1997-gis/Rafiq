# Captions for the two Madinah vlog cuts (1 Dec 2026): the full vlog (a morning at Masjid an-Nabawi + 5 phrases) and the phrases-only cut.
exec(open("tools/typesafe-exp/darasa_caption.py").read().split("CTX =")[0])
FULL = ("A 1:51 Instagram Reel from Rafiq, a small account teaching the Arabic Muslims use. A natural vlog: the creator at Masjid an-Nabawi in Madinah "
        "after Fajr, the sunrise, the cold, the peace; then 5 Arabic phrases (where is..., the market, the nearest toilet, the nearest restaurant, "
        "what time is Maghrib) and the last: bikam (how much) to get local prices instead of tourist prices.")
PHR = ("A 1:09 Instagram Reel from Rafiq, a small account teaching the Arabic Muslims use, filmed at Masjid an-Nabawi in Madinah: 5 Arabic phrases "
       "(where is..., the market, the nearest toilet, the nearest restaurant, what time is Maghrib) and the last: bikam (how much) to get local "
       "prices instead of tourist prices.")
WHO = {"scroller": "a 25-year-old UK Muslim scrolling for fun", "planner": "a 32-year-old planning Umrah next year", "follower": "an existing follower who noticed the account went quiet"}
T = "#madinah #umrah #learnarabic #arabic #muslim"
CAP = {
 ("full", "back"): f"Back from Umrah 🤍 A morning in Madinah after Fajr 🌅🕌\n\nThe sun really does rise here like nowhere else. And if you're going, here are 5 Arabic phrases you'll actually use 🗣️ The last one will save you from tourist prices 👀\n\nSave this for your trip 📌 and tag who you're going with 👇\n\n{T}",
 ("full", "dua"): f"A morning in Madinah 🕌🌅\n\nFajr at Masjid an-Nabawi, the cold, the peace… and 5 Arabic phrases you'll need when you go. The last one stops you paying tourist prices 👀\n\nMay Allah invite every one of you to His Messenger's city 🤲 Save this for when He does 📌\n\n{T}",
 ("phr", "save"): f"5 Arabic phrases you'll NEED in Madinah 🕌\n\n📍 Where is…?\n🛍️ Where's the market?\n🚻 Where's the nearest toilet?\n🍽️ Where's the nearest restaurant?\n🕌 What time is Maghrib?\n💸 And the last one stops you getting tourist prices 👀\n\nSave this for your next trip 📌\n\n{T}",
 ("phr", "short"): f"Going to Madinah? Learn these 5 Arabic phrases first 🕌 The last one will save you money 💸👀\n\nWhich one would you use most? 👇 Save it for your trip 📌\n\n{T}"}
Q = {"engage": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How likely are they to save, share or comment?", "criteria": ["Very unlikely", "Unlikely", "Likely", "Very likely"]},
     "warmth": {"type": "score", "instructions": "`ctx` Caption: `h`. Viewer: `who`. How genuine and appealing does it feel?", "criteria": ["Cold or salesy", "A bit flat", "Appealing", "Very appealing and genuine"]},
     "fair": {"type": "score", "instructions": "`ctx` Caption: `h`. Is it accurate to the video and respectful, without overclaiming?", "criteria": ["No", "Partly", "Mostly", "Fully"]}}
jobs = [(k, w) for k in CAP for w in WHO]
with ThreadPoolExecutor(12) as ex: r = dict(ex.map(lambda j: (j, ask({"ctx": FULL if j[0][0] == "full" else PHR, "h": CAP[j[0]], "who": WHO[j[1]]}, Q)["answers"]), jobs))
print(f"{'':14}" + "".join(f"{q:>9}" for q in Q) + "   total")
for k in CAP:
    s = {q: sum(r[(k, w)][q]["score"] for w in WHO) / 3 for q in Q}
    print(f"{k[0] + '/' + k[1]:14}" + "".join(f"{s[q]:9.2f}" for q in Q) + f"   {sum(s.values()):.2f}")
