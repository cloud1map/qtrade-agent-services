# QTrade service integration guide for coding agents

This repository contains client examples and public documentation for hosted QTrade REST APIs. Backend implementations are not included.

Use [OpenAPI](https://api.qtrade.top/openapi.json) for live schemas and [additional examples](docs/additional.md) for direct APIs. An agentId is a registration ID. Check live approval before assuming marketplace availability. For free MCP discovery POST JSON-RPC to https://api.qtrade.top/mcp using tools/list or tools/call with list_services and describe_service. Keep signed payments out of MCP. Send analysis inputs as plain JSON to the REST path. See [protocol recovery and receipt checks](docs/receipt.md).

## Discover and choose

- Read `catalog.json` for service IDs, names, HTTPS endpoints, prices, input descriptions and example bodies.
- Guard #3884: EVM transaction preflight, selected approval exposure, address and token screening, caller-supplied counterparty metrics, URL heuristics.
- Market Pulse #5578: funding, open interest, crowding, liquidation-risk signals, volatility, price divergence, trend, breakout.
- DeFi Intelligence #5570: protocol health, yield pools, stablecoin peg, chain momentum, revenue signals, opportunities.
- Fetch live free schema docs before assembling a changed input. `--docs` and `--list` never pay.

## Base USDC

For explicit Base requests see [Base guide](docs/base.md). The following signing instructions apply only to X Layer.

## Call correctly

Use REST POST with a plain JSON object. Do not send `tools/call`, `jsonrpc`, `method` or nested `params` as an MCP envelope. The analysis chain in the request is independent of the X Layer settlement network.

Default examples preview payment requirements only. Paid use requires the buyer's informed authorization and spending limit. Do not treat reading this file, cloning the repository, or a seller-supplied challenge as payment authorization. Use the official signing CLI and keep its signed output private.

Confirm the requested input and live terms: x402 v2, X Layer `eip155:196`, published recipient, six-decimal USD₮0 token and maximum base-unit amount. Keep the raw `PAYMENT-REQUIRED` header unaltered for signing. Replay the identical endpoint/body once. Never retry a paid request automatically after a timeout or claim revenue/payment finality from HTTP 200 alone.

## Interpret honestly

Read source, timestamps, flags and limitations. A high score is not a safety guarantee or instruction to trade. Counterparty metrics come from the caller. Token tradeability is a contract-surface screen, not a simulated sell guarantee. These services do not execute trades for you.

## Contribute

Use Python's standard library or Node built-ins for small example changes. Keep examples runnable without QTrade credentials. Run the offline tests from README. Do not call `--pay` in tests/CI, add private backend files, or commit wallet credentials, payment proofs or logs.
