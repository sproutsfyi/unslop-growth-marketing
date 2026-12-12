# Channel rules

Limits change. Treat "visible" and "recommended" numbers as defaults, and
tell the user to confirm hard limits in the platform if a number is critical.
Scanner field names in brackets.

## Paid social and search ads

**Meta (Facebook, Instagram)**
- Primary text [primary_text]: about 125 characters show before "See more";
  the hook must land there. Reels show far less, so lead with the hook.
- Headline [headline]: about 40 characters visible. Description: about 30.
- Most people watch with sound off: copy and overlays must work silently.
- Meta Advertising Standards: do not assert or imply personal attributes
  ("Are you struggling with debt?", "Other diabetics love this"). Rewrite to
  the offer ("Debt help from licensed advisors"). Special ad categories
  (credit, employment, housing, social issues) restrict targeting and claims.
- Health, weight loss, finance: no unrealistic before/after promises.

**Google Ads (responsive search)**
- Headline [headline] 30 characters (hard), up to 15 headlines; description
  [description] 90 (hard), up to 4; display path [path] 15 (hard).
- Write headlines that work in any combination; include the main keyword in
  some; pin only when legally required.
- Editorial policy: no gimmicky caps ("FREE"), repeated punctuation ("!!"),
  or emoji. One exclamation mark per ad at most, never in headlines.
- Vary headline jobs: keyword, benefit, proof, offer, CTA, brand.

**TikTok** - ad text [primary_text] up to 100 characters. Native creator voice
beats polished brand voice; on-screen captions carry the message.

**LinkedIn** - intro [primary_text] about 150 characters visible; headline about
70. Specific roles and outcomes beat buzzwords; numbers need a source.

## Image creatives (overlay text, copy, CTA only)

Never redesign the image. Deliver only:
1. **Transcription** of what the image says now, in reading order, with its
   position (top, centre, bottom, button, badge, legal line).
2. **Findings** per text element.
3. **Fixed text** for each element, in the same position, at the same or
   shorter length (count characters; stay within about 10% of the original
   so it fits the same box), plus 2-3 alternatives for the headline.
4. **Text-only notes** where they affect readability (allowed): "overlay is
   over 20 words, cut to under 10", "CTA text should be a verb", "legal line
   is cut off". Do not suggest new images, layouts, colours or fonts.

Best practice behind the fixes:
- Phone-size test: overlay headline readable at thumbnail size; about 3-8
  words; one idea.
- Keep text out of platform UI zones in 9:16 placements (Meta advises leaving
  roughly the top 14% and bottom 35% of Reels clear); flag text that sits
  there as "may be covered", without redesigning.
- Contrast: if text is hard to read, say so as a text finding (WCAG 2.2 1.4.3
  asks for 4.5:1, or 3:1 for large text). The fix is the user's designer's call.
- Message match: overlay, primary text and landing page headline should make
  the same promise.
- CTA button: outcome verb, 2-4 words ("Get 20% off", "Book a demo").

## Landing pages

- LIFT model: value proposition, relevance, clarity, anxiety, distraction,
  urgency. Every severity-2 landing page finding should map to one.
- Above the fold: headline (benefit), subhead (how), proof, one primary CTA.
- Message match with the ad or email that sends traffic.
- Scannable (Nielsen Norman Group): people scan in F and layer-cake patterns;
  front-load headings and first words; short paragraphs; descriptive
  subheads.
- One H1. Title tag [title] about 60 characters; meta description
  [meta_description] about 155. Unique, specific, with the main term.
- Forms: ask only what is needed; say what happens after submit; put risk
  reversal (refund, cancel anytime, no card) next to the CTA.
- Link text says where it goes (WCAG 2.4.4). Images have alt text that
  describes them.
- Proof: real logos, numbers with sources, named reviews with permission.

## Email

- Subject [subject] about 35-50 characters on mobile; preheader [preheader]
  40-100 characters; together they make one thought. No deceptive subjects
  (CAN-SPAM).
- From name a real person or the brand people know.
- One primary CTA. Button text is an outcome.
- Legal: unsubscribe link and postal address (CAN-SPAM, US); consent,
  sender identification and unsubscribe (CASL, Canada); Gmail and Yahoo bulk
  sender rules require one-click unsubscribe (List-Unsubscribe header) and
  low spam rates.
- Merge tags have fallbacks ("Hi there," not "Hi {{first_name}},").
- Accessible: real text not text-in-images, alt text, 14px+ body, dark-mode
  safe.
- Cut the warm-up paragraph; first line should earn the second.

## Push notifications (Apple HIG and Android)

From Apple's Human Interface Guidelines (Notifications):
- Concise, informative, valuable at a glance.
- Do not include the app name (the system shows the icon).
- No sensitive, personal or confidential details (lock screens are public).
- Title: short, title-style capitalisation, no ending punctuation. Body:
  complete sentences, sentence case, proper punctuation.
- Do not send multiple notifications for the same thing.
- Do not tell people to do tasks inside the app; give the information.
Also:
- App Store Review Guideline 4.5.4: promotional pushes need explicit opt-in.
- Title [title] about 40 characters; body [body] about 120 characters as a
  safe default for both iOS and Android lock screens. Front-load the point.
- Deep link to the exact content; send in the user's time zone.
- Personalisation tokens need fallbacks.

## SMS

- One segment: 160 GSM-7 characters, or 70 if any emoji or special character
  forces Unicode. Longer messages split and cost more.
- Identify the brand in the first words. Include opt-out ("Reply STOP").
- US: marketing texts need prior express written consent (TCPA); follow CTIA
  guidance (brand ID, STOP/HELP). Canada: CASL consent and unsubscribe.
- Prefer branded links over public URL shorteners (carriers filter them).
- Respect quiet hours.

## Dashboards (screenshots, exports, BI pages)

Grounded in Stephen Few (dashboard design), Edward Tufte (data-ink),
IBCS SUCCESS rules and Storytelling with Data:
- Each tile title states the takeaway or the question it answers.
- Every KPI shows: value, unit, period, comparison (target, prior period or
  benchmark) and direction. "Revenue $1.2M" alone is slop; "Revenue $1.2M in
  Nov, 8% above target" is information.
- Consistent periods and units across tiles; say what "conversion" means.
- Remove decoration that carries no data (3D, gradients, icons, gauges for
  single numbers). Pie charts only for 2-4 parts of a whole.
- Same colour means the same thing everywhere; highlight only what matters.
- Show data source and last refresh time.
- AI-written insight boxes: replace "shows an upward trend" with what moved,
  by how much, versus what, and the likely driver (marked as hypothesis if
  not proven).
- For screenshots: fix only titles, labels, captions and insight text, as
  with image creatives. List any number problems you can see.

## Spreadsheets (Excel, Google Sheets)

Grounded in the FAST modelling standard (flexible, appropriate, structured,
transparent):
- No formula errors (#REF!, #DIV/0!, #N/A) in shared views.
- Totals match their parts, or are labelled when they are not simple sums.
- One number format and unit per column; units in headers.
- Inputs separate from calculations; no hard-coded numbers inside formulas.
- Headers frozen; no merged cells in data ranges; consistent date format.
- Text cells (notes, insights, ad copy columns): apply the copy rules.
- When delivering a fixed file, keep sheet names, column order and formulas;
  add a "Changes" column or sheet instead of silently overwriting.

## Slide decks

Grounded in the Minto Pyramid Principle and SCQA:
- Action titles: each title is a full-sentence conclusion. Reading only the
  titles should tell the whole story (ghost-deck test).
- One message per slide; the body proves the title.
- Numbers carry source and period on the slide.
- Cut "Overview", "Key Insights", "Thank you", "Questions?" filler slides or
  turn them into content.
- Vary structure by content, not a fixed three bullets per slide.
- Executive summary first: answer, then the reasons.
- Speaker notes are copy too: same rules.

## Social posts (organic)

- First line is the hook; most platforms cut after one to three lines.
- Hashtags: a few relevant ones at the end, never mid-sentence stacks.
- Emoji only if the brand uses them; never as bullets for every line.
- No "Here's why 🧵👇" template openers unless it is the creator's real voice.
