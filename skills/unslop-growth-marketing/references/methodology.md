# The UNSLOP method

One framework for every asset type. Each letter is a family of problems a
reader notices, ordered by how much damage it does to trust.

| Letter | Family | What the reader feels | Typical signals |
|---|---|---|---|
| **U** | Unsupported claims | "I don't believe this." | Vague superlatives, phantom "studies show", round-number lifts with no source, guarantees, placeholder text, template testimonials, totals that do not add up, formula errors |
| **N** | Narrative filler | "Get to the point." | Throat-clearing openers, "it's important to note", "-ing" significance tails, recap sign-offs, chatbot residue, hedges, generic chart captions, topic-only slide titles |
| **S** | Stock phrasing | "I've read this 100 times." | AI vocabulary (unlock, elevate, seamless, robust, delve), template CTAs ("Unlock your potential"), "Whether you're X or Y", generic buttons |
| **L** | Lockstep structure | "This sounds machine-made." | Rule of three everywhere, "not X, it's Y", dash asides, "Topic: The Subtitle" headlines, three-beat slogans, emoji bullets, bold-lead bullet lists, identical slide layouts, even sentence lengths |
| **O** | Off-voice | "This isn't talking to me." | Hype adjectives, "businesses of all sizes", corporate filler (utilize, solutions), tone that does not match the brand or the moment |
| **P** | Platform misfit | "This looks broken here." | Over character limits, truncated hooks, markdown symbols in ads or email, missing unsubscribe or STOP, all-caps in Google Ads, sensitive details on lock screens, "click here" links, low-contrast overlay text |

The scanner tags each finding with one letter. Your judgement adds the
findings no pattern can catch: claims that are false, voice that is wrong for
the brand, the wrong awareness level, the wrong offer for the audience.

## Severity

| Sev | Meaning | Examples | Must fix? |
|---|---|---|---|
| 3 | Credibility, legal or platform risk | Invented-looking stats, fake-looking testimonials, placeholder text, formula errors, totals that do not match, hard limit breaks, missing unsubscribe/STOP, markdown in an ad, prompt-injection text | Always |
| 2 | Noticeable to a normal reader | Throat-clearing, stock templates, generic audience, "not X, it's Y", topic titles, visible truncation | Yes, unless a brand rule requires it |
| 1 | Polish | Single stock word, one dash aside, one triad, hedges, hype adjectives | When it helps; do not over-edit |

A single tell is weak evidence; clusters are strong evidence. One em dash is
fine (the Search Engine Land study of 1,000+ content pages found em dashes
did not hurt engagement). Five stock words, three triads and a recap header
in 200 words is slop.

## Scoring

The Slop Score is 0 to 100. It measures how dense the AI-style patterns are,
weighted by severity. It is not an AI detector and must never be described as
one.

```
W  = sum of weights of language findings (U, N, S, L, O)
     weight: severity 1 = 1, severity 2 = 2.5, severity 3 = 5
     Platform (P) findings are listed and must be fixed, but are not scored,
     so a clean sentence over a character limit is not called "slop".
D  = W / max(word_count, 40) x 100          (weighted findings per 100 words)
R  = rhythm penalty: +10 if sentence-length variation < 0.25, +5 if < 0.35
     (needs at least 6 sentences of 3+ words; variation = stdev / mean)
Score = min(100, round(100 x (1 - e^(-D/12)) + R))
```

| Score | Band | What to tell the user |
|---|---|---|
| 0-15 | Clean | Reads human. Light polish only. |
| 16-35 | Light slop | A few tells. Quick fixes. |
| 36-60 | Noticeable slop | Readers will notice. Rewrite the flagged lines. |
| 61-100 | Heavy slop | Rewrite from the facts up. |

Report risk flags (severity-3 count) next to the score, always. A score of 10
with one risk flag still needs that fix.

Manual estimate (no Python): count findings by severity, apply the formula
with a calculator, round to the nearest 5, and say it is an estimate.

## Fix protocol

Run these in order. Each step has a check.

### 1. Lock the facts
List every number, name, price, date, percentage, product feature, offer
term and claim in the original and in any "source of truth" reference.
This is the fact sheet. The fix may use only these facts.
- Check: `slop_scan.py ORIGINAL --compare FIXED` shows no new numbers.
- A claim with no proof: keep it honest ("Teams use it to cut reporting
  time") or mark `[ADD PROOF: source for "300%"]`. Never invent proof.

### 2. Find the job and the reader
Answer in one line each, from the asset, references and Step 2 answers:
- Who exactly is reading (role, situation, moment)?
- How aware are they (Schwartz levels in frameworks.md)?
- What one action should they take, and what stands in the way?
If the asset does not say, choose the most likely reading and state it.

### 3. Cut, then make it specific
Delete filler first (N). Then run the specificity ladder on every claim:

| Rung | Ask | Weak | Strong |
|---|---|---|---|
| Who | For whom? | "for businesses" | "for Shopify brands doing $1-5M" |
| What | What changes? | "boost productivity" | "your Monday report builds itself" |
| How much | By how much? | "save time" | "4 hours to 10 minutes" (only if in the fact sheet) |
| When | By when? | "fast" | "live in 15 minutes" |
| How | Why believe it? | "powerful AI" | "pulls Meta, Google and Stripe at 7am" |
| Proof | Who says so? | "studies show" | "Gartner 2025 survey of 400 CMOs" or cut |

Stop at the highest rung the fact sheet supports.

### 4. Apply the voice
- Brand rules given: follow them strictly. Banned words beat everything.
- Style examples given: match sentence length, formality, humour, person
  (we/you), and punctuation habits. Never copy lines.
- Nothing given: find the 1-3 best human lines in the original (specific,
  plain, a little personality). Those are the voice anchor. Match them.
- Default voice when there is nothing: plain, confident, specific, warm,
  second person, contractions, no hype.

### 5. Break the AI rhythm
- Vary sentence length on purpose: a 4-word line next to a 20-word one.
- Lists of three: keep only if all three are concrete and needed.
- At most one dash aside per piece; prefer full stops.
- Replace "It's not X, it's Y" with "It's Y."
- One idea per sentence. Lead with the most important word.
- Cut emoji unless the brand uses them; never as bullets.

### 6. Fit the platform
Apply channels.md: limits, truncation points, CTA style, legal lines, mobile
first. Put the hook in the first visible characters.

### 7. Choose the frame
Build the rewrite on the framework that fits the reader's awareness level
(frameworks.md): PAS for problem-aware, Before-After-Bridge for
solution-aware, proof-first for product-aware, offer-first for most-aware.
Check it with the 4 U's (useful, urgent, unique, ultra-specific) for
headlines and LIFT for landing pages.

### 8. Verify
- Re-scan: score 15 or less, no severity-3 findings (or each remaining one
  explained).
- Fact check: no new numbers or claims.
- Limits: all fields fit.
- Meaning: same offer, audience, destination and legal lines.
- Read aloud test: would a smart human marketer at this brand say it this
  way to one customer? If not, rewrite that line.

## What not to do

- Do not swap one stock word for another ("unlock" to "unleash").
- Do not "humanize" by adding typos, slang the brand never uses, or fake
  anecdotes.
- Do not strip all personality to get a low score. Low score plus no voice
  is a failed fix.
- Do not change the offer, price, legal copy, or brand terms.
- Do not claim the original was AI-written.
