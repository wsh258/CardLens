# Validation · CardLens v4

## December 19–20, 2026

- The isolated Oracle QA run passed all 232 Python and seven JavaScript tests. The browser checks exercise [the three prefix buttons](../scripts/e2e.py) with conflicting filters, the selected rate group, English and Chinese, typed prefix privacy and clearing the search. A middle substring such as 492406 does not match 45492406.
- The allowed organizer iframe supports the sample buttons with browser storage unavailable. The unrelated test parent remains blocked. [Frame checks](../scripts/frame_check.py) use simulated parent pages without submitting any contest feedback.
- The [208-second recording](https://cardlens.wshdym.ccwu.cc/#demo) includes five genuine ASI:One requests. The [shared conversation](https://asi1.ai/shared-chat/64375665-9f77-4a32-b60b-40d682ce7333) displayed five questions and five replies in a separate logged-out browser. Builder telemetry was off for the recording and restored afterward. No outside-user count is inferred.
- The player uses H.264 video, AAC narration and selectable English and Simplified Chinese tracks. With `EXPECT_VIDEO=1` and `EXPECT_TRIAL=1`, the browser suite checks playback at 0:37 and 2:21 and loads both caption files.
- Repeated the public prefix search and manual edit twelve times per width at 320, 390, 820 and 1440 px. On all 48 runs the document returned to `#compare` after editing, and no captured navigation contained the typed eight digits. The suite checks both the document hash and the browser’s navigation events.
- The public event page opened the CardLens listing. The event receipt showed v4 in both version fields after release. The follow-up requesting help with the missing Fetch fields is separate from that receipt.

For an isolated end-to-end run, use a fresh QA database for each feedback test. Allow the server to refresh its dated FX reference before testing the default cross-currency ranking. The 11 December offline snapshot had expired at this check and correctly suppressed those rankings. The live test used the 18 December reference.

## Reproducible checks

- Python 3.12 on the deployment host. Run `python -m pytest -q tests` in an isolated QA environment. **232 passed**. One upstream Starlette warning concerns the HTTP client used by its test harness. Ruff checked imports and syntax. The [savings suite](../tests/savings.test.mjs) passed 7 tests under Node.js. The browser suite exercised the live current-card selector and official source monitor.
- [Engine fixtures](../tests/test_engine.py) cover exact spending outcomes plus incomplete data, missing gas, plan allocation, caps, small payments, rounding, ties, FX replacement, excluded MCCs, invalid input, expiries and stale rates.
- [Advisor fixtures](../tests/test_agent.py) include 22 amount-bearing examples and 8 other prompts. They exercise deterministic parsing and tools with the model disabled. Separate production smoke tests verify actual Qwen inference. The test suite makes no claims about overall model accuracy.
- [API](../tests/test_api.py), [ACP](../tests/test_acp.py) and [source checks](../tests/test_audit.py) exercise request limits, private-data rejection, queue isolation, approval, acknowledgements, reply deadline, signature validation, expiry and replay protection. Synthetic ACP messages and sandbox code tests have no event or sponsor side effects.
- [Browser regression](../scripts/e2e.py) ran from the new server against public HTTPS at widths 320, 390, 820 and 1440. It checks image decoding across 34 editions, artwork attribution, language, theme, navigation, no horizontal overflow, filtering, card selection, direct subscription billing, AI rebate caps, regional activation costs, the share dialog, charge details, the report form and an advisor-to-calculator transition. No production report was posted.

## Production checks on 16 December

- Compared each source row’s entry rewards, three cost figures and three net gains with the public catalog. The 217 values matched. A [regression check](../tests/test_reference.py) retains a digest of those seven columns in row order. The CSV stays private. The Chinese directory was tested at four widths by reading the visible cells and checking the Rain and DCS split. [Mobile view](screenshots/rates-zh.png) · [Desktop view](screenshots/rates.png).
- The deployed web advisor returned the sheet’s 1.5–2% combined cost and 12,180–12,240 JPY before rewards for “PayFun Glow cost for 12000 JPY”. [The corresponding estimate](screenshots/estimate.png) stays separate from the ranking. A second check covered the [Gate AI Card](screenshots/gate.png) and the issuer’s monthly subscription voucher conditions.
- The catalog served 34 editions, 31 distinct source rows, 9 offers with terms and 31 distinct card images. All 31 HTTPS responses matched the [image digests](../web/cards/credits.json). The [mapping and fee tests](../tests/test_reference.py) check shared products and edition-specific rules. The default ¥12,000 comparison ranked 18 editions using the 15 December reference rate.
- On production, [the sample prefix](https://cardlens.wshdym.ccwu.cc/#compare/454924) returned KAST and ether.fi Cash in both Compare cards and the web advisor. All four viewport sizes passed the round trip to the [agent trial](https://cardlens.wshdym.ccwu.cc/#trial/bin) and back. The website test did not count an ASI:One conversation. A separate web request for “100 USD in Tokyo on Bybit EU” kept the explicit USD currency and returned a USD 100.50 estimate with Qwen running on the server.
- [Frame regression](../scripts/frame_check.py) loaded the public HTTPS page under two simulated parent origins, with browser storage blocked. The Merry Shipmas origin rendered [these rankings](screenshots/frame.png). Bybit EU changed from $74.43 to $73.69 with rewards on, retained the choice in Calculator and returned to $74.43 on reset. The unrelated parent was blocked. No live reviewer session was started.
- The scheduled server scan on 16 December covered 84 issuer links. It recorded 59 observations, one changed page, 11 manual checks and 13 unavailable pages. A change flag prompts review. It does not update a fee automatically.

## Production checks on 14 December

- Public HTTPS delivered all 13 original assets with status 200 and matching [SHA-256 digests](../web/cards/credits.json). Three pairs of regional or settlement variants share images.
- The default 12,000 JPY scenario returned 12 exact estimates out of 16. Infini Lite, Infini Pro and Solid Core showed 3%, 1% and 1.5% respectively. Ethena and KAST require exact FX quotes. Wirex One and Startale apply transaction-specific terms.
- For a $20 qualifying direct monthly subscription with the full reward allowance remaining, the API showed $14 net on Infini Lite and $19.40 on Cashi. Infini Pro was marked unsupported for that merchant scenario.
- The daily monitor now covers all 40 official catalog URLs. The server scan read numeric terms on 31 pages. Seven Bybit and KAST URLs were unavailable to this reader. Two Wirex pages needed manual interpretation. These results describe automated access only. Reviewed fees stay in the catalog until the next human review, with the existing 45-day cutoff.
- All four public browser checks passed through Cloudflare. The agent endpoint returned the ready header.

## Earlier observations on 13 December

The origin and Cloudflare returned HTTP 200. Merry Shipmas verified the live link. A dated 12,000 JPY comparison of Jupiter Rain, Bybit EU and Plasma One returned the lowest eligible cost for Bybit EU with rewards off. The advisor used the daily feed dated December 11. A warmed classification on the deployed CPU took 3.134 seconds in one request. The cold process had taken 15.850 seconds before asynchronous warm-up was added. Timing varies. This is an example, not a load-test percentile.

The [Almanac record](https://agentverse.ai/v1/almanac/agents/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) listed the custom HTTPS endpoint as active. A HEAD request returned the uAgents ready header. An empty unsigned object was rejected with HTTP 400.

The scheduled server scan on December 14 at 02:15 UTC covered 40 distinct official pages. It identified numeric fee or reward text on 31, marked 2 for manual reading and could not read 7. A page scan does not renew the review date. [Projection tests](../tests/test_evidence.py) cover missing, malformed, outdated and partial results.

## ASI:One live checks

[Open CardLens directly](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) and send **Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.** The full address came from Agentverse’s Chat with Agent link. The short handle returned a 404 during verification.

The table reports browser-observed times from pressing Send to seeing a matching response on December 14, UTC+8. These are builder checks. The competition counter was disabled during the checks and restored afterward. External user activity and sponsor review remain separate.

| Time | Input | Observed reply | Seconds |
|---|---|---|---:|
| 16:22:08 | Three-card prompt above | Three ranked USD equivalents, fees, dated FX and issuer links | 9.45 |
| 16:22:27 | 每月消费 500 美元，KAST 会员值得吗？ | Chinese comparison after annual fee allocation, plus a break-even amount and links | 8.52 |
| 16:24:27 | Compare 20 USD for a direct monthly ChatGPT subscription with rewards on Infini and Bybit EU. | Assumes eligible spend and unused caps. Infini Lite $14, Bybit EU $19.90. Infini Pro excluded for this merchant. | 7.89 |

[Two changes from live testing](https://github.com/wsh258/CardLens/commit/a49d0ec10d2b3e93b8e76ef8d967ede068206cc6) are covered by [regression tests](../tests/test_agent.py). The first attempt encountered a privacy warning because ASI:One prepended a routing mention. Only an exact leading mention of this agent is now stripped before checking for private text. The English phrase “with rewards” was initially missed in a response that took 8.99 seconds. The corrected parser recognizes explicit opt-ins and exclusions. The last row shows the repeat of that same request.
