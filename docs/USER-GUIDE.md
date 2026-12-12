# Unslop user guide

This guide uses simple words. You do not need to code.

## What Unslop does

Unslop checks your marketing work for "AI slop": words and habits that make
writing sound generic, like a robot wrote it. It shows you each problem, then
gives you a fixed version.

It works on:

- Ads (Meta, Instagram, TikTok, Google, LinkedIn)
- Ad images and banners (it fixes the words on them, not the picture)
- Landing pages
- Emails
- Push notifications and text messages (SMS)
- Dashboards
- Excel files and Google Sheets
- Slide decks

## Before you start

You need:

1. A Claude account (Free, Pro, Max, Team or Enterprise).
2. The Unslop skill installed (next section).

## Step 1. Install Unslop

### If you use Claude in a browser, the desktop app or the phone app

1. Download this file: **[unslop-growth-marketing.zip](https://github.com/sproutsfyi/unslop-growth-marketing/releases/latest/download/unslop-growth-marketing.zip)**. Do not unzip it.
2. Open Claude. Go to **Settings**, then **Capabilities**.
3. Turn on **Code execution and file creation**.
4. Click **Plugins** in the left sidebar (or go to claude.ai/plugins).
5. Click **Add**, then **Upload plugin**.
6. Pick the zip file you downloaded.

Done. You will see Unslop under **Your plugins**.

If you see **Customize** instead of **Plugins**: go to **Customize**, then
**Skills**, click **+**, then **Create skill**, then **Upload a skill**, and
pick the zip.

If you are on a Team or Enterprise plan and you can't upload, ask your Claude
admin to allow skills.

### If you use Claude Code

Type these two lines in Claude Code:

```text
/plugin marketplace add sproutsfyi/unslop-growth-marketing
/plugin install unslop-growth-marketing@sprouts
```

## Step 2. Give Claude your work

Start a new chat. Then do one of these:

- **Paste** your copy into the chat.
- **Attach** a file: a picture of your ad, a PDF, Word, Excel, PowerPoint,
  CSV, or HTML file.
- **Paste a link** to a web page, Google Doc, Sheet or Slides.

Add one short sentence that says what it is. For example:

> Unslop this Instagram ad.

> Check this email for AI slop.

> Fix the insights in this weekly report.

## Step 3. Answer a few quick questions

Unslop asks a few questions first, all in one message. You can answer in a
few words.

**1. Do you want to add reference files?** (optional)
You can add up to 3 files or links that help, like:
- your brand guidelines or tone of voice
- ads or emails that worked well before
- a product fact sheet with real numbers

If you add any, Unslop asks how to use each one:
- **Brand rules**: follow them exactly
- **Style examples**: sound like these, but don't copy them
- **Source of truth**: real facts and numbers it may use
- **Examples to avoid**: don't sound like these
- **Compliance rules**: legal or platform rules to follow

**2. How do you want the result?** (always asked)
For example:
- A report plus the fixed version
- Only the fixed version, ready to paste
- A side-by-side table (old, problem, fix)
- A file, like your original Excel or PowerPoint
- A file for developers (JSON or CSV)

It may also ask how many versions you want, like 1, 3 or 5 headlines.

**3. Who is it for?** (only if it isn't clear)
Your industry, who the audience is, and what you want them to do.

Not sure? Just say "you choose". Unslop picks sensible defaults and tells you.

## Step 4. Read your results

You get:

- **A Slop Score from 0 to 100.** Lower is better.
  - 0 to 15: Clean
  - 16 to 35: Light slop
  - 36 to 60: Noticeable slop
  - 61 to 100: Heavy slop
- **Risk flags.** Problems that could hurt trust or break a rule, like a claim
  with no proof, a fake-looking review, a missing unsubscribe link, or a
  spreadsheet total that doesn't add up. Always fix these.
- **The list of problems**, with where each one is (for example "line 3",
  "cell C7", "slide 4", or "text at the top of the image").
- **The fixed version**, in the format you chose.
- **[ADD PROOF] notes** where a claim needs a source only you have.

The score shows how much your work *sounds* like unedited AI. It does not
prove who wrote it.

## Using links

If Unslop can't open your link, it tells you what access to give:

- **View**: so it can read the file and give you a fixed copy. This is
  usually all it needs.
- **Comment**: if you want fixes left as comments.
- **Edit**: only if you want it to change the file for you.

In Google Docs, Sheets or Slides: click **Share**, then under **General
access** choose **Anyone with the link**, and set it to **Viewer**. Or use
**File > Download** and upload the file instead.

Unslop never asks for your password.

## Ad images

When you upload an ad image, Unslop reads the words on it and fixes only:

- the big text on the image (overlay text)
- the headline and ad copy
- the button text (CTA)

It does **not** change the picture, layout, colours or fonts. Each new line
is about the same length as the old one, so your designer can swap it in.

## Tips for the best results

- Add a fact sheet. Unslop never makes up numbers, so real facts make the fix
  stronger.
- Add your brand guide if you have one.
- Say who the customer is in one line.
- Ask for 3 or 5 versions of headlines and test them.

## Privacy

- Unslop has no server, no account and no tracking. It stores nothing.
- Its checker runs on your computer (Claude Code) or in your chat's private
  sandbox (Claude apps). It does not connect to the internet.
- Your files go only to Claude, under your own Claude settings.

## Problems and fixes

| What you see | What to do |
|---|---|
| "This file is password-protected" | Remove the password, save, and upload again |
| "Old Office format" | Open the file and Save As .xlsx, .docx or .pptx |
| "This file is too large" | Send only the pages, tabs or slides you need |
| "The link did not open" | Give View access, or download and upload the file |
| It can't read your image | Upload a clearer, larger picture |
| Unslop doesn't start | Check that **Code execution and file creation** is on, and say "use the Unslop skill" |
| Your language isn't English | It still works; the word lists are English, so it relies more on judgement and tells you so |

Questions or ideas: [open an issue](https://github.com/sproutsfyi/unslop-growth-marketing/issues).
