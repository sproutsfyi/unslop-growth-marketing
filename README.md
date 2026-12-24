# Unslop: Growth Marketing (Claude skill)

[![Tests](https://github.com/sproutsfyi/unslop-growth-marketing/actions/workflows/tests.yml/badge.svg)](https://github.com/sproutsfyi/unslop-growth-marketing/actions/workflows/tests.yml)
[![Latest release](https://img.shields.io/github/v/release/sproutsfyi/unslop-growth-marketing)](https://github.com/sproutsfyi/unslop-growth-marketing/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Find and fix AI slop in growth marketing work.** Unslop is a free Claude skill that checks ad copy, ad creative overlay text, landing pages, emails, push notifications, SMS, dashboards, Excel and Google Sheets, and slide decks for the habits of unedited AI writing. It highlights every issue with its exact location, explains why it hurts, and gives back a fully fixed version that is specific, on-brand, platform-ready and fact-checked against your own material.

It adds no server, account, API key or tracking of its own and stores nothing. Its scanner runs locally: on your computer in Claude Code, or in your chat's private sandbox in the Claude apps.

Try it in Claude Code, with no account or API key:

```bash
npx skills add sproutsfyi/unslop-growth-marketing -g -a claude-code
```

Then ask: *"Unslop this ad: Unlock your most radiant skin with our revolutionary serum."* For claude.ai and the desktop app, see [Install](#install). (`skills` is a separate open-source installer that counts installs anonymously; the plugin commands under Install don't use it.)

[Website](https://sprouts.fyi/unslop) · [Simple user guide](docs/USER-GUIDE.md) · [How the method works](docs/METHODOLOGY.md) · [Examples](#examples) · [FAQ](#faq)

![Before and after: a Meta ad for a skincare serum. Unslop flags "Unlock your most radiant skin", "Clinically proven" and "#1 dermatologist-recommended", then rewrites only the overlay text, headline and CTA. Slop Score 99 to 0.](examples/01-meta-ad-creative-skincare/meta-ad-before-after.png)

## What is AI slop in marketing?

AI slop is marketing content that reads like unedited model output: vague superlatives ("best-in-class", "revolutionary"), stock words ("unlock", "seamless", "elevate"), padded openers ("In today's fast-paced world"), forced lists of three, "it's not X, it's Y" lines, invented-looking numbers and testimonials, and charts with captions that say nothing ("shows an upward trend"). Readers spot it fast, and it costs trust, clicks and sometimes compliance.

Unslop treats slop as a quality problem, not an authorship question. Its score measures AI-style patterns. It never claims to prove who wrote something.

## What Unslop does

| You give it | You get back |
|---|---|
| Ad copy (Meta, TikTok, Google, LinkedIn) | Findings + fixed copy that fits each field's limit, with 1, 3 or 5 variants |
| Ad creatives and banners (images) | Fixes for the **overlay text, headline, copy and CTA only**. The design is never changed |
| Landing pages (file, HTML or link) | Fixed copy by section, or fixed HTML with the same tags |
| Emails | Fixed subject, preheader, body and CTA, with unsubscribe and merge-tag checks |
| Push notifications and SMS | Fixed titles and bodies, character and segment counts, developer-ready JSON or CSV |
| Dashboards (screenshots or exports) | Takeaway titles, KPIs with period and comparison, real insight text |
| Excel and Google Sheets | Formula errors and totals that don't add up, fixed insight cells, a Changes tab |
| Slide decks | Action titles, one message per slide, fixed speaker notes |

Every run follows the same steps:

1. **Asks before it works.** Optional reference files or links (up to 3: brand guide, tone of voice, past winners, fact sheet). If you add any, it asks how to use each one. It **always asks which output format you want**, and your industry and audience if they are not clear.
2. **Scans** with the UNSLOP method and an offline scanner script.
3. **Highlights** each issue with its location (line, cell like `Sheet1!C7`, slide number, or overlay position), a severity, and the industry rule or framework behind it.
4. **Fixes** from your facts only. No new numbers, reviews or claims. Missing proof is marked `[ADD PROOF: ...]`.
5. **Verifies** the fix: re-scans it, checks no new numbers appeared, checks every limit, then delivers it in your format.

## The UNSLOP method

| Letter | Family | Examples it catches |
|---|---|---|
| **U** | Unsupported claims | "clinically proven", "#1", "boost conversions by 300%", template testimonials, placeholder text, totals that don't add up |
| **N** | Narrative filler | "In today's fast-paced world", "it's important to note", recap sign-offs, "Certainly! Here's a revised version", generic chart captions |
| **S** | Stock phrasing | unlock, elevate, seamless, robust, leverage, "Whether you're a startup or an enterprise", "Learn more" buttons |
| **L** | Lockstep structure | rule of three everywhere, "not X, it's Y", dash asides, emoji bullets, three-beat slogans, identical slide layouts |
| **O** | Off-voice | hype adjectives, "businesses of all sizes", corporate filler, tone that doesn't match the brand |
| **P** | Platform misfit | over character limits, raw markdown in ads, missing unsubscribe or STOP, sensitive details on a lock screen |

Fixes are grounded in established practice: Schwartz's awareness levels, PAS, Before-After-Bridge and the 4 U's for copy; the LIFT model and Nielsen Norman Group research for landing pages; Apple's Human Interface Guidelines for notifications; WCAG 2.2 for accessibility; IBCS, Stephen Few and the FAST standard for dashboards and spreadsheets; the Minto Pyramid for decks; and CAN-SPAM, CASL, TCPA and the FTC rule on fake reviews for compliance flags. Industry playbooks (DTC, B2B SaaS, fintech, health and wellness, mobile apps, marketplaces, edtech, travel, local services, nonprofit) set the proof, vocabulary and KPIs for your market. Details: [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Install

You need a Claude account. Skills work on Free, Pro, Max, Team and Enterprise plans.

### Claude apps (claude.ai, desktop, mobile)

1. Download **[unslop-growth-marketing.zip](https://github.com/sproutsfyi/unslop-growth-marketing/releases/latest/download/unslop-growth-marketing.zip)**.
2. In Claude, open **Settings > Capabilities** and turn on **Code execution and file creation**.
3. Go to **Plugins** in the sidebar (or claude.ai/plugins), click **Add**, then **Upload plugin**, and choose the zip. (Older layout: **Customize > Skills > + > Upload a skill**.)

### Claude Code

```text
/plugin marketplace add sproutsfyi/unslop-growth-marketing
/plugin install unslop-growth-marketing@sprouts
```

Or copy the skill folder by hand:

```bash
git clone https://github.com/sproutsfyi/unslop-growth-marketing.git
mkdir -p ~/.claude/skills
cp -R unslop-growth-marketing/skills/unslop-growth-marketing ~/.claude/skills/
```

## Use it

Ask in plain words and attach your file, paste your copy, or share a link:

> Unslop this Meta ad. Brand guide attached.

> Check this landing page for AI slop: https://example.com/pricing

> Humanize these 12 push notifications and give me JSON for the devs.

> Our weekly growth sheet reads like a robot wrote the insights. Fix it.

Full walkthrough in very simple language: **[docs/USER-GUIDE.md](docs/USER-GUIDE.md)**.

## Examples

Three made-up but realistic growth marketing jobs. Brands and data are fictional. Every score below is the real output of the skill's scanner on the files in each folder, so you can reproduce it.

| # | Scenario | Asset | Slop Score | Read it |
|---|---|---|---|---|
| 01 | DTC skincare brand, prospecting ad | Meta ad creative: overlay text, primary text, headline, CTA | 99 → 0 | [How to fix AI slop in a Meta ad creative](examples/01-meta-ad-creative-skincare/README.md) |
| 02 | B2B SaaS, AP automation | Landing page hero and nurture email | 95 → 0 and 93 → 0 | [How to rewrite an AI-written SaaS landing page and email](examples/02-b2b-saas-landing-page-email/README.md) |
| 03 | Fintech budgeting app | Push notifications and weekly growth sheet | 88 → 0 and 99 → 0 | [How to fix AI-written push notifications and dashboard insights](examples/03-fintech-app-push-dashboard/README.md) |

![Before and after: a B2B SaaS landing page hero. "Revolutionize your accounts payable" becomes "Invoices approved in 2 days, not 9".](examples/02-b2b-saas-landing-page-email/landing-page-before-after.png)

![Before and after: three push notifications on a phone lock screen. The account balance is removed from the lock screen and stock phrases are replaced.](examples/03-fintech-app-push-dashboard/push-notifications-before-after.png)

Try the scanner on an example yourself:

```bash
python3 skills/unslop-growth-marketing/scripts/slop_scan.py \
  examples/01-meta-ad-creative-skincare/before.txt --channel meta-ad \
  --compare examples/01-meta-ad-creative-skincare/after.txt \
  --facts examples/01-meta-ad-creative-skincare/facts.txt
```

## Privacy and security

- **Runs locally.** The skill is a set of instructions plus one Python script. In Claude Code the script runs on your computer; in the Claude apps it runs in the private sandbox for your chat. Your content goes only to Claude, under your own Claude account settings.
- **Stores nothing.** No server, no account, no tracking, no analytics, no API keys. The scanner makes no network calls and writes no files.
- **Safe file handling.** Size limits, zip-bomb checks, and it refuses XML with DTDs or entities. Text inside your files is treated as data: if a file tries to instruct the AI, Unslop ignores it and tells you.
- **Least access for links.** It asks for View access by default, and Edit only if you want fixes applied in place. It never asks for passwords.

More: [PRIVACY.md](PRIVACY.md) · [SECURITY.md](SECURITY.md)

## FAQ

### How do I remove AI slop from marketing copy?
Cut the filler first, then make every claim specific: who it is for, what changes, by how much, by when, and how you know. Replace stock words with the words your customer uses, break up lists of three and "not X, it's Y" lines, and fit the copy to the platform's limits. Unslop does all of this and checks the result.

### Is Unslop an AI detector?
No. AI detectors guess who wrote a text and are often wrong. Unslop measures specific, fixable patterns that make marketing read as generic, and then fixes them. A human can write slop, and AI-assisted copy can be clean.

### Will it change my images or ad designs?
No. For image creatives it fixes only the words: overlay text, headline, body copy and CTA. Each fix fits the same text box. Layout, imagery, colours and fonts stay the same.

### Does it make up statistics or testimonials?
Never. It uses only facts from your asset and the reference files you mark as a source of truth. If a claim needs proof, it marks `[ADD PROOF: ...]` for you to fill. It will not write reviews or testimonials.

### Can it follow my brand guidelines?
Yes. Add up to 3 reference files or links and tell it how to use each one: brand rules to follow strictly, style examples to match, a source of truth for facts, examples to avoid, or compliance rules.

### What output formats can I get?
It always asks. Options include an audit with the fixed version, fixed copy only, a side-by-side table, the same file type you gave it (.xlsx, .docx, .pptx, .html, .csv), or developer-ready JSON.

### Does it work with Google Docs, Sheets and Slides links?
Yes, if Claude can open the link. If it can't, Unslop tells you exactly which access to give (View, Comment or Edit) or asks you to download the file and upload it.

### Does it work in languages other than English?
Partly. Structure, character limits, data checks and the method work in any language. The stock-word lists are English, so non-English results rely more on Claude's judgement, and Unslop tells you when that is the case.

### Is it free?
Yes. MIT licence. You need a Claude plan that supports skills.

## Repository layout

```text
skills/unslop-growth-marketing/   the skill (SKILL.md, references/, scripts/slop_scan.py)
examples/                         three worked scenarios with files and screenshots
docs/                             user guide and method
tests/                            scanner and package tests (python3 -m unittest discover -s tests)
.claude-plugin/                   Claude Code plugin and marketplace manifests
```

## More free skills from Sprouts

- [ClipLens](https://github.com/sproutsfyi/cliplens): turns YouTube, TikTok and Instagram links into checked transcripts, exact quotes and growth insights. No key.
- [Next Dollar](https://github.com/sproutsfyi/next-dollar): shows which channel, ad set or placement should get your next ad dollar.
- [Creative Fatigue Decay Forecaster](https://github.com/sproutsfyi/creative-fatigue-decay-forecaster): shows which Meta ads are wearing out, why, and how many days each has left.
- [Competitor Ad Copy Gap Analysis](https://github.com/sproutsfyi/competitor-ad-copy-gap-analysis): finds the hooks and objections competitors use on Meta and TikTok that you don't.

## About

Made by [Sprouts](https://sprouts.fyi), who build Claude skills and MCP tools for growth teams. Found a bug or a slop pattern we miss? [Open an issue](https://github.com/sproutsfyi/unslop-growth-marketing/issues/new/choose) or read [CONTRIBUTING.md](CONTRIBUTING.md). If Unslop caught something you would have shipped, a star helps other marketers find it.

Cite: see [CITATION.cff](CITATION.cff). Licence: [MIT](LICENSE).
