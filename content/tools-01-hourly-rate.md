---
path: tools/freelance-hourly-rate-calculator
type: tool
h1: Freelance hourly rate calculator
nav_title: Hourly rate
title: Freelance Hourly Rate Calculator (take-home, tax, billable hours) — Tessera Tools
description: Work out the hourly, day and week rate you need from the income you want to keep, your business costs, your tax rate and the hours you can actually bill. Free, no signup.
date: 2026-12-18
updated: 2026-12-18
reading: 7 min
order: 1
kicker: works in any currency
card_title: Hourly rate calculator
card_desc: Turn a take-home target, business costs and real billable hours into an hourly, day and week rate.
card_more: Calculate
og_sub: From the income you want to keep — not from 2,080 hours
side: <a href="#how">How the maths works</a>
faq:
  - q: How do I calculate my freelance hourly rate?
    a: Divide the income you want to take home plus your annual business expenses by one minus your tax rate, add a profit buffer, then divide by the hours you can bill in a year. At $60,000 take-home, $6,000 of expenses, 30% tax and 1,150 billable hours, that is about $82 an hour before the buffer and $90 with a 10% buffer.
  - q: How many billable hours should I assume?
    a: Most freelancers bill 55–70% of the hours they work; in the first year it is often 40–50%. If you are at a desk 40 hours a week and bill 25 of them, use 25. The field is the one that changes the answer most.
  - q: Is this rate the same as what I should charge?
    a: It is your floor and your target, not a market price. Compare it with two or three live briefs in your specialism. If the market is paying more, charge more; the calculator never caps your rate.
  - q: Should I include tax in the rate?
    a: Yes, but as a grossing-up step, not as a line on the invoice. The tool divides by (1 − tax rate) so that the money left after tax is the amount you wanted to keep.
  - q: What counts as business expenses here?
    a: Anything you pay to run the business that is not your own pay: software, insurance, hardware, accountant, coworking, bank and platform fees, travel between clients, marketing. Do not include your income tax — that is the tax field.
  - q: Does the calculator work outside the US?
    a: Yes. The tax field is a percentage you choose, so a UK sole trader can enter income tax plus Class 2 and 4 National Insurance as one figure, and the currency selector covers the display. Only the quarterly tax estimator is US-specific.
---

> Answer: divide the money you want to keep, plus your business costs, by one minus your tax rate, add a buffer, and divide by the hours you can actually bill. Everything else is detail.

{{calc:hourly}}

## What the result means

The large number is a **target rate**: the price per billable hour that produces your take-home after tax, after business costs, with the buffer you chose on top. Under it sit three numbers worth reading before you quote anyone.

**The break-even floor** is the same calculation with the buffer removed. Below that rate, the year does not work: you either earn less than you planned or you eat into savings to pay for software and insurance. Treat the floor as a hard limit, not a suggestion.

**The premium rate** is 1.25× the target. It is not greed — it is what you quote when the brief is urgent, the scope is vague, the client is slow to respond, or the work needs a skill few people have. Having a second number ready stops you from inventing a price under pressure.

**Revenue per month** is the sanity check most rate calculators skip. If it looks impossible for your market, the problem is not the arithmetic: it is that the income target, the costs or the billable hours are not compatible, and one of them has to move.

## How the maths works

The formula is short enough to check by hand:

```
revenue needed = (take-home + business expenses) ÷ (1 − tax rate)
rate           = revenue needed × (1 + buffer) ÷ billable hours in the year
```

With the defaults:

| Step | Figure |
| --- | --- |
| Take-home target | $60,000 |
| Business expenses | $6,000 |
| Tax and contributions | 30% |
| Revenue before buffer | $94,286 |
| Buffer | 10% → $103,714 |
| Billable hours | 25 × 46 = 1,150 |
| **Target rate** | **$90 / hour** |
| Break-even floor | $82 / hour |
| Day rate (8 h) | $722 |

Two things usually surprise people. First, the tax step is a division, not an addition: adding 30% to $66,000 gives $85,800, but 30% of $85,800 is $25,740, which leaves $60,060 before expenses — close, but the division is the correct direction and the difference grows with the rate. Second, the buffer is applied to revenue rather than to the rate, because a slow month costs you fixed costs whether or not you billed that month.

## Billable hours are the number people get wrong

A full-time freelancer is at a desk 40 hours a week and bills 20 to 28 of them. Proposals, invoices, bookkeeping, sales calls, learning, quoting and the gaps between projects are all unpaid work that your rate has to cover. That single field moves the answer more than any other; from 25 to 35 billable hours a week, the rate falls by roughly 30%.

If you do not know your real figure, guess low, then track your time for a month and come back. A rate built on 35 billable hours that turns out to be 22 is the most common way freelancers end up working full weeks and earning part-time money.

## Choosing the tax figure

For a US sole proprietor, the tax field should cover income tax plus self-employment tax — usually 25% to 35% of profit, more in high-tax states. For a UK sole trader, combine income tax with Class 2 and Class 4 National Insurance. In the EU, add social contributions. If you already know your effective rate from last year's return, use that number rather than a guess: it is the single input that most people underestimate.

The <a href="/tessera-tools/tools/quarterly-tax-estimator/">quarterly tax estimator</a> works out the US figure properly, including the deduction for half of self-employment tax and the 20% business income deduction.

## What this calculator leaves out

- **Sick days and parental leave.** They are inside the weeks-worked field, so set the weeks honestly.
- **Equipment replacement.** A laptop every three years belongs in expenses; so does the phone.
- **Bad debt.** If a client does not pay, the year's revenue drops but the bills remain. The buffer is what absorbs it.
- **Pension and health insurance.** In the US these are real business costs for a freelancer; add them to expenses or they come out of your take-home.
- **Currency risk.** If you bill in one currency and live in another, price in the currency you spend.

## Before you send the number

1. Compare the target rate with three live briefs in your specialism — job posts with budgets, competitor rate cards, past invoices.
2. Decide your floor and write it down. Under it, you decline or you change the scope.
3. Convert to a day rate and a project price before the client asks, so the number on the call is the number you planned.
4. Keep the arithmetic. When a client asks why it costs that much, the formula is the answer.

[[cta:rate-card]]

## Sources

- <a href="https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes" rel="nofollow noopener" target="_blank">IRS — self-employment tax</a>
- <a href="https://www.irs.gov/pub/irs-drop/rp-25-32.pdf" rel="nofollow noopener" target="_blank">IRS Rev. Proc. 2025-32 — 2026 brackets and standard deduction</a>
- <a href="https://www.ssa.gov/news/en/cola/factsheets/2026.html" rel="nofollow noopener" target="_blank">SSA — 2026 cost-of-living fact sheet</a>
