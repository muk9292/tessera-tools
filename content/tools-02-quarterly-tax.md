---
path: tools/quarterly-tax-estimator
type: tool
h1: Quarterly tax estimator for self-employed (2026)
nav_title: Quarterly tax
title: Quarterly Tax Calculator for Self-Employed (2026 IRS figures) — Tessera Tools
description: Estimate your 2026 federal tax as a sole proprietor, 1099 contractor or single-member LLC, split across the four Form 1040-ES dates, with the safe-harbour test. Free, no signup.
date: 2026-12-18
updated: 2026-12-18
reading: 8 min
order: 2
kicker: 2026 federal figures
card_title: Quarterly tax estimator
card_desc: Self-employment tax, the 2026 brackets and the safe-harbour test, split across the four payment dates.
card_more: Estimate
og_sub: Self-employment tax + 2026 brackets + safe harbour
faq:
  - q: How much should a self-employed person pay in quarterly taxes?
    a: Estimate the tax on your whole year's profit, subtract what has already been withheld or paid, and divide the rest into four installments. A single filer with $60,000 of 2026 profit owes roughly $12,000 in federal tax, about $3,000 a quarter.
  - q: When are quarterly taxes due in 2026?
    a: 15 April 2026, 15 June 2026, 15 September 2026 and 15 January 2027. The periods are not equal quarters — the second covers only April and May, and the fourth covers September to December.
  - q: Do I have to pay quarterly if I am a new freelancer?
    a: You generally must once you expect to owe $1,000 or more for the year after withholding and credits. In your first year the 100% prior-year safe harbour is often not available, so the 90% of current-year tax test applies.
  - q: What is the safe harbour rule?
    a: You avoid the underpayment penalty if your payments plus withholding reach 90% of this year's tax, or 100% of last year's tax (110% if last year's adjusted gross income was over $150,000). Pay against the smaller of those two.
  - q: Does the estimator include state tax?
    a: Only as a flat percentage you enter. Real state rules have brackets, credits and local taxes, so treat that field as a rough set-aside rather than a filing figure.
  - q: Why is my self-employment tax more than 15.3% of my profit?
    a: It is 15.3% of 92.35% of net profit, which is about 14.1% of profit, and above $200,000 of net earnings a further 0.9% Additional Medicare Tax applies. The figure shown here follows that order.
---

> Answer: estimate the federal tax on the whole year's profit, subtract what you have already paid, and divide by four. For a single filer with $60,000 of 2026 net profit that is about $12,037 for the year, or $3,009 per Form 1040-ES installment.

{{calc:tax}}

## Who has to pay quarterly

The IRS treats income tax as pay-as-you-go. When nobody withholds for you, you pay in installments. For the 2026 tax year you have to make estimated payments if both of these are true:

- you expect to owe **$1,000 or more** after subtracting withholding and refundable credits, and
- your withholding and credits cover less than **90% of this year's tax** or **100% of last year's** (110% if last year's AGI was above $150,000, or $75,000 married filing separately).

In practice that means almost every profitable sole proprietor without a paycheck, and most single-member LLCs, pay quarterly. If you also have a W-2 job, you can raise withholding on Form W-4 instead — withholding is treated as paid evenly through the year, which is simpler than four transfers.

## The 2026 due dates

| Installment | Income period | Due |
| --- | --- | --- |
| 1st | 1 January – 31 March 2026 | 15 April 2026 |
| 2nd | 1 April – 31 May 2026 | 15 June 2026 |
| 3rd | 1 June – 31 August 2026 | 15 September 2026 |
| 4th | 1 September – 31 December 2026 | 15 January 2027 |

The periods are deliberately uneven, which is why "quarterly" is misleading. A weekend or holiday moves the date to the next business day; the IRS publishes the current schedule with <a href="https://www.irs.gov/forms-pubs/about-form-1040-es" rel="nofollow noopener" target="_blank">Form 1040-ES</a>.

## How the estimate is built

The calculator follows the order of Schedule SE and Form 1040 rather than applying a flat percentage:

1. **Self-employment tax.** 92.35% of net profit is taxed at 15.3% — 12.4% Social Security up to the 2026 wage base of $184,500, plus 2.9% Medicare on all of it, plus 0.9% Additional Medicare above $200,000 ($250,000 joint). Below $400 of net earnings there is no SE tax.
2. **Half of SE tax is deducted** from income before income tax is worked out.
3. **Standard deduction** for 2026: $16,100 single, $32,200 joint, $24,150 head of household.
4. **Qualified business income deduction**: up to 20% of qualified profit, applied here in its simplified form.
5. **Income tax** from the 2026 rate tables, added to the SE tax and any state percentage you entered.

With $60,000 of net profit and single status:

| Line | Amount |
| --- | --- |
| Net profit | $60,000 |
| Net earnings for SE tax (× 92.35%) | $55,410 |
| Social Security 12.4% | $6,871 |
| Medicare 2.9% | $1,607 |
| Self-employment tax | $8,478 |
| Half of SE tax | −$4,239 |
| Adjusted gross income | $55,761 |
| Standard deduction | −$16,100 |
| QBI deduction | −$7,932 |
| Taxable income | $31,729 |
| Federal income tax | $3,559 |
| **Total federal tax** | **$12,037** |
| Per installment | $3,009 |
| Effective rate on profit | 20.1% |

## The safe harbour, and why it matters more than the estimate

The estimate tells you what you will owe. The safe harbour tells you the least you can pay without a penalty. Enter last year's total tax and the calculator shows both, because they answer different questions:

- **90% of this year's tax** protects you if this year is bigger than last year.
- **100% of last year's tax** (110% above the AGI threshold) protects you if this year is smaller and you would rather keep the cash until April.

Paying the smaller of the two is enough to avoid the underpayment penalty, even if the final bill in April is larger. The penalty is interest-like and calculated per day, so a late installment costs more the longer it stands.

## What to do with the number

**Set aside as you get paid.** Divide the annual estimate by your expected revenue and take that percentage out of every invoice into a separate account. At $60,000 of profit and, say, $80,000 of revenue, $12,037 is about 15% of each payment — plus state tax. Most freelancers use 25–30% to leave room for a good year.

**Pay from the account, not from your current account.** The IRS accepts <a href="https://www.irs.gov/payments" rel="nofollow noopener" target="_blank">Direct Pay, EFTPS and card payments</a>. Direct Pay from a bank account is free; cards carry a fee.

**Pay even if you are late.** The penalty keeps accruing until the payment lands; sending something now stops the clock on that portion.

**Recalculate after a big month.** The estimator is only as good as the profit figure. If a quarter comes in 40% above plan, re-run it — the annualised income installment method exists precisely for uneven years.

## What this estimator leaves out

Credits (child tax credit, education, energy), itemised deductions, retirement contributions, the self-employed health insurance deduction, capital gains rates, the net investment income tax, prior-year overpayments applied forward, and every state rule beyond a flat percentage. Each one moves the real number. Treat the result as the right order of magnitude and confirm it on Form 1040-ES worksheets or with a tax professional.

[[cta:books]]

## Sources

- <a href="https://www.irs.gov/pub/irs-drop/rp-25-32.pdf" rel="nofollow noopener" target="_blank">IRS Rev. Proc. 2025-32</a> — 2026 rate tables and standard deduction
- <a href="https://www.ssa.gov/news/en/cola/factsheets/2026.html" rel="nofollow noopener" target="_blank">SSA — 2026 COLA fact sheet</a> — wage base $184,500
- <a href="https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes" rel="nofollow noopener" target="_blank">IRS — self-employment tax</a>
- <a href="https://www.irs.gov/forms-pubs/about-form-1040-es" rel="nofollow noopener" target="_blank">IRS — Form 1040-ES</a>
