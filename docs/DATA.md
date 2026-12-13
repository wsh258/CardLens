# Data and calculation guide

Rates were reviewed on 13 December 2026. [Machine-readable catalog](../data/cards.json) · [Offer terms](../data/offers.json) · [Live comparison](https://cardlens.wshdym.ccwu.cc/#compare)

The directory records 16 editions across 12 product families. Eight families have enough published terms to model at least one situation. Five editions have partial or conflicting evidence. Application availability is unconfirmed across the catalog. A dated price page alone cannot establish that a new applicant can obtain a card.

| Product and edition | What the calculator can establish | Issuer evidence |
|---|---|---|
| Jupiter Card, Rain and DCS | Two USD settlement schedules, selected by issuer. For a funded non-USD purchase the modeled FX percentages are 1 and 1.8 respectively. | [Jupiter support, Card section](https://support.jup.ag/) |
| Krak Card, EEA and UK Starter | EUR and GBP settlement. The issuer FX fee and the card network's conversion rate are separate concepts. | [Krak Card FAQ](https://support.kraken.com/ca/articles/kraken-card-faqs) |
| Ethena Pay, Standard | USD spending, eligible reward tiers and a separate token promotion. Foreign settlement requires a quote. | [Pricing](https://pay.ethena.fi/pricing) · [FAQ](https://pay.ethena.fi/faq) |
| Cashi, New card | Activation spending credit is separate from recurring conditional cash back. | [Fees](https://help.cashi.com/en/articles/14524303-cashi-card-fees-limits) · [Rewards](https://help.cashi.com/en/articles/15653216-how-3-2-1-cashi-cashback-works) · [First card](https://help.cashi.com/en/articles/17578851-how-the-5-card-activation-fee-works) |
| Pulsar, USD and EUR | Separate settlement variants. Region-specific first-party examples warrant checking the current in-app quote. | [Vietnam](https://pulsar.money/en/blog/best-virtual-dollar-card-vietnam) · [Turkey](https://pulsar.money/en/blog/stablecoin-card-turkey) |
| Bybit EU Card, Tier 1 | EUR settlement and the published non-EUR markup. Regional scope matters. | [EU schedule](https://www.bybit.eu/en-EU/help-center/article/Fees-and-Spending-Limits-Bybit-Card) |
| KAST, Standard | A user can select a plan, estimate incremental cashback and allocate the annual fee. A range for FX is insufficient for an exact ranking. | [Fees and conditions](https://concierge.kast.xyz/hc/en-us/articles/9850062738703-What-Are-the-Fees-and-Conditions-for-KAST-Cards-and-Accounts) |
| Plasma One, Standard | Funded USD balance and applicable non-USD charge. | [Fee terms](https://www.plasma.org/legal/fees) |
| Infini Lite and Pro | Product and help pages conflict. Per-edition confirmation is required. | [Pricing](https://www.infini.money/en/pricing?type=personal) · [Card management](https://help.infini.money/en/articles/17340045-select-create-and-manage-cards) |
| Wirex One, EEA | Partial evidence, excluded from rankings. | [Terms](https://www.wirexapp.com/legal/one/terms/index.html?hide_support=true) |
| Startale Card, International | Missing an applicable full purchase schedule. | [Terms](https://app.startale.com/terms/card-international) |
| Solid Card, Core | Insufficient settlement and purchase data. | [Product site](https://www.solid.xyz/) |
| KAST PENGU | No independently verified schedule. A query explains the gap. It is excluded from the 16 editions. | [KAST help center](https://concierge.kast.xyz/) |

## What the estimate means

For each selected edition, convert the purchase from merchant currency to reporting currency using the dated USD cross rate. Use the merchant and card settlement currencies to decide whether FX applies. Apply a user-supplied all-in rate only to one edition and replace the published rate with it. Never sum the two.

1. Add purchase fees, FX, modeled fixed charges, funding, conversion, network charges and the allocated membership share to the reference cost. With an existing balance, previously paid funding charges are out of scope.
2. Optionally include activation costs. Subtract eligible cashback and a separately selected welcome credit. Remove opening costs and restore the welcome credit to show repeat cost. Rewards are conditional on eligibility, MCC, cap usage and credit type.
3. Divide net cost by the merchant amount to get the effective rate. Divide the difference from the reference by that reference to get percentage loss. Rank the full-precision Decimal results in ascending order. Equal results share a rank. Display precision can hide a small difference.
4. Leave incomplete rows unranked. Unknown terms have JSON null values at the API boundary. Fee reviews older than 45 days are excluded. The FX cache marks observations older than five days stale. Network quotes and FX-sensitive results can then require confirmation.

[Frankfurter](https://api.frankfurter.dev/v1/latest?base=USD&symbols=CNY,EUR,HKD,GBP,SGD,JPY,MXN,PHP) supplies daily fiat reference observations. A background refresh runs on demand, normally at most once an hour. Every result retains a source date, including a packaged fallback. Issuer settlement, weekends, the price of acquiring a balance, ATM withdrawals and dynamic currency conversion can change the final charge. USDC and USDT routes use an already acquired USD equivalent supplied by the user. No live token market is quoted.

## Evidence quality

The source monitor records the count and digest of visible fee-like numbers on one reviewed URL per family. It cannot establish the context of a number or read some scripted pages. It flags a change for a human. It never promotes scraped values, advances a review date or certifies eligibility. The independent community stream uses a historical fiat reference for the UTC purchase day, retains the day only and shows at most 100 approved observations. Reported observations never replace official schedules.
