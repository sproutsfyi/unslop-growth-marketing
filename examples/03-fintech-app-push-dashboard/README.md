# How to fix AI-written push notifications and dashboard insights (fintech app example)

**Short answer:** make every notification useful at a glance and safe to show on a lock screen, and make every dashboard insight say what moved, by how much, against what, and what to do next. For a fictional budgeting app, Unslop took three re-engagement pushes from **Slop Score 88 to 0** and the weekly growth sheet from **99 to 0**, and caught a total that was off by 1,000 installs.

*Fictional app and data. Scores are real scanner output on the files in this folder.*

![Before and after of three push notifications on a phone lock screen. Before: "Unlock Your Financial Freedom!", "Pocketwren: We Miss You!", and an alert showing a checking balance of $212.40. After: "Your December Budget Is Ready", "3 Subscriptions Renew This Week", and "Low Balance Alert" with no amount shown.](push-notifications-before-after.png)

## The scenario

| | |
|---|---|
| **App** | Pocketwren (fictional), a budgeting app in Canada and the US |
| **Assets** | Three re-engagement push notifications (CSV) and the growth team's weekly sheet (Excel, also used in Google Sheets) |
| **Goal** | Win back lapsed users; give leadership a weekly read they can act on |
| **Problem** | Push opt-outs rose after a campaign written with a chatbot; the weekly sheet's insights were generic and leadership stopped reading them |
| **References added** | The week's channel data ([facts.txt](facts.txt)), used as **source of truth** |
| **Output formats chosen** | Developer handoff JSON for the pushes; the same .xlsx with a Changes tab for the sheet |
| **Industry playbook** | Fintech, mobile app |

## Push notifications: what Unslop found

| Original | UNSLOP · rule |
|---|---|
| "🚀 Unlock Your Financial Freedom!" | **S** stock phrase · **L** emoji as a bullet · Apple HIG: give useful information, not slogans |
| "Don't miss out — take control of your finances today with Pocketwren's powerful, intuitive, and seamless budgeting tools! 💰✨" | **S** template and stock words · **L** rule of three, dash aside, emoji stack · **P** 124 characters, over the 120 safe length |
| "Pocketwren: We Miss You!" | Apple HIG: don't include the app name; the system already shows the icon |
| "Come back and elevate your money game!!" | **S** stock word · **L** double exclamation |
| "Your checking balance is $212.40." | **P** sensitive detail on a lock screen (Apple HIG: avoid personal or confidential information) |
| CTA "Learn more" | **S** generic action label |

## The fixed pushes

| Title | Body | Action |
|---|---|---|
| Your December Budget Is Ready | Rent, groceries and subscriptions are already sorted. See what's left to spend this month. | See my budget |
| `{{sub_count\|Your}}` Subscriptions Renew This Week | `{{sub_total\|Upcoming renewals}}` due this week. Review them before they charge. | Review renewals |
| Low Balance Alert | An account dropped below the limit you set. Tap to see which one and your next bills. | See account |

Developer handoff with character counts, token fallbacks, deep-link placeholders and a hidden-preview body: [push-handoff.json](push-handoff.json). Files: [push-before.csv](push-before.csv) · [push-after.csv](push-after.csv)

## Weekly growth sheet: what Unslop found

![Before and after of the Pocketwren weekly growth sheet. Before: the installs total shows 48,900 although the channel rows add up to 47,900, and insights read "shows an upward trend driven by various factors" and "remained stable". After: the total is 47,900 and each insight gives the number, the comparison and the next action.](growth-dashboard-before-after.png)

| Cell | Original | UNSLOP · rule |
|---|---|---|
| `Weekly Growth!B6` | Total installs 48,900 | **U · risk.** The channel rows add up to 47,900 |
| `Weekly Growth!F2` | "TikTok shows an upward trend driven by various factors." | **N** generic insight · IBCS "say": state the message |
| `Weekly Growth!F3` | "Meta performance remained stable." | **N** no number, no comparison |
| `Weekly Growth!F4` | "Significant increase in efficiency." | **N** "significant" with no figure |
| `Weekly Growth!F6` | "Key insights: overall performance was strong with room for improvement." | **N** three generic phrases in one cell |

**Fixed insights (from the sheet's own numbers):**

- TikTok: Spark Ads drove +21% WoW, but D7 is the lowest of any paid channel (19.8%). Test an onboarding push on day 2.
- Meta: CPI $1.60, the highest of the paid channels, with D7 at 22.9%. Hold budget and test new hooks.
- Apple Search Ads: CPI $1.30 and the highest D7 of any channel (24.1%). Raise the daily cap 15% and watch CPI.
- Total: Installs +12% WoW to 47,900. Blended D7 flat at 21.4% (21.6% last week). Blended paid CPI $1.36.

CPI is spend divided by installs, computed from the sheet. The day-2 test and the 15% cap are labelled as recommendations, not results. Files: [dashboard-before.xlsx](dashboard-before.xlsx) · [dashboard-after.xlsx](dashboard-after.xlsx) (see its Changes tab)

## Why the fix works

- **Apple Human Interface Guidelines for notifications:** concise and informative, no app name, no sensitive data, title-case titles without end punctuation, full sentences in the body.
- **Fogg Behavior Model:** each push gives a reason (motivation), one tap to the exact screen (ability) and arrives when it matters (prompt).
- **IBCS SUCCESS and Stephen Few:** every number has context; every insight states the message and the decision.
- **FAST standard:** totals must match their parts; changes are logged by cell instead of silently overwritten.

## Reproduce it

```bash
S=../../skills/unslop-growth-marketing/scripts/slop_scan.py
python3 $S push-before.csv --channel push --compare push-after.csv
python3 $S dashboard-before.xlsx --compare dashboard-after.xlsx --facts facts.txt
```

## Questions about this example

**How long should a push notification be?**
Keep titles to about 40 characters and bodies to about 120 so they read fully on iOS and Android lock screens. Put the point first.

**Should a push notification show an account balance?**
No. Lock screens are visible to anyone nearby. Apple's guidelines advise against sensitive, personal or confidential information in notifications.

**How do I write better dashboard insights?**
For each metric, say what changed, by how much, against what baseline or period, the likely reason, and the next action. Remove phrases like "shows an upward trend" or "remained stable" unless a number follows.

**Can Unslop check that spreadsheet totals add up?**
Yes. Its scanner checks "Total" rows against the rows above, flags formula errors such as #DIV/0! and #REF!, and finds columns that mix number formats.
