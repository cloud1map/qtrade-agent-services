# Base USDC integration

Use the [live Base catalog](https://api.qtrade.top/base/openapi.json) for available routes. Guard, perpetual costs, lending, portfolio, prediction markets, settlement, event gaps and quote checks share their input examples with the X Layer APIs. The analysis chain and payment network are independent.

This example uses only public data and makes no payment. It requires curl and jq.

```sh
url=https://api.qtrade.top/base/perp-impact
body=$(curl -fsS "$url" | jq -ce '.example') || exit 1
curl -sS -H 'Content-Type: application/json' --data "$body" "$url" | jq '{resource, accepts}'
```

GET returns instructions. An unsigned POST with a valid body returns HTTP 402. An empty object is for discovery only. Correct a 400 using the example and missing fields. Never pay for a probe.

Before any separately authorized purchase, verify the exact resource URL, Base mainnet `eip155:8453`, x402 v2 exact, USDC `0x833589fcd6edb6e08f4c7c32d4f71b54bda02913`, recipient `0x7766c4ab24a00832ea45afa9691106892d386a02` and six-decimal amount against the service price and buyer limit. Preserve Bazaar extensions. Never reuse X Layer signatures, automatically switch chains or repeat payment after a timeout or 409. Reconcile the original transaction first.
