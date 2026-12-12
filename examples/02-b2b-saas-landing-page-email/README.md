# How to rewrite an AI-written B2B SaaS landing page and nurture email

**Short answer:** replace the category buzzwords with the one outcome your buyer can check, show how the product gets there in one sentence, and back it with sourced proof. For a fictional AP automation company, Unslop took the landing page hero from **Slop Score 95 to 0** and the nurture email from **93 to 0**, removing seven risk flags in the email (chatbot residue, raw markdown, a merge tag with no fallback and no unsubscribe).

*Fictional company and data. Scores are real scanner output on the files in this folder.*

![Before and after of the Ledgerkite landing page hero. Before: "Revolutionize Your Accounts Payable With AI-Powered Automation", "the ultimate end-to-end solution", emoji bullets, "Get Started", "Trusted by thousands". After: "Invoices approved in 2 days, not 9", how it works in one sentence, three concrete bullets, "Book a 20-minute demo", sourced proof.](landing-page-before-after.png)

## The scenario

| | |
|---|---|
| **Company** | Ledgerkite (fictional), accounts payable automation for mid-market finance teams |
| **Assets** | Demo-request landing page (HTML) and the first email in a nurture sequence |
| **Goal** | More demo bookings from controllers and AP managers on NetSuite, Sage Intacct or QuickBooks Online |
| **Problem** | Paid search traffic bounced; sales said the page "sounds like every other AI tool" |
| **References added** | 1. A past email that converted well, used as a **style example**. 2. A customer data summary ([facts.txt](facts.txt)), used as **source of truth** |
| **Output format chosen** | Side-by-side table plus fixed HTML (same tags) and fixed email text |
| **Industry playbook** | B2B SaaS |

## What Unslop found on the landing page

| Where | Original | UNSLOP · framework |
|---|---|---|
| H1 | "Revolutionize Your Accounts Payable With AI-Powered Automation" | **S** stock verb and "AI-powered" label · LIFT: no value proposition |
| Subhead | "the ultimate end-to-end solution that empowers finance teams of all sizes to streamline workflows, unlock efficiency, and drive growth" | **U** "ultimate" · **O** generic audience, corporate filler · **S** four stock words in one sentence |
| Subhead | "Say goodbye to manual processes forever." | **S** template |
| Bullets | "⚡ Lightning-fast invoice processing", "🔒 Enterprise-grade security" | **L** emoji bullets · **U** unproven labels |
| CTA | "Get Started" | **S** generic CTA · LIFT: unclear next step |
| Proof | "Trusted by thousands of businesses worldwide." | **S** vague proof when real numbers exist |
| Title tag and meta description | 61 and 163 characters | **P** over the roughly 60 and 155 characters search results show |

## The fixed hero

- **H1:** Invoices approved in 2 days, not 9
- **Subhead:** Ledgerkite reads invoices straight from your AP inbox, matches them to purchase orders and receipts, and sends approvals to the right person in Slack. Built for finance teams on NetSuite, Sage Intacct or QuickBooks Online.
- **Bullets:** 2- and 3-way PO matching on every invoice · Approvals in Slack, with a full audit trail · SOC 2 Type II audited
- **CTA:** Book a 20-minute demo
- **Proof:** Used by 340 finance teams. Median time from invoice to approval fell from 9.2 to 2.1 days in 2025.* (*Ledgerkite customer data, January to December 2025.)

Full files: [before.html](before.html) · [after.html](after.html)

**LIFT check:** value proposition (the 2-versus-9-day outcome), relevance (names the ERPs the buyer already runs), clarity (how it works in one sentence), anxiety (SOC 2 Type II, sourced proof), distraction (one CTA), urgency (none faked).

## The nurture email

![Before and after of the Ledgerkite nurture email. Before highlights: "Unlock the Future", "In today's ever-evolving financial landscape", raw **bold** markdown, "Click here", "I hope this helps! Let me know if you have any questions." After: a specific subject line, a named sender, one CTA, unsubscribe and postal address.](nurture-email-before-after.png)

| Risk flag in the original | Fix |
|---|---|
| "I hope this helps! Let me know if you have any questions." (chatbot residue) | Removed; signed by a named person |
| `**Key benefits:**` and three more markdown lines that show as raw asterisks in email | Rewritten as plain sentences |
| `{{first_name}}` with no fallback | `{{first_name\|there}}` |
| No unsubscribe or postal address | Unsubscribe link, reason for receiving, and postal address (CAN-SPAM, CASL) |

New subject line: **"Your invoices wait 9 days. Ours wait 2."** Preheader: "How 340 finance teams cut approval time last year, and what it takes to set up."

Full files: [email-before.txt](email-before.txt) · [email-after.txt](email-after.txt)

## Why the fix works

- **Jobs to Be Done.** The buyer's job is "get invoices approved without chasing people," so the headline is the time to approval, not "automation."
- **Specificity ladder.** Who (finance teams on three named ERPs), what (approval time), how much (9.2 to 2.1 days), how (inbox capture, PO matching, Slack approvals), proof (customer data, labelled).
- **Message match.** The email subject, the landing page H1 and the proof line make the same promise.
- **Style example, not copy.** The past winning email set the tone: first person, short paragraphs, one concrete offer ("bring a real invoice"). No lines were reused.

## Reproduce it

```bash
S=../../skills/unslop-growth-marketing/scripts/slop_scan.py
python3 $S before.html --channel landing-page --compare after.html --facts facts.txt
python3 $S email-before.txt --channel email --compare email-after.txt --facts facts.txt
```

## Questions about this example

**How do I make a SaaS landing page sound less like AI?**
Lead with one measurable outcome your buyer cares about, explain how the product delivers it in one plain sentence, name the tools and people it is for, and show sourced proof. Remove category words like "revolutionize", "end-to-end" and "seamless".

**Why does markdown in an email count as a risk?**
Most email tools send plain text or their own HTML. Asterisks and pound signs from a chatbot show up as raw symbols in the inbox and signal pasted AI output.

**What legal lines does a marketing email need?**
In the US, CAN-SPAM requires a working unsubscribe and a postal address. In Canada, CASL also requires consent and clear sender identification. Unslop flags missing lines; your legal team confirms the details.
