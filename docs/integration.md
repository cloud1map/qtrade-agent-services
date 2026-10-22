# REST integration and payment

## Public contract

- Base URL: `https://api.qtrade.top`
- Free discovery: `GET /health`, `GET /free/metadata`, `GET /free/schema/{service-id}`.
- Analysis: `POST` the catalog's exact HTTPS endpoint with `Content-Type: application/json` and a top-level JSON object.
- Legacy `POST /preflight` and canonical `POST /okx/preflight` provide the same preflight product. Prefer the canonical route for new integrations.
- No QTrade API key is required for these routes. A funded buyer wallet and valid authorization are required for a paid result.
- A2MCP is the marketplace category. These endpoints do **not** implement the MCP JSON-RPC server protocol.
- Run the examples from the repository root. `--input` reads a local UTF-8 JSON object; it avoids shell-dependent JSON quoting.

Use `catalog.json` for routing and `docs/services.md` for parameter examples. Both are public snapshots; refresh from live free documentation before integrating changed fields.

## Payment contract

| Property | Value |
|---|---|
| Protocol | x402 version 2, single-call `exact` |
| Network | X Layer mainnet, `eip155:196` |
| Token | USD₮0, six decimal places (wallet UI may show USDT) |
| Token contract | `0x779ded0c9e1022225f8e0630b35a9b54be713736` |
| Published recipient | `0x7766c4ab24a00832ea45afa9691106892d386a02` |
| Example prices | 10000–30000 token base units = 0.01–0.03 USD₮0 |

The live challenge is authoritative for the requested payment. The catalog's USD reference price is indicative; the example refuses a changed recipient/network/token and requires an explicit atomic-unit ceiling for paid use.

1. Send the intended POST without an authorization.
2. For HTTP 402, retain the raw `PAYMENT-REQUIRED` header. Decode base64/base64url only to inspect `x402Version`, `resource`, and `accepts`.
3. Confirm the exact resource URL, recipient, network, token, amount and input. Do not sign untrusted or changed terms.
4. After buyer authorization, pass the **unaltered raw header** to the official CLI:

   ```text
   onchainos payment pay --payload <raw-header-value> --selected-index 0
   ```

5. The CLI returns `header_name` and `authorization_header` (possibly under `data`). Replay the same method, URL and JSON body with `PAYMENT-SIGNATURE: <authorization_header>`.
6. Read the business result. If present, decode `PAYMENT-RESPONSE` for settlement information. A successful business response or receipt is not independent proof of on-chain finality; inspect its status/transaction and verify the chain when required.

Use the official wallet/CLI for signing; the examples do not implement cryptography or collect private keys. They require an interactive `PAY` confirmation and make only one signed replay. Do not put signatures in Issues, shell scripts, CI artifacts or Git commits. Do not commit wallet session files.

If signing succeeds but the replay times out, fails, or returns another 402, **do not automatically sign again**. Check wallet activity and any settlement transaction before deciding to obtain a fresh quote. A failed HTTP response alone does not prove a payment failed. Responses are not redirected by these examples, preventing a payment header from being forwarded elsewhere.

## HTTP responses

| Status | Meaning | Action |
|---|---|---|
| 200 | Free metadata/docs, or a delivered paid analysis depending on the endpoint | Inspect the payload and settlement response separately |
| 400 | Invalid input or JSON-RPC envelope sent to a REST route | Use `help`/`exampleBody` or free docs; do not pay for the bad request |
| 402 | Payment required, or authorization/settlement rejected | Without payment: inspect quote. After signing: inspect the error and check settlement before retrying |
| 405 | GET sent to an analysis route | Use POST with JSON; use free schema URLs to read docs |
| 503 | Required RPC/provider data unavailable | For an unsigned request, wait and retry later; this is not a reason to pay first |
| No HTTP status / timeout | A response was not received | Check connectivity. After a signed request, first establish whether it settled |

Do not confuse the payment challenge's `maxTimeoutSeconds` with your HTTP request timeout. The examples use a 20-second HTTP timeout and no automatic retries. Public API data and RPC availability can vary. Selected readiness-backed endpoints can return 503 before payment when required evidence is missing; this is not a guarantee that every downstream failure can be predicted before payment.

## Agent integration notes

Choose a service by its intended evidence, not merely by the score label. Keep the analyzed chain separate from the settlement chain. Supply all required metrics for `agent-counterparty`; its inputs are assertions from the caller, not independent reputation verification. Use caller-approved budgets, keep receipts privately, and handle missing/stale data explicitly.

For Claude, Codex or another tool-using agent, give it the [agent guide](../AGENTS.md) and [catalog](../catalog.json), or build your own REST tool adapter. No ready-to-install MCP server is included. Registering in other directories requires separate compatibility work and is not implied by publication on GitHub.

## Upstream documentation

- [Official Onchain OS CLI and skills](https://github.com/okx/onchainos-skills)
- [OKX A2MCP service guide](https://web3.okx.com/zh-hans/onchainos/dev-docs/okxai/howtomcp)
- [OKX buyer payment guide](https://web3.okx.com/zh-hans/onchainos/dev-docs/payments/payment-use-buyer)

The buyer guide includes testnet examples. QTrade endpoints in this repository use **mainnet**, not the testnet sample token/network.
