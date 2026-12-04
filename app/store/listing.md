# Rafiq in the App Store and Google Play: the listing (#352)

Paste into App Store Connect and the Play Console. Name and subtitle were checked with TypeSafe
(`tools/typesafe-exp/store_listing.py`: 5.56 of 6, ahead of "Learn Arabic & Salah" and "Learn Arabic for Salah").
Every claim matches the app (2.3): 875 words with audio, 48 conversations, 16 units, every word of the salah and 10 short surahs.

## App Store

**Name** (30): Rafiq Arabic (owner, 4 Dec 2026: for Muslims and non-Muslims alike)
**Subtitle** (30): Your Arabic learning companion (owner, 4 Dec 2026; TypeSafe preferred "Understand every word you pray": 2.4–2.9 vs 2.1–2.5 tap; can change with any update)
**Category:** Education (secondary: Reference)
**Keywords** (100, no spaces; the name's words are already searched, so they aren't repeated):
`quran,salah,namaz,prayer,islam,learn,alphabet,quranic,dua,vocabulary,surah,fusha,msa,reading,words`

**Promotional text** (170, can be changed any time without review):
Short daily Arabic lessons from the very first letter, with audio, reviews that make words stick, and every word of your salah explained.

**Description:**

Understand every word of your salah, and learn the Arabic Muslims use, a few minutes a day.

Rafiq takes you from the very first letter to real conversations. Every lesson is short, every word has audio, and Rafiq brings words back just before you'd forget them, so they stick.

YOUR SALAH, WORD BY WORD
• Every word of the prayer explained, from the opening takbīr to the closing salām
• 10 short surahs, word by word
• Pray along: the whole prayer at praying pace, each word lit with its meaning
• Start with the 20 words you say most: over half of everything you say in a four-rakʿah prayer

FROM THE FIRST LETTER
• A reading starter: the letters in shape families, how they join, the vowel marks
• The basics: say your first sentence with your own name
• 16 everyday units, 48 conversations and 875 words with audio, all fully vowelled
• Grammar one idea at a time, in plain English

PRACTISE AND REMEMBER
• Reviews timed for just before you'd forget, built from your own lessons
• Reply in your own words and get feedback on your Arabic
• Real-life scenes: the airport, the doctor, the masjid, a restaurant and more
• Verbs, joining words, a spelling bee, numbers, days, months and colours
• Ask Rafiq, your AI tutor: ask anything about Arabic, or tap Why? after a mistake

MADE FOR YOUR DAY
• 5 to 10 minutes a day, with a daily reminder at the time you choose
• Lessons and audio work without a connection
• Your progress follows you between your phone and rafiq-arabic.com

The Arabic and its vowel marks are checked by a teacher. Rafiq teaches language; for questions about how to pray, ask a scholar.

PLANS
Start with a free week. Then choose Essentials or Complete, monthly or yearly. Payment is charged to your Apple ID at confirmation of purchase. Subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period. Manage or cancel any time in your App Store account settings.

Terms of use: https://rafiq-arabic.com/terms.html
Privacy policy: https://rafiq-arabic.com/privacy.html

**URLs:** Support https://rafiq-arabic.com/help.html · Marketing https://rafiq-arabic.com · Privacy https://rafiq-arabic.com/privacy.html
**Copyright:** 2026 Rafiq

**Subscriptions** (App Store Connect → Subscriptions, one group "Rafiq"; ids as created on 4 Dec 2026: Essentials without the s, `rafiq_essential_…`; `supabase/functions/_shared/store.ts` and `app/app-store.js` read both):
| Product id | Name shown | Period | Introductory offer |
|---|---|---|---|
| rafiq_essential_monthly | Essentials (monthly) | 1 month | Free, 1 week |
| rafiq_essential_yearly | Essentials (yearly) | 1 year | Free, 1 week |
| rafiq_complete_monthly | Complete (monthly) | 1 month | Free, 1 week |
| rafiq_complete_yearly | Complete (yearly) | 1 year | Free, 1 week |
Prices (owner, 4 Dec 2026): the store's 15% (small business programmes; enrol first) is split 50/50 with the user,
so the app price is about 8.1% above the website's (app price A, website P: A − P = P − 0.85A, A = P ÷ 0.925), at the
nearest store price point. The website keeps its prices. Same prices on Google Play.

| Product id | Website | App Store / Google Play |
|---|---|---|
| rafiq_essential_monthly | £6.99 | £7.49 |
| rafiq_essential_yearly | £49.99 | £53.99 |
| rafiq_complete_monthly | £11.99 | £12.99 |
| rafiq_complete_yearly | £79.99 | £86.99 |

Inside the app no website price is shown (Apple 3.1.3: no pointing to cheaper buying elsewhere): the upsells name no price
(`RafiqPlan.priceLine`), the Plans screen shows the store's, and the terms name none.

## App privacy (App Store Connect → App Privacy)

Tracking: **No** (no ads, no tracking SDKs, nothing shared with data brokers).
Data collected, all **linked to the user**, **not used for tracking**, purpose **App functionality**:
| Apple's category | What it is in Rafiq |
|---|---|
| Contact info → Email address | the account's email |
| Contact info → Name | the name given at sign-up |
| Identifiers → User ID | the account id |
| Purchases → Purchase history | the plan bought (through the App Store) |
| Usage data → Product interaction | lessons done, words learnt, reviews, streak (to save progress) |
| User content → Other user content | questions to Ask Rafiq; sentences typed in answers |
| Diagnostics → Other diagnostic data | device and browser type, only when the learner sends a report |

Not collected: audio. "Record yourself" stays on the phone; spoken answers are turned into text by the phone's own speech recognition.

The app's `PrivacyInfo.xcprivacy` says the same.

## Age rating

No objectionable content in any category, but override to **13+** (owner, 4 Dec 2026): the terms' minimum age is 13, and Apple
asks the rating to match it; Ask Rafiq is an open AI chat. Not "Made for Kids". If App Store Connect asks about AI assistants or chat,
answer **yes**: Ask Rafiq is an AI tutor, limited by its instructions to Arabic and the course; answers can be reported (⚑).
China mainland: not offered (AI chat there needs a CAC licence); App Compliance → AIGC in China: **No**.

## App Review information

**Sign-in:** review@rafiq-arabic.com · password: the one you set as the GitHub secret `REVIEW_PASSWORD`
(created by Supabase users → `review-account`; it has Complete for free and opens on Home).

**Notes for the reviewer** (paste):
Rafiq teaches Arabic in short daily lessons. An account is needed because each learner's progress, review schedule and plan are saved to their account and sync between devices (and rafiq-arabic.com). The demo account above is signed up, set up and has every feature open.
• Press Continue on Home to start the next lesson; lessons and audio also work offline.
• Ask Rafiq (the Rafiq tab) is an AI tutor powered by Anthropic's Claude. Before the first question the app explains what is sent and asks permission; nothing is sent without it.
• Subscriptions are sold only through in-app purchase (Plans). Sign in with Apple is offered on the sign-in screen.
• Daily reminders are local notifications, only after the learner turns them on.

## Google Play

**App name** (30): Rafiq Arabic
**Short description** (80): Learn Arabic from the first letter and understand every word of your salah.
**Full description:** the App Store description, with the PLANS paragraph as:
Start with a free week. Then choose Essentials or Complete, monthly or yearly. Subscriptions renew automatically until you cancel; manage or cancel any time in Google Play → Payments & subscriptions.
**Category:** Education · **Tags:** Language learning, Education
**Subscriptions:** `rafiq_essentials` and `rafiq_complete`, each with base plans `monthly` and `yearly`, and a free 1-week trial offer.
**Data safety:** the same data as App privacy above: collected, not shared, encrypted in transit, deletable in the app (Settings → Delete my account) or by email.
**Content rating:** answer the IARC questionnaire with no violence, sexual content, gambling or user-to-user communication; it comes out as Everyone / PEGI 3.
**Testing before release:** a new personal Play account needs a closed test with at least 12 testers for 14 days before going public.
