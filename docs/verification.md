# Publication verification — 2026-10-23

This records the scope of the checks used for the first public release. It is a dated snapshot, not a service-level guarantee or a live status monitor.

| Check | Result |
|---|---|
| Marketplace state queried with the official CLI | Guard #3884, Market Pulse #5578, DeFi Intelligence #5570 all listed |
| Published service mapping | Six Guard, eight Market Pulse, six DeFi services matched by name and endpoint; preflight retains a legacy route |
| Live documentation | All 20 free parameter documents retrieved; catalog/examples generated from public fields only |
| Unpaid POST with documented example inputs | All 20 returned HTTP 402 and a `PAYMENT-REQUIRED` header |
| Payment terms | Resource URL, X Layer network, recipient, token and amounts matched the published catalog |
| Python example against the live URL service | HTTP 402, quote displayed, no wallet access or payment; Windows redirected UTF-8 output verified |
| JavaScript examples against live market and protocol-health services | HTTP 402, quotes displayed, no wallet access or payment |
| Offline Python checks | Eight tests: quote integrity/limit, unchanged replay/no retry, no-payment default, bad input, CLI output, redirect refusal, catalog consistency |
| Offline JavaScript checks | Seven tests: quote integrity/limit, unchanged replay/no retry, no-payment default, bad input, redirect refusal, catalog consistency |

The 20 client-side probes took approximately 4.6–7.1 seconds each in this network environment, including connection overhead. These measurements do not establish backend processing latency or a response-time SLA.

**No real-money purchase was made for this publication.** Signing and replay behavior were checked with offline mocks; current paid delivery and on-chain final settlement were not tested end-to-end. A quote alone does not prove a completed paid analysis. The offline tests need no wallet credentials.

Only the independently created client/documentation directory is published. Backend source, environment configuration, private deployment material, wallet history and operational logs are excluded. No marketplace service definitions or production deployments were changed as part of this release.
