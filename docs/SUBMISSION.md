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

| Item | Evidence as of 16 December | Remaining check |
|---|---|---|
| Website | Public HTTPS accepted by the event. [Release notes](CHANGELOG.md) and [test report](VALIDATION.md). | Check once more before judging. |
| Fetch.ai main challenge | Signed Chat Protocol endpoint, [Agentverse](https://agentverse.ai/agents/details/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j/profile), [ASI:One](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) and [three timed builder checks](VALIDATION.md#asione-live-checks) with two fixes. | The event still asks for three tries with feedback and one change. Confirm a qualifying external user and record the full demonstration. |
| Shelled AI | [Generated code](https://github.com/wsh258/CardLens/commit/2385e0daaa705e605422218c805f498db1b697ec) and [live feature](SAVINGS.md). The event displayed **Proof verified** after the private receipt was saved. | Keep feedback private. Confirm the status at final submission. |
| Luxor Agent Cloud | A bounded [sandbox adapter](../scripts/source_audit.py) packages the same extraction logic used on the server. | Workspace showed zero balance. Support contacted. Require verified free credits and an actual sandbox run before claiming use. |
| Peer progress | Two qualifying reviews received. Linked the first note to v1 and the second to v3. The public tester task asks about the [sample prefix](https://cardlens.wshdym.ccwu.cc/#trial/bin). | The builder still needs to test two other projects and leave two qualifying reviews. |
| Prior work, AI and rights | New project created during the event. AI assistance covered research, code, copy and test authoring. Qwen runs on the origin during use. The official [Fetch starter](https://github.com/nerdconf/shipmas-starter/tree/main/fetch-agent) informed the protocol integration. MIT applies to original project code. | Owner to review all claims, third-party terms and declarations before final submission. |

The saved draft selects v3 for judging. It includes the repository, direct ASI:One link, sample question, developer test timings and both feedback changes. The event checklist shows 6/7, with 0/2 given, 2/2 received and 1/1 linked. The ordinary submission checklist and challenge-specific proof have separate requirements. No prize or partner eligibility is assumed.

## Online submission route

The [Merry Shipmas terms](https://www.merryshipmas.com/terms) require final submission through the event app and an emailed receipt. In [Weekly submission](https://app.merryshipmas.com/ms/build?panel=submit&project=cardlens-ec0f76&view=manifest), check the project answers and the version for judging. The [Fetch proof panel](https://app.merryshipmas.com/ms/build?panel=submit&project=cardlens-ec0f76&view=lock) currently shows the Agentverse profile awaiting review. The event still requests three ASI:One trials with feedback and a change. The [guided trial](https://cardlens.wshdym.ccwu.cc/#trial) lets testers open the actual agent and write a separate private note.

The [Fetch.ai Hackpack](https://www.fetch.ai/events/hackathons/merry-shipmas-2026-a-christmas-hackathon-by-nerdconf-x-fetch-ai/hackpack) calls for a designated submission agent. As of 14 December the [submission guide](https://docs.google.com/document/d/1FVEkc9NBQde2-4w55zIlTqDg0-zdnoH046MsSNyUeIc/edit) links to London, Bengaluru, San Francisco and New York. It gives no routing instruction for an Online entry. The organizer was emailed on 14 December. Keep the sponsor step open until the organizer confirms whether a second submission is required and provides the applicable link. Do not choose a city by proximity.

The guide marks the shared chat as required in the field table and also mentions it under optional bonus material. Prepare both the shared chat and the recording. Keep the actual evidence links in private submission records until approved for release.

## Recording script for the Fetch challenge

[Web walkthrough, 64.28 seconds, H.264 with English captions](https://cardlens.wshdym.ccwu.cc/demo.mp4?v=20261216-4)

The optional short-video field in the event dashboard accepts YouTube, Loom, Vimeo or X. The self-hosted walkthrough is linked in this repository. No external social post or third-party video upload has been made.

**Target length 3 minutes 30 seconds.** Record the live ASI:One interaction. The separate web walkthrough is a supporting clip. Replace any missing on-screen evidence with a real demonstration before submitting. Never show access keys or private feedback.

| Time | Screen action | English narration |
|---|---|---|
| 0:00–0:25 | Show the actual 12,000 JPY example in the app. | “Imagine you are paying a restaurant bill in Tokyo. The price is twelve thousand yen. You have three cards, each with a different fee schedule. You want to know how much each one will actually take from your balance.” |
| 0:25–0:55 | Open the verified CardLens profile in ASI:One. Keep the agent identity visible. | “I can ask CardLens directly in English or Chinese. I’ll name the edition where it matters, because different issuers can have different prices. Compare twelve thousand yen on Jupiter Rain, Bybit EU and Plasma One.” |
| 0:55–1:30 | Show the live answer, reference date, rates and ranking. Open one source. | “Here is the reference date and the net cost in dollars. This example assumes each balance is funded and rewards are off. The model helps interpret the question. CardLens then looks up the published terms and calculates everything using decimal arithmetic. The source links let me check those assumptions.” |
| 1:30–2:00 | In the web advisor, repeat the question. Open the calculation and a card breakdown. | “I can reproduce the same request on the website. This row tells me the settlement currency and the FX percentage. Here I can see the reference value and each added fee. Charges that were paid earlier are marked separately. ATM transactions are outside this comparison.” |
| 2:00–2:30 | Reset to all cards, select AI subscriptions and enable direct monthly billing and rewards. | “Here is the first monthly payment for a twenty-dollar ChatGPT subscription, billed directly. With the full AI allowance available, the Standard plan on Infini Lite returns six dollars. That brings the estimated net cost to fourteen dollars. Infini Pro does not support this payment.” |
| 2:30–3:00 | In ASI:One, ask “Is KAST Premium worth it at 500 USD per month?” Then request a comparison with no amount. | “For a membership, the relevant question is whether the extra reward pays for the annual commitment. This tool considers the plan fee and reward caps. If I omit the amount, I should be asked for the missing input before I get a ranking.” |
| 3:00–3:30 | Show the released fix, moderated observation form and repository. | “Our first reviewer questioned why several fees looked free. The first result now arrives with the page, and each row explains how FX applies. The site also accepts anonymized observations for review. The published terms and community data stay separate. You can try the calculator and inspect the code at these links.” |

## Before final submission

- [x] Online registration, solo project, track selection, public repository and working HTTPS link.
- [x] V1 and v3 linked to qualifying reviews. The v3 draft and official tester task were saved.
- [x] Saved the address-based Agentverse profile URL and a description of the feedback change to the draft.
- [ ] Give two qualifying reviews on the organizer's board and verify the counter.
- [ ] Verify the identity, demonstrations and usage evidence for each retained challenge. Reassess incomplete add-ons before the cutoff. A sponsor code or local simulation cannot stand in for a completed integration.
- [x] Confirm a fresh request via [ASI:One](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j). Use **Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.**
- [x] Verify the Shelled receipt for the [deployed selector](https://github.com/wsh258/CardLens/commit/ad4024b9d3fc0245d64993bc7d4c06816f1054f7).
- [ ] Record 3–5 minutes showing the real ASI:One request and result. Keep the original recording and a separate playable demo video URL. The short web walkthrough above covers only the website.
- [ ] After recording, reopen the **same ASI:One conversation** and check the full history for private details. Once cleared for sharing, open sidebar search → **Current chat → Share chat**. Save the generated `https://asi1.ai/shared-chat/…` URL separately. Check that a signed-out viewer can read the recorded request and CardLens reply.
- [ ] Verify the video and repository links separately. Retain the three attempts, feedback and resulting change, including the time to complete the live task.
- [ ] Resolve the Online routing question with the organizer. If a separate Fetch submission is required, use only the confirmed destination after final approval and retain its status and Team ID separately from the event receipt.
- [ ] Confirm geographic eligibility, personal declarations, account terms, proof fields and the version selected for judging. Obtain final approval and retain the actual receipt. Deadline is **20 December 2026, 07:59 UTC**.

## Next steps after the event

Prioritize fresh issuer schedules with versioned diffs, then obtain region-specific examples and use approved observations to quantify gaps between the reference and a settled charge. Measure the rate of incomplete answers before expanding the card list.
