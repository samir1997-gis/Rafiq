"""The words of "Understand Your Salah" (owner, 30 Dec 2026). The prayer lines, meanings and word meanings are the app's (salah-data.js, still
"awaiting teacher review"); the notes, transliterations and exercises are drafts. NOTHING here goes to print until a teacher has checked it."""
A = lambda s: f'<span class="a" lang="ar" dir="rtl">{s}</span>'

# share = how much of what you say in a four-rak'ah prayer (425 words, the app's count) is in the lines learnt so far
DAYS = [
 dict(n=1, part="takbir", line=0, say="Allahu akbar", name="The words that open your prayer", when="You say it to begin, and nearly every time you move.",
      times=22, times_note="times in a four-rak&lsquo;ah prayer",
      look="The big idea", note=f'{A("كَبِير")} means <b>big</b>. {A("أَكْبَر")} means <b>greater</b>, or <b>greatest</b>. Whatever is on your mind when you raise your hands, Allah is greater than it.',
      match=[("اللَّه", "Allah"), ("كَبِير", "big"), ("أَكْبَر", "greatest")],
      recall=None, tonight="Each time you hear or say <b>Allahu akbar</b>, think &ldquo;greater than whatever I was just thinking about&rdquo;."),
 dict(n=2, part="ruku", line=0, say="Subhana rabbiyal-&lsquo;azim", name="What you say in ruku", when="You say it while bowing, usually three times.",
      times=12, times_note="times in a four-rak&lsquo;ah prayer, saying it three times each bow",
      look="Find the &ldquo;my&rdquo;", note=f'{A("رَبّ")} is <b>Lord</b>. Add {A("ـي")} to the end and it&rsquo;s <b>my Lord</b>. The same ending works on other words: {A("كِتاب")} a book, {A("كِتابي")} my book.',
      match=[("سُبْحانَ", "glory be to"), ("رَبِّي", "my Lord"), ("الْعَظِيم", "the Magnificent")],
      recall=("From Day 1:", [("أَكْبَر", "greatest")]), tonight="Slow down on the second word in every ruku. Not only <b>the</b> Lord: <b>my</b> Lord."),
 dict(n=3, part="sujud", line=0, say="Subhana rabbiyal-a&lsquo;la", name="What you say in sujud", when="You say it with your forehead on the ground, usually three times.",
      times=24, times_note="times in a four-rak&lsquo;ah prayer, saying it three times each sujud",
      look="Lowest and highest", note=f'You already know two of the three words. The new one, {A("الْأَعْلى")}, has the same shape as {A("أَكْبَر")}: <b>most</b> great, <b>most</b> high. Your face is at its lowest, and you are calling Allah the Most High.',
      match=[("سُبْحانَ", "glory be to"), ("الْأَعْلى", "the Most High"), ("الْعَظِيم", "the Magnificent")],
      recall=("From Days 1 and 2:", [("أَكْبَر", "greatest"), ("رَبِّي", "my Lord")]), tonight=f"In every sujud, pause for one breath on the last word, <b>the Most High</b>."),
 dict(n=4, part="sujud", line=1, say="Rabbigh-fir li", name="Between the two sujuds", when="You say it while sitting between the two prostrations.",
      times=4, times_note="times in a four-rak&lsquo;ah prayer, saying it once each time you sit",
      look="Three words, one request", note=f'{A("لِي")} is made of two pieces: {A("لِـ")} <b>for</b> and {A("ـي")} <b>me</b>. It&rsquo;s the same {A("ـي")} you met on Day 2. This line isn&rsquo;t praise. You are asking for something.',
      match=[("رَبِّ", "my Lord"), ("اغْفِرْ", "forgive"), ("لِي", "me")],
      recall=("From Days 2 and 3:", [("الْعَظِيم", "the Magnificent"), ("الْأَعْلى", "the Most High")]), tonight="Before you say it, think of one thing you want forgiven. Then ask."),
 dict(n=5, part="rising", line=0, say="Sami&lsquo;allahu liman hamidah", name="Rising from ruku", when="Said while standing back up from bowing.",
      times=4, times_note="times in a four-rak&lsquo;ah prayer",
      look="Find the &ldquo;Him&rdquo;", note=f'{A("حَمِدَ")} means <b>he praised</b>. The {A("ـهُ")} on the end means <b>him</b>. So the line says Allah hears whoever praises <b>Him</b>. And you just did, in ruku.',
      match=[("سَمِعَ", "hears"), ("لِمَنْ", "the one who"), ("حَمِدَهُ", "praises Him")],
      recall=("From Days 3 and 4:", [("سُبْحانَ", "glory be to"), ("اغْفِرْ", "forgive")]), tonight="As you stand up, remember that you were heard."),
 dict(n=6, part="rising", line=1, say="Rabbana wa lakal-hamd", name="Your reply, standing", when="Said once you are standing straight again.",
      times=4, times_note="times in a four-rak&lsquo;ah prayer",
      look="From &ldquo;my&rdquo; to &ldquo;our&rdquo;", note=f'{A("رَبِّي")} is <b>my</b> Lord. {A("رَبَّنا")} is <b>our</b> Lord: {A("ـنا")} means <b>our</b>. You&rsquo;ll also hear this line without the {A("وَ")}. Both are authentic.',
      match=[("رَبَّنا", "our Lord"), ("وَلَكَ", "and to You"), ("الْحَمْدُ", "all praise")],
      recall=("From Days 4 and 5:", [("لِي", "me"), ("سَمِعَ", "hears")]), tonight="Day 5&rsquo;s line says Allah hears. Tonight, say this one as your answer."),
]
SHARE = {1: 10, 2: 19, 3: 36, 4: 39, 5: 42, 6: 45, 7: 45}
QUIZ = [("اللَّهُ أَكْبَرُ", ""), ("سُبْحانَ رَبِّيَ الْعَظِيمِ", ""), ("سُبْحانَ رَبِّيَ الْأَعْلى", ""), ("سَمِعَ اللَّهُ لِمَنْ حَمِدَهُ", ""), ("إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ", ""),
        ("اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ", ""), ("التَّحِيّاتُ لِلَّهِ", ""), ("السَّلامُ عَلَيْكُمْ وَرَحْمَةُ اللَّهِ", "")]
PLAN = [("Week 1", "The words you say most", ["Allahu akbar", "In ruku", "In sujud", "Between sujuds", "Rising from ruku", "Standing again", "Review"]),
        ("Week 2", "Al-Fatiha, line by line", ["Seeking refuge", "Bismillah", "All praise", "Most Merciful", "You alone", "Guide us", "The path", "Review"]),
        ("Week 3", "Sitting, and the salam", ["At-tahiyyat", "Peace on the Prophet", "Peace on us", "The shahada", "Opening du&lsquo;a", "Salawat 1", "Salawat 2", "Salam", "Review"]),
        ("Week 4", "Short surahs", ["Al-Ikhlas", "Al-Falaq", "An-Nas", "Al-Kawthar", "An-Nasr", "Pray it all"])]
