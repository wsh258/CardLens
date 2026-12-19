# CardLens

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)
[![Checks](https://github.com/wsh258/CardLens/actions/workflows/checks.yml/badge.svg)](https://github.com/wsh258/CardLens/actions/workflows/checks.yml)

**Know the real cost of every swipe.**

**[Watch the 3:28 ASI:One demo](https://cardlens.wshdym.ccwu.cc/#demo)** · [Read the five-question chat](https://asi1.ai/shared-chat/64375665-9f77-4a32-b60b-40d682ce7333) · [MP4](https://cardlens.wshdym.ccwu.cc/assets/fetch-demo.mp4) · [Earlier web walkthrough](https://cardlens.wshdym.ccwu.cc/demo.mp4?v=20261216-4)

[Try CardLens](https://cardlens.wshdym.ccwu.cc/) · [Try ASI:One](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) · [Guided agent trial](https://cardlens.wshdym.ccwu.cc/#trial) · [Ask the advisor](https://cardlens.wshdym.ccwu.cc/#advisor) · [Compare three cards in Japan](https://cardlens.wshdym.ccwu.cc/?amount=12000&currency=JPY&source=USD&scene=japan&cards=jupiter%2Cbybit%2Cplasma) · [查看中文参赛说明](docs/HACKATHON.md)

You have three cards and a ¥12,000 purchase. Which costs less? Pick the cards you hold and see the conversion, extra fees, eligible rewards and net cost on one screen. Open any row to check the assumptions and issuer sources. Switch between English and Simplified Chinese, or ask the same question in a sentence.

Choose **Your current card** to see how much switching could save on this purchase. [Try the example and reproduce the tests](docs/SAVINGS.md). Card details show the last official page scan separately from the date of the human terms review.

![CardLens desktop comparison with settlement currencies and dated reference FX](docs/screenshots/home.png)

## Check a public card prefix

[Search 454924](https://cardlens.wshdym.ccwu.cc/#compare/454924). The sheet lists KAST and ether.fi Cash under that prefix. Eight digits narrow the sheet match to KAST in this example. A prefix alone cannot identify a specific card or its terms. [Try the same question on ASI:One](https://cardlens.wshdym.ccwu.cc/#trial/bin). Only use the sample digits.

A v3 tester asked for public examples under the search field. Use [442601](https://cardlens.wshdym.ccwu.cc/#compare/442601) for a debit example and [493724](https://cardlens.wshdym.ccwu.cc/#compare/493724) for a prepaid example. The three buttons use fixed public samples. Typed searches are kept out of the URL.

The directory includes 31 reference rows with fees by currency, issuance channels and welcome offers. [All rates](https://cardlens.wshdym.ccwu.cc/#compare/all) shows issuer terms and the sheet’s three currency groups together. In the calculator, the sheet also gives a separate estimate before rewards for purchases with a known combined cost. The official ranking and savings use applicable issuer terms. [See the sources and methodology](docs/DATA.md).

## Reproduce a quote

Ask **“Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.”** Then open the calculation. The initial comparison assumes an existing balance, an existing card and no rewards. For the [11 December 2026 reference](https://api.frankfurter.dev/v1/2026-12-11?base=USD&symbols=JPY), 12,000 ÷ 161.2 gives a USD reference cost of 74.4417 before rounding. The Bybit EU example adds 0.5% for FX and displays $74.81. This is a dated illustration. Actual settlement and current results can differ.

- Browse [34 card editions](https://cardlens.wshdym.ccwu.cc/#compare) with credited card images and compare purchases in USD, CNY, JPY, GBP, EUR, HKD, SGD, PHP and MXN. Filter by settlement currency and compare a shortlist side by side.
- Model quoted funding costs, supported deposit routes, small payments, membership allocation, previous monthly spending and eligible cashback. Toggle opening costs and welcome credits separately.
- Check the [fee data and gaps](docs/DATA.md). Missing inputs can remove an edition from the ranking. Current edition-specific schedules determine rankings. Variable prices and limits are shown separately. A documented rate does not establish that applications are open in your region.
- Submit an anonymized charge to the [community queue](https://cardlens.wshdym.ccwu.cc/#reports) or send feedback from the footer. A human reviews observations before publication. The calculator never uses community reports as issuer rates.

| Card and sources | Mobile breakdown | Chinese and dark mode |
|---|---|---|
| <img src="docs/screenshots/card.png" width="300" alt="KAST card image, prices and official sources"> | <img src="docs/screenshots/fees.png" width="300" alt="Explanation of charges paid earlier and FX cost"> | <img src="docs/screenshots/zh.png" width="300" alt="Chinese mobile comparison in dark mode"> |

## How an answer is built

```mermaid
flowchart LR
  UI[Browser] --> CF[Cloudflare]
  ACP[Signed Fetch ACP] --> CF
  CF --> HTTPS[NGINX on Oracle ARM]
  HTTPS --> API[FastAPI]
  API -->|Validated envelope| Agent[uAgents]
  Agent --> Advisor[Advisor]
  API --> Advisor
  Advisor --> Router[Self-hosted Qwen or rules]
  Router --> Tools[Typed tools]
  Tools --> D[Decimal engine]
  API --> D
  D --> Terms[Reviewed issuer data]
  D --> Rates[Dated FX cache]
  Rates --> Feed[Frankfurter]
  API --> Queue[(SQLite moderation queue)]
  Agent -->|Real text senders only| Count[Project-specific HMAC]
```

Qwen2.5-0.5B-Instruct Q4_K_M classifies the request on the server. The model can select only a task and a scenario. Code extracts amounts and card names, checks dates, selects fee rules and ranks unrounded Decimal totals. If the model is busy or unavailable, the same calculator is available through deterministic parsing. See [tests and limitations](docs/VALIDATION.md) and [deployment](docs/DEPLOYMENT.md).

## Fetch.ai

- Agent address `agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j`
- [Agentverse profile](https://agentverse.ai/agents/details/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j/profile) · [Almanac registration](https://agentverse.ai/v1/almanac/agents/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) · [Chat protocol guide](docs/AGENT.md)
- The public endpoint accepts signed Chat Protocol envelopes and forwards them to the loopback uAgent. The web advisor works without a Fetch login. [Open @cardlens in ASI:One](https://asi1.ai/ai/agent1qtz42cdfuca8ppjq3hzrwuwu3fp535nu7f6qe2yjdzgrrdllf59pgtfyg4j) and send **Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.** [Live checks](docs/VALIDATION.md#asione-live-checks). [Entry status](docs/SUBMISSION.md)

## Run an independent copy

Use Python 3.12. The public service runs entirely in the cloud. The optional developer command below installs the basic web dependencies in a virtual environment and starts a loopback server on port 18761.

```sh
python scripts/start.py
```

No paid provider, API key or model download is needed. `data/cards.json`, `data/offers.json`, `data/references.json` and `data/rates.json` seed the read-only catalog. `python -m scripts.init_db` initializes SQLite. Copy `.env.example` to `.env` only if overriding defaults. Keep secrets outside the checkout in production. The optional model is distributed separately under its [own license](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF).

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q tests
node --test tests/savings.test.mjs
python -m playwright install chromium --only-shell
# With the independent copy running
python scripts/e2e.py
```

## API

| Method and path | Purpose |
|---|---|
| `GET /api/catalog` and `GET /api/cards/{id}` | Terms, source links, review date and uncertainties |
| `GET /api/rates` | Daily reference date, values and cache status |
| `POST /api/compare` | Compute a purchase, ranked totals and reasons for exclusions |
| `POST /api/advise` | Parse one purchase or policy question and return sources |
| `GET /api/reports` | Approved anonymous observations |
| `POST /api/reports` and `POST /api/feedback` | Moderated observation or private feedback |
| `HEAD /api/acp/submit` | Check Fetch transport readiness |
| `GET /api/health` | Basic availability and edition count |

```sh
curl -fsS https://cardlens.wshdym.ccwu.cc/api/compare \
  -H 'Content-Type: application/json' \
  -d '{"amount":"12000","currency":"JPY","source":"USD","cards":["jupiter","bybit","plasma"]}'
```

## Scope and privacy

Use hypothetical amounts or anonymous observations. Never enter a card number, CVV, private key, recovery phrase or personal identifier. The service cannot issue cards, trade currencies, process a payment, determine eligibility or predict merchant acceptance. Issuer terms and local rules govern actual use. The MIT license covers project code. [Card images](web/cards/credits.json), issuer materials, trademarks and model weights retain their respective rights and are outside the code license.

[Release history](docs/CHANGELOG.md) · [Submission and evidence](docs/SUBMISSION.md) · [Testing and outreach](docs/OUTREACH.md) · [Progress](PROGRESS.md) · [Outstanding work](TODO.md)
