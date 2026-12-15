# Validation · 14 December 2026

## Reproducible checks

- Python 3.12 on the deployment host. Run `python -m pytest -q tests` in an isolated QA environment. **180 passed**. One upstream Starlette warning concerns the HTTP client used by its test harness. Ruff checked imports and syntax. The [savings suite](../tests/savings.test.mjs) passed 7 tests under Node.js. The browser suite exercised the live current-card selector and official source monitor.
- [Engine fixtures](../tests/test_engine.py) cover exact spending outcomes plus incomplete data, missing gas, plan allocation, caps, small payments, rounding, ties, FX replacement, excluded MCCs, invalid input, expiries and stale rates.
- [Advisor fixtures](../tests/test_agent.py) include 22 amount-bearing examples and 8 other prompts. They exercise deterministic parsing and tools with the model disabled. Separate production smoke tests verify actual Qwen inference. The test suite makes no claims about overall model accuracy.
- [API](../tests/test_api.py), [ACP](../tests/test_acp.py) and [source checks](../tests/test_audit.py) exercise request limits, private-data rejection, queue isolation, approval, acknowledgements, reply deadline, signature validation, expiry and replay protection. Synthetic ACP messages and sandbox code tests have no event or sponsor side effects.
- [Browser regression](../scripts/e2e.py) ran from the new server against public HTTPS at widths 320, 390, 820 and 1440. It checks image decoding across 16 editions, artwork attribution, language, theme, navigation, no horizontal overflow, filtering, card selection, direct subscription billing, AI rebate caps, regional activation costs, the share dialog, charge details, the report form and an advisor-to-calculator transition. No production report was posted.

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
