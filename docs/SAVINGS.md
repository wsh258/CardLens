# Compare the cost of switching cards

[Open the live three-card example](https://cardlens.wshdym.ccwu.cc/?amount=12000&currency=JPY&source=USD&scene=japan&cards=jupiter%2Cbybit%2Cplasma)

1. Leave the existing balance and rewards settings unchanged. Under **Your current card**, select Plasma One.
2. Check the estimated saving against the first ranked card. Both costs use the same dated FX reference.
3. Pick the least expensive card. A tie keeps your current card. Sorting the table preserves your choice.
4. Reset the calculator to include all cards and select KAST without an FX quote. The notice explains why a precise difference is unavailable.

![Savings selector on the public CardLens site](screenshots/savings.png)

## Implementation and reproduction

The [Shelled Cloud source import](https://github.com/wsh258/CardLens/commit/2385e0daaa705e605422218c805f498db1b697ec) contains the original module and reproduces the five examples checked in the interactive preview. The module compares integer amounts at a common decimal scale. The [live application](../web/main.js) feeds it the unrounded amounts used to rank each card. The displayed difference follows the selected funding currency. Credits can produce a negative net amount, so the integrated module also accepts signed decimals.

Run `node --test tests/savings.test.mjs` with Node.js 22 or later. No npm dependencies are required. The [browser checks](../scripts/e2e.py) also exercise changing cards, ties, unavailable costs and reordering at four widths.

| Scenario | Expected result |
|---|---|
| A costs 81.40, B costs 80.95 | Switching from A to B saves 0.45 |
| B is currently selected | Keep B, zero saving |
| C has no exact cost | No numeric estimate |
| Two cards cost 1.0 and 1.00 | Keep the current card |
| Costs are 11.008 and 11 | Saving of 0.008 |
| A credit reduces the alternative to −0.05 | Saving of 0.05 against zero |
| Two amounts differ in the eleventh decimal place | Preserve the difference before formatting |
