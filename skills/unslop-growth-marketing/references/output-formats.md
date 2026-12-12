# Output formats

Always ask the user which format they want (SKILL.md Step 2). Offer only the
options that fit the asset. Every format includes: score before and after,
risk flags, the fixed asset, and any `[ADD PROOF]` items.

## Menu by asset

| Asset | Options to offer |
|---|---|
| Ad copy (Meta, TikTok, Google, LinkedIn) | Audit + fixed; fixed only; side-by-side table; CSV for bulk upload (fields + character counts); variants (1, 3, 5) |
| Image creative | Overlay text fix sheet (element, position, original, fixed, characters); side-by-side table; CSV for the design team |
| Landing page | Audit + fixed copy by section; side-by-side table; fixed HTML (same tags, text changed); Markdown brief for the web team |
| Email | Audit + fixed; fixed only (subject, preheader, body, CTA); fixed HTML; side-by-side |
| Push / SMS | Fixed only; side-by-side; JSON or CSV developer handoff with title, body, deep link placeholder, character and segment counts |
| Dashboard | Audit with fixed titles, labels and insight text; side-by-side; Markdown notes for the BI owner |
| Excel / Google Sheets | Fixed file in the same format with a "Changes" sheet; side-by-side table; issue list by cell |
| Slide deck | Fixed .pptx (same slides, text changed) with a change log; title-by-title rewrite table; speaker notes |
| Any | Audit report only (no rewrite) |

If the user wants a file and you cannot create files in this environment,
deliver the content in chat in the same structure and say so.

## Templates

### Audit + fixed version (default)

```
## Unslop report: <asset name>
Slop Score: <before> → <after> (<band before> → <band after>) · Risk flags: <n> → <n>
Industry: <playbook> · Audience: <one line> · Awareness: <level> · Framework used: <name>

### What was wrong (top findings)
| # | Where | Original | Issue (UNSLOP · rule or framework) | Fix |
|---|---|---|---|---|
| 1 | Headline | "Unlock your potential" | S · Stock template (4 U's: not specific) | "Your Monday report, built by 7am" |

### Fixed version
<the complete fixed asset, ready to use>

### Before you publish
- [ADD PROOF: ...]
- <compliance or legal review notes>
```

Show at most 10 findings in the table; summarise the rest by category
("plus 14 single stock words, all fixed").

### Side-by-side

| Element | Original | Fixed | Why (UNSLOP · framework) | Chars |
|---|---|---|---|---|

### Image creative fix sheet

| Element | Position | Original text | Fixed text | Chars (orig → new) | Note |
|---|---|---|---|---|---|
| Headline | Top centre | "Unlock Amazing Savings Today!" | "20% off all sneakers" | 29 → 20 | Fits same box |
| CTA button | Bottom right | "Learn More" | "Shop the sale" | 10 → 13 | Outcome verb |

Followed by: "Text fixes only. The image, layout and design are unchanged."

### Developer handoff (JSON)

```json
{
  "asset": "push_campaign_black_friday",
  "items": [
    {"id": "push_1", "title": "Sneakers 20% Off", "title_chars": 16,
     "body": "Ends Sunday at midnight. Your size is still in stock.", "body_chars": 53,
     "deep_link": "[ADD: deep link]", "notes": "Title case title, no end punctuation (Apple HIG)"}
  ],
  "slop_score": {"before": 82, "after": 6}
}
```

### Spreadsheet changes sheet

| Sheet | Cell | Original | Fixed | Reason |
|---|---|---|---|---|

## Writing the report

- Plain language. Short sentences. The user is busy.
- Lead with the score and the fixed asset; details after.
- Name the framework behind each important fix, in a few words.
- Never say the original "was written by AI". Say "reads as AI-generated"
  or "has AI-style patterns".
- When the original is already clean, say so in the first line.
