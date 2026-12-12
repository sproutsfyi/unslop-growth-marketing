# How to fix AI slop in a Meta ad creative (DTC skincare example)

**Short answer:** keep the image, change the words. Unslop read the overlay text, primary text, headline and CTA of a skincare ad, flagged two compliance risks ("clinically proven" and "#1 dermatologist-recommended") and nine noticeable AI patterns, then rewrote only the text using facts from the brand's own fact sheet. Slop Score went from **99 to 0**, risk flags from **2 to 0**, and the design did not change.

*Fictional brand and data. Scores are real scanner output on the files in this folder.*

![Before and after of a Mossgrove Skincare Instagram feed ad. Before: "Unlock Your Most Radiant Skin Ever", "Clinically proven to transform dull skin in just 7 days!", "#1 Dermatologist-Recommended Serum", CTA "Learn More". After: "Brighter-looking skin in 4 weeks", "15% vitamin C + ferulic. Fragrance-free.", "4.7 stars from 2,316 reviews", CTA "Shop the serum". Same image and layout.](meta-ad-before-after.png)

## The scenario

| | |
|---|---|
| **Brand** | Mossgrove Skincare (fictional DTC brand, US and Canada) |
| **Asset** | Instagram feed ad (4:5): overlay headline, overlay subhead, badge, CTA button, primary text, headline |
| **Goal** | Prospecting: get people who have never heard of the brand to visit the serum page |
| **Problem** | The ad was drafted with a chatbot. CTR was below the account average and the compliance reviewer pushed back on two claims |
| **References added** | 1. Brand voice guide, used as **brand rules**. 2. Product fact sheet ([facts.txt](facts.txt)), used as **source of truth** |
| **Output format chosen** | Image creative fix sheet |
| **Industry playbook** | Health and wellness, DTC |

## What the user asked

> Unslop this Meta ad. Our voice guide and the product fact sheet are attached. Don't touch the design, just the words.

Unslop asked three things in one message: whether to use the two files and how (brand rules and source of truth), which output format (fix sheet), and confirmed the audience (problem-aware prospects; dull, tired-looking skin).

## What Unslop found

| Where | Original | UNSLOP · why it matters |
|---|---|---|
| Overlay subhead | "Clinically proven to transform dull skin in just 7 days!" | **U · risk.** No clinical trial in the fact sheet, and the brand's own data says 4 weeks, not 7 days. Proof-level claims need substantiation (FTC Act section 5; Competition Act in Canada) |
| Overlay badge | "#1 Dermatologist-Recommended Serum" | **U · risk.** No survey of dermatologists exists. Unsupported ranking claim |
| Overlay headline | "Unlock Your Most Radiant Skin Ever ✨" | **S** · stock template; scores 1 of 4 on "ultra-specific" (4 U's) |
| CTA button | "Learn More" | **S** · generic CTA; an outcome verb works better for a product page |
| Primary text | "In today's fast-paced world, your skin deserves the very best." | **N** · throat-clearing opener spends the 125 visible characters on nothing |
| Primary text | "It's not just skincare — it's self-care." | **L** · "not X, it's Y" template |
| Primary text | "Join thousands of happy customers" | **S** · vague social proof when the real number (2,316 reviews) is available |
| Headline | "Elevate Your Glow: The Ultimate Vitamin C Serum" | **P** · 47 characters, Meta shows about 40; **L** · "Topic: Subtitle" pattern; **U** · "ultimate" |

![Unslop fix sheet for the Mossgrove ad: element, original, fixed text, reason and character counts for overlay headline, subhead, badge, CTA, headline and primary text.](unslop-report-fix-sheet.png)

## The fixed ad

| Element | Fixed text | Characters |
|---|---|---|
| Overlay headline | Brighter-looking skin in 4 weeks | 32 (was 36) |
| Overlay subhead | 15% vitamin C + ferulic. Fragrance-free. | 40 (was 56) |
| Overlay badge | 4.7★ from 2,316 reviews | 23 (was 34) |
| CTA button | Shop the serum | 14 (was 10) |
| Headline | 15% Vitamin C Serum, $38 | 24 (was 47) |
| Primary text | Dull skin by 3pm? Our 15% vitamin C serum with ferulic acid is fragrance-free and made to wear under SPF every morning. In our 4-week study of 112 adults, 81% said their skin looked brighter.* One 30 ml bottle lasts about 8 weeks. $38, with free returns for 60 days. *Self-assessed, 2025. | 288; the hook fits in the first 125 |

Full files: [before.txt](before.txt) · [after.txt](after.txt) · [facts.txt](facts.txt)

## Why the fix works

- **Awareness level.** Prospects are problem-aware (Schwartz), so the copy opens on the problem in the customer's words ("Dull skin by 3pm?"), then the mechanism (15% vitamin C with ferulic acid), then proof and offer.
- **Specific beats superlative.** Every claim climbs the specificity ladder to the highest rung the fact sheet supports: concentration, review count, study size, price, refund terms.
- **Honest proof.** The 81% figure is a self-assessed consumer study, so it carries its disclosure. "Clinically proven" and "#1" are gone because nothing supports them.
- **Text-only creative fix.** Each overlay line is the same length or shorter, so the designer can drop it into the same box. Unslop did not suggest new images, colours or layouts.
- **Platform fit.** The headline fits Meta's roughly 40 visible characters; the CTA is a clear outcome.

## Reproduce it

```bash
python3 ../../skills/unslop-growth-marketing/scripts/slop_scan.py before.txt --channel meta-ad \
  --compare after.txt --facts facts.txt
```

## Questions about this example

**Can Unslop fix the text on an ad image without changing the design?**
Yes. It reads the text from the image, fixes only the overlay text, headline, copy and CTA, and keeps each line within the length of the original box.

**Why was "clinically proven" removed?**
The fact sheet has a consumer perception study, not a clinical trial. Claims like "clinically proven" need evidence to match, so Unslop replaced it with what the brand can show.

**Did Unslop invent the 81% statistic?**
No. It comes from the fact sheet the user marked as the source of truth. The scanner's compare step confirms no number in the fix is missing from the original or the fact sheet.
