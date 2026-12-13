# Kavasha — Google Play launch kit

## A. Create the developer account (one time)
1. Go to **play.google.com/console/signup** and sign in with the Google account that will own the app
   (a dedicated PERSPECTIVE account is best, e.g. the one behind perspectivethecoreaudit@gmail.com).
2. Choose the account type:
   - **Personal**: quickest; uses your legal name and ID. You can still show **"PERSPECTIVE"** as the developer name.
   - **Organization**: needs a registered business and a free **D-U-N-S number** (takes days to weeks).
3. Pay the one-time **US $25** registration fee.
4. Complete **identity verification**: legal name, address, government ID; verify phone and email. For personal
   accounts Google also asks you to confirm access to a real Android phone (via the Play Console app).
   Verification can take a few days.
5. **Important for new personal accounts:** before you can publish to everyone, Google requires a
   **closed test with at least 12 testers who stay opted in for 14 days in a row**. Line up 12 people with Gmail
   accounts (friends, family, early players) now; after the 14 days you apply for production access in the console.

(Play's rules change from time to time; the console shows the current steps.)

## B. Create the app in Play Console
- App name **Kavasha** · Default language **English (India)** · **Game** · **Free**
- Package (comes from the upload): `com.perspective.kavasha`
- Upload `app-release.aab` to the **Closed testing** track first (add your 12 testers), later promote to Production.
- Accept **Play App Signing** when asked (Google keeps the app-signing key; your upload key stays with you).

## C. Store listing (copy-paste)

**App name (30 max):** Kavasha
*(or, for search: "Kavasha: A Mythic Story-Game", 28 characters)*

**Short description (80 max):**
Cast out to die of thirst. 22 lives wait in the sand. Which Kavasha are you?

**Full description:**
On the banks of the Sarasvatī, the seers cast out a boy (a slave-woman's son, a gambler, no Brahmin) and left
him in the desert to die of thirst. In the old telling, he turned inward, saw the hymn to the Waters, and the
river changed her course to answer him.

But every other path he could have taken from that moment still waits in the sand.

KAVASHA is an interactive story-game. You are Kavasha. Every choice is yours, and your choices carry you into one
of twenty-two lives: from the ones who hand their worth away to the rare few who own it completely. Each asks one
quiet question: how much of your worth can anyone still take from you?

• A painted world: Indian graphic-novel art for every turning point
• Narrated in an Indian voice, with a raga score of bansuri, sitar and tanpura
• 22 lives to discover, across five heights, from Zero to Owned
• Your own Web of Paths, lit in the order you found them; no two players' webs are alike
• Three crowns: Ascending, Discerning, and King Kavasha
• A life clock: take too long to choose and the web closes over the moment; reincarnate and walk again
• A golden-thread hint, once two crowns are yours
• For the King: a reading of what your web says about ownership and discernment
• Plays fully offline · no ads · no accounts · no tracking

Inspired by the legend of Kavaṣa Ailūṣa in the Aitareya Brāhmaṇa, and by the retelling of India in Pixels.
A PERSPECTIVE piece: an audit for the mind.

**Category:** Games → Adventure (or Role Playing) · **Tags:** story-driven, mythology, choices matter
**Contact email:** perspectivethecoreaudit@gmail.com · **Website:** https://shonali-codes.github.io/perspective/
**Privacy policy URL:** https://shonali-codes.github.io/perspective/privacy.html
*(live once the `kavasha-reborn` branch is merged)*

**Graphics (in this folder):** `icon_512.png` (app icon) · `feature_graphic_1024x500.png` ·
`screenshots/01…07.png` (phone, 1080×1920).

## D. App content answers (Policy → App content)
- **Privacy policy:** the URL above.
- **Ads:** No, the app contains no ads.
- **App access:** All functionality is available without special access (no login).
- **Target audience:** 13–15, 16–17 and 18+ (not designed for children; keeps it out of the Families programme).
- **Content rating questionnaire** (IARC), answer truthfully:
  - Violence: yes, **mild / non-graphic**, in text and illustrations (raised staffs and spears, death in a mythic
    setting, no blood or gore).
  - Sexual content, nudity, crude humour, drugs/alcohol/tobacco: no.
  - Gambling: no (the word "gambler" appears in the story; there is no gambling mechanic, real or simulated).
  - Users interact / share content / location: no chat, no user content, no location.
  - Digital purchases: no. (The app links to the PERSPECTIVE website to order **physical** merch; physical goods are
    allowed to use external payment.)
  - Expect roughly **PEGI 12 / Teen**; the questionnaire decides.
- **Data safety form:**
  - Does the app collect or share user data? **Yes, collected** (only if the user places an order).
  - Data types collected: **Personal info**: Name, Email address, Phone number, Address · **Financial info**: Purchase history
    (the item ordered and the payment transaction ID the user types in).
  - For each: collection is **optional**; purpose **App functionality** (fulfilling the user's order); **not shared**
    with third parties (Formspree only processes it for us as a service provider); **processed ephemerally: No**.
  - Encrypted in transit: **Yes** (HTTPS) · Users can request deletion: **Yes** (by email).
  - Game progress stays on the device and is never sent, so it is **not** "collected".
  - Payment is made on Razorpay's own page; card/UPI/bank details never reach the app or us.
- **News app / Government / Health / Financial features:** No.

## E. Release checklist
- [ ] Merge `kavasha-reborn` → `main` (privacy page and site go live)
- [ ] Developer account verified
- [ ] Create app → upload AAB to **Closed testing** → add 12 testers → share the opt-in link
- [ ] Store listing + graphics + app-content answers above
- [ ] 14 days of closed testing → **Apply for production** → roll out
