# Recover an unsigned request and check a payment reference

## Before signing

For discovery, POST JSON-RPC to `https://api.qtrade.top/mcp` with `Content-Type: application/json` and `Accept: application/json, text/event-stream`.

```json
{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
```

For analysis, POST the top-level exampleBody from catalog.json to the matching REST endpoint. For example, use the body for gap-reference at `/okx/gap/reference` without a JSON-RPC wrapper. After an unsigned 400, compare details and help.exampleBody with the intended inputs. Preserve the buyer's values. A 402 is a quote. Stop before signing.

## Convert a misplaced tools/call locally

From the repository root run `node --input-type=module` with the following JavaScript on standard input. This example simulates a caller that mistakenly wrapped a REST analysis in JSON-RPC. These five analysis names are not MCP discovery tools.

```js
import {readFileSync} from 'node:fs';
import {prepareRest,prepareBody} from './examples/javascript/prepare-rest.mjs';
const catalog = JSON.parse(readFileSync('catalog.json','utf8'));
for (const name of ['gap-reference','gap-net','quote-watch','budget-plan','budget-audit']) {
  const args = catalog.services.find(s=>s.id===name).exampleBody;
  console.log(name, prepareBody(name, {}).missing); // simulate empty REST input
  const draft = prepareRest({jsonrpc:'2.0',id:1,method:'tools/call',params:{name,arguments:args}});
  console.log(draft.url, Object.keys(draft.body));
}
```

For plain REST input use `prepareBody(name, args)` directly. On `missing_fields`, collect the listed values from the caller before building a new draft. Never invent a ledger, spending limit or previous attempt state.

Pass only unsigned input with no secrets. The helper checks the route and top-level keys, preserves values and reports missing fields without filling defaults. Review nested values against OpenAPI. It never sends a request or retries a payment.

## After a signed attempt

Keep delivery and funds separate. For QTrade exact EVM payments, run this offline on a redacted response summary. Never paste signed headers or credentials. Supply expectedNetwork from the approved request.

```js
function checkReference(expectedNetwork, scheme, response) {
  const result = action => ({action, autoRetry:false, fundsConfirmed:false});
  if (!['eip155:196','eip155:8453'].includes(expectedNetwork) ||
      scheme !== 'exact') return result('unsupported_context');
  if (!response || response.network !== expectedNetwork)
    return result('check_network_or_missing_response');
  if (response.success !== true) return result('reconcile_failed_or_pending');
  const ref = response.transaction;
  if (ref == null || ref === '') return result('reconcile_missing_reference');
  if (typeof ref !== 'string' || !/^0x[0-9a-fA-F]{64}$/.test(ref) || /^0x0{64}$/.test(ref))
    return result('review_reference');
  return result('verify_transfer_on_expected_chain');
}
console.log(checkReference('eip155:196','exact',{network:'eip155:196',success:true,transaction:''}));
```

An empty reference leaves the payment unresolved. A hash-shaped value is only a lookup candidate. Before recording settlement, independently match the final transfer to the order, network, token, recipient and amount. Avoid counting a transfer twice. If funds moved but delivery failed, recover the original delivery without paying again.
