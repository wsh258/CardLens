# Data and calculation guide

Rates were reviewed on 14 December 2026. [Machine-readable catalog](../data/cards.json) · [Offer terms](../data/offers.json) · [Live comparison](https://cardlens.wshdym.ccwu.cc/#compare)

The directory covers 16 editions across 12 product families. Fourteen editions can be priced in at least one scenario. Wirex One and Startale International need transaction-specific information. A pricing record alone cannot confirm whether applications are open.

For each edition we match the issuer, market, balance currency and plan before choosing terms. We use the latest effective official schedule for each fee and the current rewards rules for each eligible category. We keep future changes separate until their effective date. We use the product price table for individual fee components when a general guide combines them. For example, Infini's personal price table separates the FX markup from the cross-border charge. Plasma's total already includes Visa's fee. We never add either charge twice.

| Product and edition | What the calculator can establish | Issuer evidence |
|---|---|---|
| Jupiter Card, Rain and DCS | Non-USD FX is 1% and 1.8% respectively. The base 2% reward has a $100 monthly cap per Global ID. DCS converts USDT at a floating rate, while USDC credits at par. | [Fees](https://docs.jup.ag/user-docs/global/spend/fees-and-limits) · [Rewards](https://docs.jup.ag/user-docs/global/spend/rewards-and-referrals) · [Balance](https://docs.jup.ag/user-docs/global/spend/jupiter-card) |
| Krak Card, EEA and UK Starter | EUR and GBP settlement. The issuer FX fee and the card network's conversion rate are separate concepts. | [Krak Card FAQ](https://support.kraken.com/ca/articles/kraken-card-faqs) |
| Ethena Pay, Standard | USD spending, eligible reward tiers and a separate token promotion. Foreign settlement requires a quote. | [Pricing](https://pay.ethena.fi/pricing) · [FAQ](https://pay.ethena.fi/faq) |
| Cashi, New card | The new card earns 3% on the first eligible direct monthly charge per supported service. The activation credit is separate. | [Fees](https://help.cashi.com/en/articles/14524303-cashi-card-fees-limits) · [Rewards](https://help.cashi.com/en/articles/15653216-how-3-2-1-cashi-cashback-works) · [First card](https://help.cashi.com/en/articles/17578851-how-the-5-card-activation-fee-works) |
| Pulsar, USD and EUR | Separate settlement variants. Region-specific first-party examples warrant checking the current in-app quote. | [Vietnam](https://pulsar.money/en/blog/best-virtual-dollar-card-vietnam) · [Turkey](https://pulsar.money/en/blog/stablecoin-card-turkey) |
| Bybit EU Card, Tier 1 | EUR settlement with a 0.5% non-EUR markup. Non-VIP estimates use the 1% base reward after the August transition. First-month subscription promos are excluded. | [EU schedule](https://www.bybit.eu/en-EU/help-center/article/Fees-and-Spending-Limits-Bybit-Card) · [Rewards change](https://announcements.bybit.eu/en-EU/article/bybit-card-cashback-update-one-flat-rate-uncapped-and-accessible-to-everyone--bltefa8c5e2fb32d17b/) |
| KAST, Standard | A user can select a plan, estimate incremental cashback and allocate the annual fee. A range for FX is insufficient for an exact ranking. | [Fees and conditions](https://concierge.kast.xyz/hc/en-us/articles/9850062738703-What-Are-the-Fees-and-Conditions-for-KAST-Cards-and-Accounts) |
| Plasma One, Standard | Non-USD FX totals 2%. Standard earns 1% up to $500 spent per month and 0.1% above it. Activation requires $10. Only the regional fee option costs $10. | [Fee terms](https://www.plasma.org/legal/fees) · [Standard](https://www.plasma.org/help/en/articles/15506168-how-does-standard-work) |
| Infini Lite and Pro | Non-USD FX is 3% and 1% respectively. Both have zero cross-border fees. Standard earns 1.5% on eligible purchases. Direct ChatGPT or Claude billing is supported on Lite, with 30% AI rewards capped at $10 per month. | [Personal card table](https://www.infini.money/en/personal/cards) · [Pricing](https://www.infini.money/en/pricing?type=personal) |
| Wirex One, EEA | The spending account, payment currency and merchant location determine which charges apply. | [Card limits and fees](https://wirexone.freshdesk.com/support/solutions/articles/76000088413-card-limits-and-fees) · [Terms](https://www.wirexapp.com/legal/one/terms/index.html?hide_support=true) |
| Startale Card, International | FX and cross-border charges have separate 1.5% ceilings. Neither is a fixed rate. | [Terms](https://app.startale.com/terms/card-international) |
| Solid Card, Core · Wirex | Cash mode with a dollar balance. Non-USD FX is 1.5%. Core earns 3% on the first $500 of eligible monthly spend and 1% after that. From 26 December 2026 UTC, at most $500 of each purchase earns rewards. | [Card fees](https://support.solid.xyz/articles/card-fees-limits) · [Cashback](https://support.solid.xyz/articles/how-cashback-works-and-how-to-spend-it) |
| KAST PENGU | No independently verified schedule. A query explains the gap. It is excluded from the 16 editions. | [KAST help center](https://concierge.kast.xyz/) |

## Card images

The [image credits](../web/cards/credits.json) map each sourced card front to the publisher, product page, original file and SHA-256 checksum. The card directory uses the same artwork across the two editions of each of Jupiter, Krak and Pulsar. Infini Lite and Pro have distinct fronts. Artwork illustrates a product, and issuer batches and markets can vary. Card images, logos and trademarks remain with their respective owners and are outside the code license. Fee calculations use only official sources.

## What the estimate means

For each selected edition, convert the purchase from merchant currency to reporting currency using the dated USD cross rate. Use the merchant and card settlement currencies to decide whether FX applies. Apply a user-supplied all-in rate only to one edition and replace the published rate with it. Never sum the two.

1. Add purchase fees, FX, modeled fixed charges, funding, conversion, network charges and the allocated membership share to the reference cost. With an existing balance, previously paid funding charges are out of scope.
2. Optionally include activation costs. Subtract eligible cashback and a separately selected welcome credit. Remove opening costs and restore the welcome credit to show repeat cost. Rewards are conditional on eligibility, MCC, cap usage and credit type.
3. Divide net cost by the merchant amount to get the effective rate. Divide the difference from the reference by that reference to get percentage loss. Rank the full-precision Decimal results in ascending order. Equal results share a rank. Display precision can hide a small difference.
4. Leave incomplete rows unranked. Unknown terms have JSON null values at the API boundary. Fee reviews older than 45 days are excluded. The FX cache marks observations older than five days stale. Network quotes and FX-sensitive results can then require confirmation.

[Frankfurter](https://api.frankfurter.dev/v1/latest?base=USD&symbols=CNY,EUR,HKD,GBP,SGD,JPY,MXN,PHP) supplies daily fiat reference observations. A background refresh runs on demand, normally at most once an hour. Every result retains a source date, including a packaged fallback. Issuer settlement, weekends, the price of acquiring a balance, ATM withdrawals and dynamic currency conversion can change the final charge. USDC and USDT routes use an already acquired USD equivalent supplied by the user. No live token market is quoted.

For subscription rewards the direct-billing option models the first monthly payment that a participating ChatGPT or Claude merchant collects directly. Enter AI rewards already earned that month separately from prior monthly spending. The estimate applies one reward rate per payment and excludes one-time promos. Infini Pro cannot process this scenario. Base rewards use the eligible transaction value before fees. Values of tokens and credits can change between settlement and redemption.

## Evidence quality

The source monitor records the count and digest of visible fee-like numbers across all official catalog source URLs. It cannot establish the context of a number or read some scripted pages. It flags a change for a human. It never promotes scraped values, advances a review date or certifies eligibility. The independent community stream uses a historical fiat reference for the UTC purchase day, retains the day only and shows at most 100 approved observations. Reported observations never replace official schedules.
