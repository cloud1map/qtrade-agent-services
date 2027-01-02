# QTrade Agent Services

**Missing inputs?** Run `echo '{}' | python -B examples/python/check_fields.py preflight` in Bash or PowerShell. Expect exit 1 with missing fields `chain` and `from`. Pipe your unsigned JSON object instead to check any catalog ID offline. [The checker](examples/python/check_fields.py) uses the 2027-01-02 OpenAPI required lists. It flags missing, null or blank required fields and counts undocumented keys without printing values. Exit 0 only covers top-level keys. Verify nested types, business rules and the live schema before use.

**Seeing HTTP 405 or a JSON-RPC error?** Run `python -B examples/python/discover.py perp-carry` from this repository. This [read-only example](examples/python/discover.py) uses POST on /mcp and prints the REST URL, required fields and reference price. It never signs or pays. Stop on 405 instead of looping GET requests. Check payment status before retrying any interrupted paid operation.

[Free calculators](https://agents.qtrade.top/tools/) · [Risk Monitor](https://github.com/cloud1map/qtrade-risk-monitor) · [n8n, Dify and OpenClaw setup](docs/free-tools.md)

The Python and JavaScript X Layer CLIs stop before signing if the quoted amount differs from the local catalog price, even below your spending cap. Review changes independently before updating your local copy. A price match never authorizes payment.

[MCP vs REST troubleshooting and offline receipt checks](docs/receipt.md)

[Browse 43 APIs and try unsigned quotes](https://api.qtrade.top/) · [Integration guide](https://api.qtrade.top/guide/) · [llms.txt](https://api.qtrade.top/llms.txt)

**Crypto risk checks, market signals and DeFi analysis for AI agents — REST APIs with x402 pay-per-call on X Layer and Base.**

[Base USDC routes](https://api.qtrade.top/base/openapi.json) · [Unsigned example](https://api.qtrade.top/base/perp-impact) · [Base integration](docs/base.md)

[中文介绍](docs/README.zh-CN.md) · [20-service API reference](docs/services.md) · [Integration & payment](docs/integration.md) · [Machine-readable catalog](catalog.json) · [Agent reading guide](AGENTS.md)

Use QTrade when your trading agent needs structured evidence before signing a transaction, interpreting derivatives positioning, or comparing DeFi opportunities. Send a JSON request, inspect the payment quote, and receive an analysis after payment. No QTrade API key or subscription is required for these endpoints; buyers need a compatible funded wallet for paid calls.

This repository publishes **client examples and documentation under MIT**. The hosted analysis backend and scoring implementation remain proprietary. The MIT license does not provide free access to the hosted service or grant rights to its backend.

## Discover 43 hosted APIs

[Event probability gap](https://agents.qtrade.top/api/gap-reference/), [net spread](https://agents.qtrade.top/api/gap-net/) and [payment terms check](https://agents.qtrade.top/api/quote-watch/) are available directly. Use caller-supplied snapshots, never payment signatures. No marketplace login is needed for unsigned quotes.

[18 new calculators and receipt checks](docs/additional.md) complement the 20 OKX services below. The 18 new APIs are available directly.

[Batch Cost Planner](https://agents.qtrade.top/api/budget-plan/) and [Agent Spending Audit](https://agents.qtrade.top/api/budget-audit/) are available on X Layer and Base. Use anonymized snapshots for a single task and asset. Do not upload keys or signed headers. Budget Guard #16552 was submitted for OKX review on 2026-12-22. Check live marketplace status before ordering.

[OpenAPI](https://api.qtrade.top/openapi.json) · [x402 resources](https://api.qtrade.top/.well-known/x402) · [ClawHub skill source](skills/qtrade-services/SKILL.md)

Connect a Streamable HTTP MCP client to `https://api.qtrade.top/mcp`. Call `list_services`, then `describe_service` with `{"id":"perp-carry"}`. These free tools provide schemas, examples and reference prices only.

~~~sh
python examples/python/client.py perp-carry --docs
python examples/python/client.py perp-carry
~~~

The second command requests an unsigned quote. Inspect the full schema in OpenAPI before using your own snapshot. A bare POST without a content type can return a discovery quote only. Send valid JSON before considering payment.

## Three service families

| Agent on OKX.AI | What it helps you do | APIs | Reference price per call |
|---|---|---:|---:|
| **QTrade Guard · #3884** | Screen EVM transactions, supplied token approvals, addresses, token contract surfaces, agent metrics and suspicious URLs | 6 | $0.01–$0.03 |
| **QTrade Market Pulse · #5578** | Inspect funding stress, open interest, long/short crowding, liquidation-risk signals, volatility, spot divergence, trend and breakout quality | 8 | $0.01–$0.03 |
| **QTrade DeFi Intelligence · #5570** | Screen protocol health, yield pools, stablecoin pegs, chain momentum, fees/revenue signals and opportunity rankings | 6 | $0.01–$0.03 |

Find these names or IDs on [OKX.AI](https://www.okx.ai/). All three were listed when checked on **2026-10-23**. Listing status can change. This project is operated by QTrade, not by OKX.

## Try it without a wallet or payment

Clone this repository. Use **Python 3.10+** or **Node.js 22+**; no `pip install` or `npm install` is needed.

```bash
git clone https://github.com/cloud1map/qtrade-agent-services.git
cd qtrade-agent-services

# Show the catalog locally. No network or wallet access.
python examples/python/client.py --list

# Read live parameter documentation. Free GET; no wallet access.
python examples/python/client.py defi-protocol-health --docs

# Preview a URL risk check's payment terms. Does not sign or pay.
python examples/python/client.py url-drain-risk

# The same preview in JavaScript.
node examples/javascript/client.mjs url-drain-risk
```

On Windows, use `python`; on systems where necessary, substitute `python3`.

For a valid unpaid request, **HTTP 402 is the expected payment quote**, not an outage. The examples print the response and stop without accessing your wallet. If you see HTTP 400, correct the input; HTTP 503 means required upstream data is currently unavailable. [Error handling](docs/integration.md#http-responses).

You can also inspect public documentation directly:

```bash
curl https://api.qtrade.top/health
curl https://api.qtrade.top/free/metadata
curl https://api.qtrade.top/free/schema/defi-protocol-health
```

## Three example workflows

```bash
# Guard: quote a transaction preflight check using the documented sample input.
python examples/python/client.py preflight

# Market Pulse: inspect a BTC funding-stress quote.
node examples/javascript/client.mjs market-funding-stress

# DeFi Intelligence: inspect an Aave protocol-health quote.
python examples/python/client.py defi-protocol-health
```

These commands preview the paid endpoint; they do not return paid analysis until you opt into payment. Sample wallet addresses and metrics are illustrative, not your holdings or independently verified agent reputation. For your own inputs, save a top-level JSON object in a file:

```json
{"protocol":"aave"}
```

```bash
python examples/python/client.py defi-protocol-health --input my-request.json
node examples/javascript/client.mjs defi-protocol-health --input my-request.json
```

These are **REST POST endpoints**, even though OKX categorizes them as A2MCP services. They are not a standalone MCP server and do not accept a `tools/call` JSON-RPC envelope. [Full request examples](docs/services.md).

## Make an explicitly authorized paid call

Set up the official [Onchain OS CLI and Agentic Wallet](https://github.com/okx/onchainos-skills), log in using `onchainos wallet login`, and fund the selected buyer account with **USD₮0 on X Layer mainnet**. Your OKX exchange balance, another Web3 wallet address, and testnet tokens are not interchangeable with that balance.

```bash
# Up to 0.02 USD₮0 (20,000 base units); then type PAY at the interactive prompt.
python examples/python/client.py url-drain-risk --pay --max-atomic 20000

# JavaScript alternative: run one of these, not both, unless you want two purchases.
node examples/javascript/client.mjs url-drain-risk --pay --max-atomic 20000
```

The examples validate the live quote against the published recipient, X Layer network, token contract and spending ceiling. They show the request and amount, require **PAY**, ask the official CLI to sign, and replay the same request once. They do not load a private key or store a payment signature. There are no automatic paid retries. [Payment details and settlement caveats](docs/integration.md).

## Service limits

QTrade returns rule-based data screens. A risk score is not a guarantee of safety, a complete contract audit, or a trading recommendation. Market/DeFi coverage depends on upstream providers; check timestamps, source, flags and limitations. Guard supports analysis of Ethereum, Base, BNB Chain, X Layer and Polygon, depending on endpoint; **payment remains on X Layer** regardless of the analyzed chain.

## Development and support

```bash
python -m unittest discover -s tests -p "test_*.py"
node --test tests/client.test.mjs
```

Tests use offline fixtures and mocked signing. They do not spend funds. Publication-time checks of live metadata and unpaid quotes are described in [verification](docs/verification.md).

For integration questions or suggestions, [open an issue](https://github.com/cloud1map/qtrade-agent-services/issues). Include the service ID, UTC time, HTTP status and a redacted response. Never post wallet credentials, payment authorization headers, recovery phrases or private keys.
