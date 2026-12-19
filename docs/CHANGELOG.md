# Release history

## 19 December 2026 UTC · v4

The event published v4 at 16:29 UTC with the original tester’s suggestion attached. Both the [public entry](https://app.merryshipmas.com/try/cardlens-ec0f76) and the final judging link now use this release.

A reviewer wanted to try the lookup without finding a card number first. Three buttons below the search field now cover a [shared prefix](https://cardlens.wshdym.ccwu.cc/#compare/454924), a [debit example](https://cardlens.wshdym.ccwu.cc/#compare/442601) and a [prepaid example](https://cardlens.wshdym.ccwu.cc/#compare/493724). Results match from the start of a prefix. Switching examples clears conflicting filters while preserving the rate tab and the cards selected for comparison.

The [video player](https://cardlens.wshdym.ccwu.cc/#demo) contains a recorded five-question ASI:One session and a web calculation. It includes six chapter buttons, two subtitle tracks and the [shared chat](https://asi1.ai/shared-chat/64375665-9f77-4a32-b60b-40d682ce7333). Copy the first question below the video and open ASI:One directly. The same panel links to the Agentverse profile.

## 16 December 2026 · Fee visibility

The directory now opens with all three groups of sheet costs and net gains. Each card opens with the sheet expanded. The calculator shows the current currency’s estimates beside the relevant card and keeps ranges for conditional prices. [See the mobile view](screenshots/rates-zh.png). The web and agent advisors now explain the available sheet figures when a final quote depends on the account. Gate’s AI card image comes from the [issuer announcement](https://www.gate.com/zh/announcements/article/102688).

## 16 December 2026 · v3 · Tester preview and reward settings

A tester had to open a new tab, found the reward setting unclear when moving to Calculator and wanted excluded charges next to each price. The public page now allows the official tester to embed it. Home and Calculator show the same reward state. Each ranked row lists exclusions for the selected funding and opening assumptions. [See the browser checks](VALIDATION.md#production-checks-on-16-december).

The [prefix trial](https://cardlens.wshdym.ccwu.cc/#trial/bin) links back to the same two matches in Compare cards. City names no longer override an explicit purchase currency in the tested advisor request.

## 15 December 2026 · v2 · Expanded directory

Mapped 31 spreadsheet rows to a directory of 34 editions with 31 [credited images](../web/cards/credits.json). Search by public card prefix, filter by currency group and review [PayFun examples](screenshots/payfun.png). The directory keeps sheet estimates separate from the issuer terms used for calculations.

## 14 December 2026 · Live agent and comparison

- [Fixed two issues from live ASI:One testing](https://github.com/wsh258/CardLens/commit/a49d0ec10d2b3e93b8e76ef8d967ede068206cc6). The routing mention no longer causes a false privacy warning. Explicit English and Chinese requests now apply rewards and respect exclusions. The three timed examples are documented in the [validation report](VALIDATION.md#asione-live-checks).
- [Added the current-card comparison](https://github.com/wsh258/CardLens/commit/ad4024b9d3fc0245d64993bc7d4c06816f1054f7). Choose an existing card to see what switching would save on the same purchase. Ties keep the current card and unknown prices stay out of the comparison. Dates on issuer terms and automatic page scans are displayed separately.
- Added a [guided agent trial](https://cardlens.wshdym.ccwu.cc/#trial). The user chooses an example, sends it in ASI:One and may leave a private observation. CardLens does not read their conversation.

## 14 December 2026 · Card artwork and updated schedules

- Added 13 attributed card fronts for the 16 editions. Each product page links to its image source. The site serves the images from its own origin.
- Updated the [pricing rules](DATA.md). Infini Lite, Infini Pro and Solid Core now join eligible purchases automatically. KAST and Ethena display the published range or approximation until the customer supplies an exact FX quote.
- Added direct monthly ChatGPT and Claude billing, monthly reward limits, regional issuance choices and a dated change to Solid Core cashback. The advisor and calculator use the same terms.
- Extended the scheduled fee monitor to include all listed issuer sources, with separate tests for issuer conditions and image integrity.

## v1 · 13 December 2026

[Live comparison](https://cardlens.wshdym.ccwu.cc/) · [Official tester link](https://app.merryshipmas.com/ms/feedback/test/cardlens-ec0f76) · [Change set](https://github.com/wsh258/CardLens/commit/f6d80f4)

A qualifying peer reported a long initial loading screen and uncertainty about why some charges looked free. The reviewer needed to distinguish FX assumptions from costs outside the purchase. The following changes shipped with the note linked in Merry Shipmas.

| Before | After | Verification |
|---|---|---|
| The browser loaded the catalog and then requested a quote. It could also wait on the FX provider. | The initial document includes a calculated quote and catalog. Daily references refresh in the background with the date visible. | The browser test rejects startup requests to either API for the default route. An API test reconstructs the embedded quote and checks every field. |
| Users saw the FX amount without its settlement context. | Each ranked row identifies the relevant currency and applied rate or same-currency status. The heading explains net cost, tied ranks and the ATM exclusion. | The Bybit EU example displays its 0.5% markup at all four tested widths. |
| The breakdown displayed some excluded fees as zeros. | The breakdown distinguishes funds already available, a card already held and rewards excluded from this estimate. | Assertions cover the labels at 320, 390, 820 and 1440 pixels. |

The public site was moved behind Cloudflare. The comparison and agent workloads run on the same remote ARM machine. The model now warms up independently of the web server.

The event credited one incoming review and one linked change at this checkpoint. One uncorroborated observation referred to a card outside the catalog and was excluded from the evidence. A peer note is not evidence of a qualifying outside user. No invented usage or synthetic community reports were published.

## Initial build · 13 December 2026

- [Decimal fees, catalog and reference FX](https://github.com/wsh258/CardLens/commit/0f9ee8f)
- [Advisor and moderation](https://github.com/wsh258/CardLens/commit/f4e94b7)
- [Fetch Chat Protocol handler](https://github.com/wsh258/CardLens/commit/d648395)
- [Bilingual interface and browser regressions](https://github.com/wsh258/CardLens/commit/cf472e7)
