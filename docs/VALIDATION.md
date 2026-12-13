# Validation · 13 December 2026

## Reproducible checks

- Python 3.12 on the deployment host. Run `python -m pytest -q tests` in an isolated QA environment. **114 passed**. One upstream Starlette warning concerns the HTTP client used by its test harness. Ruff checked imports and syntax. The GitHub workflow also checks both JavaScript modules.
- [Engine fixtures](../tests/test_engine.py) cover 40 explicit spending outcomes plus incomplete data, missing gas, plan allocation, caps, small payments, rounding, ties, FX replacement, excluded MCCs, invalid input, expiries and stale rates.
- [Advisor fixtures](../tests/test_agent.py) include 22 amount-bearing examples and 8 other prompts. They exercise deterministic parsing and tools with the model disabled. Separate production smoke tests verify actual Qwen inference. The test suite makes no claims about overall model accuracy.
- [API](../tests/test_api.py), [ACP](../tests/test_acp.py) and [source checks](../tests/test_audit.py) exercise request limits, private-data rejection, queue isolation, approval, acknowledgements, reply deadline, signature validation, expiry and replay protection. Synthetic ACP messages and sandbox code tests have no event or sponsor side effects.
- [Browser regression](../scripts/e2e.py) ran from the new server against public HTTPS at widths 320, 390, 820 and 1440. It checks language, theme, navigation, no horizontal overflow, filtering, choosing cards, excluding ambiguous rewards, the share dialog, charge details, the report form and an advisor-to-calculator transition. No production report was posted.

## Production observations

The origin and Cloudflare returned HTTP 200. Merry Shipmas verified the live link. A dated 12,000 JPY comparison of Jupiter Rain, Bybit EU and Plasma One returned the lowest eligible cost for Bybit EU with rewards off. The advisor used the daily feed dated December 11. A warmed classification on the deployed CPU took 3.134 seconds in one request. The cold process had taken 15.850 seconds before asynchronous warm-up was added. Timing varies. This is an example, not a load-test percentile.

The [Almanac record](https://agentverse.ai/v1/almanac/agents/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) listed the custom HTTPS endpoint as active. A HEAD request returned the uAgents ready header. An empty unsigned object was rejected with HTTP 400. A registered address and a ready endpoint do not prove that ASI:One has indexed the agent, that a real outside user has interacted or that sponsor requirements have been satisfied.

Nine of twelve primary issuer pages produced numeric fingerprints during a server scan. KAST and Bybit were unavailable to the automated reader. Wirex required manual interpretation. The classifier only flags visible changes. Its absence of alerts is no guarantee that terms remain unchanged.
