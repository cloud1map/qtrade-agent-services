# Service reference

Public REST API reference, verified 2026-10-23. [中文介绍](README.zh-CN.md).

Base URL: `https://api.qtrade.top`. All analysis endpoints use **POST application/json**.

Prices below are reference USD prices, not a binding payment quote. Read the live `PAYMENT-REQUIRED` challenge before paying.

These routes are REST endpoints. Do not send MCP JSON-RPC (`tools/call`, `params`, `jsonrpc`) to them.

Input field `chain` selects the chain to analyze. It does **not** change the payment network, which is X Layer (`eip155:196`).

## Preflight Risk Check API

ID: `preflight` · Agent: `#3884` · Reference: **$0.01 / call**

Checks pending EVM transactions before wallet signing and returns a 0-100 safety score, verdict, risk flags, decoded action, and signing recommendation.

`POST https://api.qtrade.top/okx/preflight`

[Live parameter documentation](https://api.qtrade.top/free/schema/preflight)

| Field | Meaning |
|---|---|
| `chain` | Required string. One of ethereum, base, bnb, xlayer, polygon. POST application/json using exampleBody. On OKX paid endpoints, RPC failures return 503 before payment; retry after 10 seconds. Successful chain reads may be reused for up to 120 seconds (observedAt and snapshotMaxAgeSeconds in result). |
| `from` | Required. EVM signer/wallet address. |
| `to` | Optional. EVM target contract or recipient address. |
| `data` | Optional. Hex calldata. Defaults to 0x. |
| `value` | Optional. Native value in wei as a decimal string. Defaults to 0. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "chain": "ethereum",
  "from": "0x0000000000000000000000000000000000000001",
  "to": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
  "data": "0x",
  "value": "0"
}
```

```bash
python examples/python/client.py preflight
node examples/javascript/client.mjs preflight
```

## Approval Exposure Check API

ID: `approval-exposure` · Agent: `#3884` · Reference: **$0.02 / call**

Checks supplied ERC-20 allowances and NFT operator approvals; returns a 0-100 safety score (higher is safer), raw allowances and revoke recommendations. Timestamped pre-payment snapshots may be reused for up to 120 seconds.

`POST https://api.qtrade.top/okx/approval-exposure`

[Live parameter documentation](https://api.qtrade.top/free/schema/approval-exposure)

| Field | Meaning |
|---|---|
| `chain` | Required string. One of ethereum, base, bnb, xlayer, polygon. POST application/json using exampleBody. On OKX paid endpoints, RPC failures return 503 before payment; retry after 10 seconds. Successful chain reads may be reused for up to 120 seconds (observedAt and snapshotMaxAgeSeconds in result). |
| `wallet` | Required. EVM wallet address whose approvals should be checked. |
| `tokens` | Array of objects {token: string, spender: string}, max 25. Each string is a 0x-prefixed 40-hex address. At least one pair here or in nftOperators. token must be an ERC-20 contract on chain; spender may be an ordinary address. |
| `nftOperators` | Array of objects {collection: string, operator: string}, max 25. Addresses are 0x-prefixed 40-hex strings. collection must implement isApprovedForAll on chain. At least one pair across both arrays. Reads occur before payment; snapshots may be reused up to 120 seconds, with observedAt and snapshotMaxAgeSeconds returned. HTTP 400: fix parameters using exampleBody; 503: check contract/chain or retry after 10s; neither requests payment. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "chain": "ethereum",
  "wallet": "0x0000000000000000000000000000000000000001",
  "tokens": [
    {
      "token": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
      "spender": "0x0000000000000000000000000000000000000002"
    }
  ],
  "nftOperators": []
}
```

```bash
python examples/python/client.py approval-exposure
node examples/javascript/client.mjs approval-exposure
```

## Address Trust Check API

ID: `address-trust` · Agent: `#3884` · Reference: **$0.01 / call**

Checks an EVM address before transfer or interaction and returns a 0-100 trust score, contract status, transaction-count hints, and risk flags.

`POST https://api.qtrade.top/okx/address-trust`

[Live parameter documentation](https://api.qtrade.top/free/schema/address-trust)

| Field | Meaning |
|---|---|
| `chain` | Required string. One of ethereum, base, bnb, xlayer, polygon. POST application/json using exampleBody. On OKX paid endpoints, RPC failures return 503 before payment; retry after 10 seconds. Successful chain reads may be reused for up to 120 seconds (observedAt and snapshotMaxAgeSeconds in result). |
| `address` | Required. EVM address to check before transfer or interaction. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "chain": "ethereum",
  "address": "0x0000000000000000000000000000000000000001"
}
```

```bash
python examples/python/client.py address-trust
node examples/javascript/client.mjs address-trust
```

## Token Tradeability Check API

ID: `token-tradeability` · Agent: `#3884` · Reference: **$0.03 / call**

Checks a token contract surface before trading and returns a 0-100 tradeability score, metadata availability, ownership hints, and deterministic risk flags.

`POST https://api.qtrade.top/okx/token-tradeability`

[Live parameter documentation](https://api.qtrade.top/free/schema/token-tradeability)

| Field | Meaning |
|---|---|
| `chain` | Required string. One of ethereum, base, bnb, xlayer, polygon. POST application/json using exampleBody. On OKX paid endpoints, RPC failures return 503 before payment; retry after 10 seconds. Successful chain reads may be reused for up to 120 seconds (observedAt and snapshotMaxAgeSeconds in result). |
| `token` | Required. EVM token contract address to screen before trading. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "chain": "ethereum",
  "token": "0xdAC17F958D2ee523a2206206994597C13D831ec7"
}
```

```bash
python examples/python/client.py token-tradeability
node examples/javascript/client.mjs token-tradeability
```

## Agent Counterparty Risk API

ID: `agent-counterparty` · Agent: `#3884` · Reference: **$0.02 / call**

Scores an agent counterparty from caller-supplied marketplace metrics and returns a 0-100 counterparty risk score and decision flags.

`POST https://api.qtrade.top/okx/agent-counterparty`

[Live parameter documentation](https://api.qtrade.top/free/schema/agent-counterparty)

| Field | Meaning |
|---|---|
| `agentId` | Optional numeric id for labeling only. This service does not look up marketplace data by id. |
| `soldCount` | Required. Non-negative integer count of completed or sold service calls. |
| `rating` | Required. Rating normalized to 0-100, not a 0-5 star value. |
| `serviceCount` | Required. Non-negative integer count of listed services. |
| `minPrice` | Optional. Lowest service price as a decimal string. |
| `listed` | Required boolean. Whether the counterparty is currently listed. Missing core metrics are rejected before payment. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "agentId": "3884",
  "soldCount": 9,
  "rating": 100,
  "serviceCount": 6,
  "minPrice": "0.01",
  "listed": true
}
```

```bash
python examples/python/client.py agent-counterparty
node examples/javascript/client.mjs agent-counterparty
```

## URL Drain Risk API

ID: `url-drain-risk` · Agent: `#3884` · Reference: **$0.02 / call**

Checks a URL before an agent opens it and returns a 0-100 drain/phishing risk score, hostname signals, and safety recommendation.

`POST https://api.qtrade.top/okx/url-drain-risk`

[Live parameter documentation](https://api.qtrade.top/free/schema/url-drain-risk)

| Field | Meaning |
|---|---|
| `url` | Required. Absolute URL to check before opening. |
| `expectedDomain` | Optional. Expected hostname or domain for mismatch detection. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "url": "https://example.com",
  "expectedDomain": "example.com"
}
```

```bash
python examples/python/client.py url-drain-risk
node examples/javascript/client.mjs url-drain-risk
```

## Protocol Health Score API

ID: `defi-protocol-health` · Agent: `#5570` · Reference: **$0.02 / call**

Scores a DeFi protocol from DefiLlama TVL, TVL momentum, and chain diversification, returning a 0-100 health score and flags.

`POST https://api.qtrade.top/okx/defi/protocol-health`

[Live parameter documentation](https://api.qtrade.top/free/schema/defi-protocol-health)

| Field | Meaning |
|---|---|
| `protocol` | Required string at top level: DefiLlama protocol name/slug, e.g. aave, uniswap, lido. REST POST application/json, not MCP JSON-RPC. Example: {"protocol":"aave"}. Missing parameters:400 before payment. Unknown/missing upstream data:503 before payment. Snapshots up to120s with observedAt/snapshotMaxAgeSeconds. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "protocol": "aave"
}
```

```bash
python examples/python/client.py defi-protocol-health
node examples/javascript/client.mjs defi-protocol-health
```

## Yield Pool Risk Score API

ID: `defi-yield-pool-risk` · Agent: `#5570` · Reference: **$0.03 / call**

Ranks DeFi yield pools by TVL, APY reasonableness, stablecoin status, and impermanent-loss hints.

`POST https://api.qtrade.top/okx/defi/yield-pool-risk`

[Live parameter documentation](https://api.qtrade.top/free/schema/defi-yield-pool-risk)

| Field | Meaning |
|---|---|
| `chain` | Optional. Chain filter, for example Ethereum, Base, BSC, Arbitrum. |
| `token` | Optional. Symbol filter, for example USDC, ETH, SOL. |
| `minApy` | Optional. Minimum APY percentage. |
| `risk` | Optional. low, medium, or high. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "chain": "Ethereum",
  "token": "USDC",
  "minApy": 2,
  "risk": "low"
}
```

```bash
python examples/python/client.py defi-yield-pool-risk
node examples/javascript/client.mjs defi-yield-pool-risk
```

## Stablecoin Peg Risk API

ID: `defi-stablecoin-peg` · Agent: `#5570` · Reference: **$0.02 / call**

Checks stablecoin peg risk from DefiLlama price and supply data, returning a 0-100 peg safety score.

`POST https://api.qtrade.top/okx/defi/stablecoin-peg`

[Live parameter documentation](https://api.qtrade.top/free/schema/defi-stablecoin-peg)

| Field | Meaning |
|---|---|
| `symbol` | Required. Stablecoin symbol or name, for example USDT, USDC, DAI. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "USDC"
}
```

```bash
python examples/python/client.py defi-stablecoin-peg
node examples/javascript/client.mjs defi-stablecoin-peg
```

## Chain Momentum API

ID: `defi-chain-momentum` · Agent: `#5570` · Reference: **$0.01 / call**

Scores a chain's DeFi momentum from covered protocol count, estimated TVL, and average 7d protocol TVL change.

`POST https://api.qtrade.top/okx/defi/chain-momentum`

[Live parameter documentation](https://api.qtrade.top/free/schema/defi-chain-momentum)

| Field | Meaning |
|---|---|
| `chain` | Required. Chain name, for example Ethereum, Base, BSC, Solana. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "chain": "Base"
}
```

```bash
python examples/python/client.py defi-chain-momentum
node examples/javascript/client.mjs defi-chain-momentum
```

## Protocol Revenue Signal API

ID: `defi-protocol-revenue` · Agent: `#5570` · Reference: **$0.02 / call**

Scores a protocol revenue signal from recent DefiLlama fees data where available.

`POST https://api.qtrade.top/okx/defi/protocol-revenue`

[Live parameter documentation](https://api.qtrade.top/free/schema/defi-protocol-revenue)

| Field | Meaning |
|---|---|
| `protocol` | Required. DefiLlama protocol name or slug, for example uniswap, aave, lido. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "protocol": "uniswap"
}
```

```bash
python examples/python/client.py defi-protocol-revenue
node examples/javascript/client.mjs defi-protocol-revenue
```

## DeFi Opportunity Rank API

ID: `defi-opportunity-rank` · Agent: `#5570` · Reference: **$0.03 / call**

Ranks DeFi yield opportunities by risk-adjusted yield score using DefiLlama pools data.

`POST https://api.qtrade.top/okx/defi/opportunity-rank`

[Live parameter documentation](https://api.qtrade.top/free/schema/defi-opportunity-rank)

| Field | Meaning |
|---|---|
| `risk` | Optional. low, medium, or high. |
| `chain` | Optional. Chain filter. |
| `token` | Optional. Symbol filter. |
| `minTvlUsd` | Optional. Minimum pool TVL in USD. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "risk": "low",
  "token": "USDC",
  "minTvlUsd": 10000000
}
```

```bash
python examples/python/client.py defi-opportunity-rank
node examples/javascript/client.mjs defi-opportunity-rank
```

## Funding Rate Stress Score API

ID: `market-funding-stress` · Agent: `#5578` · Reference: **$0.01 / call**

Scores futures funding-rate stress for a symbol and returns a 0-100 low-crowding score, funding metrics, and risk flags.

`POST https://api.qtrade.top/okx/market/funding-stress`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-funding-stress)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC"
}
```

```bash
python examples/python/client.py market-funding-stress
node examples/javascript/client.mjs market-funding-stress
```

## Open Interest Anomaly API

ID: `market-open-interest-anomaly` · Agent: `#5578` · Reference: **$0.02 / call**

Scores whether open interest is anomalous versus its recent baseline and returns OI change metrics and flags.

`POST https://api.qtrade.top/okx/market/open-interest-anomaly`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-open-interest-anomaly)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC"
}
```

```bash
python examples/python/client.py market-open-interest-anomaly
node examples/javascript/client.mjs market-open-interest-anomaly
```

## Long Short Crowding API

ID: `market-long-short-crowding` · Agent: `#5578` · Reference: **$0.01 / call**

Scores futures long/short account crowding for a symbol and returns a 0-100 balanced-positioning score.

`POST https://api.qtrade.top/okx/market/long-short-crowding`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-long-short-crowding)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |
| `period` | Optional. 5m, 15m, 30m, 1h, 4h, or 1d. Defaults to 5m. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC",
  "period": "5m"
}
```

```bash
python examples/python/client.py market-long-short-crowding
node examples/javascript/client.mjs market-long-short-crowding
```

## Liquidation Risk Pulse API

ID: `market-liquidation-risk` · Agent: `#5578` · Reference: **$0.03 / call**

Combines funding, open interest, long/short crowding, and volatility into a 0-100 low-liquidation-risk score.

`POST https://api.qtrade.top/okx/market/liquidation-risk`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-liquidation-risk)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC"
}
```

```bash
python examples/python/client.py market-liquidation-risk
node examples/javascript/client.mjs market-liquidation-risk
```

## Volatility Regime Score API

ID: `market-volatility-regime` · Agent: `#5578` · Reference: **$0.02 / call**

Scores current realized volatility regime for a symbol and returns volatility metrics and risk flags.

`POST https://api.qtrade.top/okx/market/volatility-regime`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-volatility-regime)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |
| `interval` | Optional. 5m, 15m, 1h, 4h, or 1d. Defaults to 1h. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC",
  "interval": "1h"
}
```

```bash
python examples/python/client.py market-volatility-regime
node examples/javascript/client.mjs market-volatility-regime
```

## CEX Price Divergence API

ID: `market-cex-price-divergence` · Agent: `#5578` · Reference: **$0.01 / call**

Compares Binance and OKX spot prices and returns a 0-100 price-consistency score.

`POST https://api.qtrade.top/okx/market/cex-price-divergence`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-cex-price-divergence)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC"
}
```

```bash
python examples/python/client.py market-cex-price-divergence
node examples/javascript/client.mjs market-cex-price-divergence
```

## Trend Strength Score API

ID: `market-trend-strength` · Agent: `#5578` · Reference: **$0.02 / call**

Scores market trend strength from recent futures candles and returns direction, momentum, and consistency metrics.

`POST https://api.qtrade.top/okx/market/trend-strength`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-trend-strength)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |
| `interval` | Optional. 5m, 15m, 1h, 4h, or 1d. Defaults to 1h. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC",
  "interval": "1h"
}
```

```bash
python examples/python/client.py market-trend-strength
node examples/javascript/client.mjs market-trend-strength
```

## Breakout Fakeout Risk API

ID: `market-breakout-fakeout` · Agent: `#5578` · Reference: **$0.02 / call**

Scores breakout reliability from range break, volume expansion, and candle close quality.

`POST https://api.qtrade.top/okx/market/breakout-fakeout`

[Live parameter documentation](https://api.qtrade.top/free/schema/market-breakout-fakeout)

| Field | Meaning |
|---|---|
| `symbol` | Required. Base or USDT pair symbol, for example BTC, ETH, SOL, or BTCUSDT. |
| `interval` | Optional. 5m, 15m, 1h, 4h, or 1d. Defaults to 1h. |

Example request (illustrative public inputs; replace with your own research target):

```json
{
  "symbol": "BTC",
  "interval": "1h"
}
```

```bash
python examples/python/client.py market-breakout-fakeout
node examples/javascript/client.mjs market-breakout-fakeout
```

## Response shape and interpretation

A successful analysis is JSON with `ok`, `product`, `platform`, `input`, and a service-specific `result`. Result fields differ by endpoint.

- Read `flags`, `limitations`, `source` and timestamps where returned, alongside the numeric score.
- Guard `score`/`safetyScore` are higher-is-safer; counterparty `riskScore` is higher-is-riskier.
- Market scores describe their named signal (e.g. trend strength or funding balance), not a universal buy/sell score.
- Protocol health and pool rankings are data screens, not smart-contract audits or promised returns.
- Some pre-payment snapshots may be reused for up to 120 seconds. Observe `observedAt` and `snapshotMaxAgeSeconds` when present.

For billing and HTTP failures see [integration.md](integration.md).
