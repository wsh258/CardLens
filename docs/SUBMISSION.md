# Merry Shipmas 2026 · CardLens

**CardLens — AI-Powered Crypto Card Comparison**

Know the real cost of every swipe.

**One line**

CardLens ranks the cards you already hold for a specific purchase, with a dated FX reference and an explanation of each fee.

[Try the product](https://cardlens.wshdym.ccwu.cc/) · [Ask the advisor](https://cardlens.wshdym.ccwu.cc/#advisor) · [Repository](https://github.com/wsh258/CardLens) · [Official peer review](https://app.merryshipmas.com/ms/feedback/test/cardlens-ec0f76) · [Architecture](../README.md#how-an-answer-is-built) · [Screenshots](screenshots/)

## Project story

A traveler in Tokyo has three cards, a price in yen and balances in different currencies. Comparing advertised percentages misses details that matter at checkout. A reward may depend on the merchant, a conversion quote may already include a markup, or a card may settle in euros while another edition settles in dollars.

CardLens combines reviewed issuer terms, deterministic cost calculations, an opt-in stream for anonymized spending reports and an AI advisor. A user can ask a question in English or Chinese and inspect the same calculation in the browser. Each result links back to a dated reference and the issuer. The calculator separates one-time incentives from repeat savings. When a fee cannot be established, the user sees what information is missing.

The first version serves travelers, subscription buyers and people comparing cards they already hold. Its seven presets cover travel, daily purchases, subscriptions, shopping and games. The site neither moves money nor makes claims about approval or merchant acceptance.

## What the testers changed

The first tester waited for a quote and wanted to see why a card won. I included the quote in the initial page and put the FX rate and settlement currency next to the price. A second tester checked the yen calculation but had to leave the preview and found rewards confusing. I enabled the event preview, labeled the shared rewards setting and listed excluded costs on each ranked card. [Browser checks](VALIDATION.md#production-checks-on-16-december) cover both reward states and four screen widths.

## Evidence and disclosures

| Item | Evidence as of 19 December | Remaining check |
|---|---|---|
| Website | Public HTTPS accepted by the event. [Release notes](CHANGELOG.md) and [test report](VALIDATION.md). | On 19 December the public comparison returned all three quotes, the catalog listed 34 editions and the 64.28 s video downloaded successfully. Keep the site live through judging. |
| Fetch.ai main challenge | Signed Chat Protocol endpoint, [Agentverse](https://agentverse.ai/agents/details/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j/profile), [ASI:One](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) and [three timed builder checks](VALIDATION.md#asione-live-checks) with two fixes. | On 19 December the public profile was active, the direct link showed the example and the counter was configured. Confirm sponsor review and keep evidence of live use. |
| Shelled AI | [Generated code](https://github.com/wsh258/CardLens/commit/2385e0daaa705e605422218c805f498db1b697ec) and [live feature](SAVINGS.md). The event displayed **Proof verified** after the private receipt was saved. | The checkbox, code link and all three private answers persisted on 19 December. Keep the notes private. |
| Luxor Agent Cloud | A bounded [sandbox adapter](../scripts/source_audit.py) packages the same extraction logic used on the server. | On 19 December the workspace still showed a zero balance and the [event offer](https://luxor.ai/events/merry-shipmas) had ended. Require verified free credits and an actual sandbox run before claiming use. |
| Peer progress | The event counted 2/2 reviews given, 2/2 received and 1/1 changes linked. V1 and v3 addressed two reviews. | V4 implements the reviewer’s suggestion with three sample prefixes in the [comparison](https://cardlens.wshdym.ccwu.cc/#compare/454924). This is optional. |
| Prior work, AI and rights | New project created during the event. AI assistance covered research, code, copy and test authoring. Qwen runs on the origin during use. The official [Fetch starter](https://github.com/nerdconf/shipmas-starter/tree/main/fetch-agent) informed the protocol integration. MIT applies to original project code. | Keep third-party attributions and disclosures current if the project changes. |

The [submission panel](https://app.merryshipmas.com/ms/build?panel=submit&project=cardlens-ec0f76&view=lock) records the entry as **Submitted for judging** on 16 December at 08:03 UTC. Before the v4 release on 19 December the public and judging links both pointed to v3. The judges follow the latest eligible release. The [updated deadline](https://www.merryshipmas.com/rules) is **21 December 2026 at 07:59 UTC**. Challenge proof and verified outside usage are evaluated separately.

## Online submission route

NERDCONF confirmed in writing that the existing in-app receipt is sufficient for judging and that the Online entry is recorded. The receipt and correspondence are retained privately.

The [event challenge brief](https://app.merryshipmas.com/ms/build?project=cardlens-ec0f76&panel=challenge) calls for a verified Agentverse address, an ASI:One link and one short request, a real task in under 20 seconds, the anonymous user counter and the peer feedback gate. The earlier proof panel also mentioned three trials, feedback and a change. The current brief does not specify a trial count. Keep the [guided trial](https://cardlens.wshdym.ccwu.cc/#trial) available and collect voluntary feedback.

The [Fetch.ai Hackpack](https://www.fetch.ai/events/hackathons/merry-shipmas-2026-a-christmas-hackathon-by-nerdconf-x-fetch-ai/hackpack) and [guide](https://docs.google.com/document/d/1FVEkc9NBQde2-4w55zIlTqDg0-zdnoH046MsSNyUeIc/edit) list four city agents. The organizer confirmed that Online teams submit only through the Merry Shipmas app. For the Fetch track, supply the public Agentverse profile and live ASI:One link in the [sponsor proof section](https://app.merryshipmas.com/ms/submit). Include the video or shared conversation in the project description.

The guide lists shared chats in both the required fields and an optional section. The recording and public conversation are available separately below.

## Fetch.ai demonstration

[Play the chaptered demo](https://cardlens.wshdym.ccwu.cc/#demo) · [Download the 3:28 MP4](https://cardlens.wshdym.ccwu.cc/assets/fetch-demo.mp4) · [Read the shared ASI:One conversation](https://asi1.ai/shared-chat/64375665-9f77-4a32-b60b-40d682ce7333)

The recording starts with one real ASI:One chat. The English narration and on-screen summaries explain the five requests. The website segment uses the v4 release candidate with the same purchase. A builder recorded these examples with competition telemetry disabled. The five requests are a reproducible demonstration, excluded from outside-user counts.

| Playback | What to check |
|---|---|
| 0:08 | A pre-funded purchase of 12,000 JPY, dated 18 December. The three estimates are $74.67, $75.05 and $75.79. |
| 0:37 | Public prefix 454924 returns KAST and ether.fi. It cannot uniquely identify a card. |
| 1:03 | Direct monthly subscription with unused rewards. Infini Lite and Bybit EU return estimates. The unsupported Pro version is excluded. |
| 1:31 | Compare KAST Premium and Standard at $500 per month after allocating the annual fee. |
| 1:56 | With no amount or currency, the agent explains applicable terms and asks for the missing details. |
| 2:21 | Reproduce the Tokyo example, change the current card and try the new public prefixes. |

[English captions](../web/fetch-en.vtt) · [Chinese subtitles](../web/fetch-zh.vtt) · [Earlier website-only demo](https://cardlens.wshdym.ccwu.cc/demo.mp4?v=20261216-4)

The English narration uses Piper and the [LJ Speech voice](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD). The chat panel uses timestamped captures of the actual interface. The side panel, titles and subtitles are editorial additions.

## Submission and outstanding proof

- [x] Online registration, solo project, track selection, public repository and working HTTPS link.
- [x] V1 and v3 linked to qualifying reviews. The v3 draft and official tester task were saved.
- [x] Saved the address-based Agentverse profile URL and a description of the feedback change to the draft.
- [x] Give two qualifying reviews on the organizer’s board and verify the counter.
- [ ] Verify the identity, demonstrations and usage evidence for each retained challenge. Reassess incomplete add-ons before the cutoff. A sponsor code or local simulation cannot stand in for a completed integration.
- [x] Test the example on 14 December via [ASI:One](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j). Use **Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.**
- [x] Verify the Shelled receipt for the [deployed selector](https://github.com/wsh258/CardLens/commit/ad4024b9d3fc0245d64993bc7d4c06816f1054f7).
- [x] Record the [3:28 demonstration](https://cardlens.wshdym.ccwu.cc/#demo) and keep the raw capture private.
- [x] Share the [same ASI:One conversation](https://asi1.ai/shared-chat/64375665-9f77-4a32-b60b-40d682ce7333). A logged-out viewer could read all five questions and five replies.
- [ ] Document voluntary feedback from genuine outside users separately from these builder tests.
- [x] Confirm the Online route with the organizer. No city-agent submission is needed.
- [x] Confirm the event submission and the current version for judges. Keep the dashboard receipt private.
- [x] Receive written confirmation that the in-app receipt is sufficient for judging.

## Next steps after the event

Prioritize fresh issuer schedules with versioned diffs, then obtain region-specific examples and use approved observations to quantify gaps between the reference and a settled charge. Measure the rate of incomplete answers before expanding the card list.
