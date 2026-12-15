# 18 additional hosted APIs

The existing 20 services have OKX IDs. These new REST endpoints are hosted directly. OKX listing review was pending on 2026-12-15 for Perp Costs #16514, Lending Stress #16515, Settlement Check #16516, Event Intelligence #16517 and Agent Portfolio #16518. Registration does not imply approval. All examples are unsigned. Example results below use caller-provided scenarios. They do not predict returns. Settlement queries use a historical public EVM transaction.

## Order Size Impact

POST /okx/perp/impact · 0.01 USDT per call

Estimate execution prices and spread costs from your snapshot. Supply bids descending and asks ascending as [price,base quantity], and sizes in base units.

~~~json
{
  "book": {
    "bids": [
      [
        99.99,
        10
      ]
    ],
    "asks": [
      [
        100.01,
        10
      ]
    ]
  },
  "sizes": [
    1,
    5
  ]
}
~~~

Sample result field

~~~json
{
  "sizes": [
    {
      "baseQty": 1,
      "mid": 100,
      "buy": 100.01,
      "sell": 99.99,
      "roundTripBps": 2.000000000001023
    },
    {
      "baseQty": 5,
      "mid": 100,
      "buy": 100.01,
      "sell": 99.99,
      "roundTripBps": 2.000000000001023
    }
  ],
  "excludes": "fees, latency and future book changes"
}
~~~

## Funding Persistence

POST /okx/perp/persistence · 0.01 USDT per call

Summarize consecutive settled funding in basis points. Supply oldest first with UTC epoch seconds and the expected fixed interval in hours.

~~~json
{
  "intervalHours": 8,
  "periods": [
    [
      1797235200,
      1
    ],
    [
      1797264000,
      -0.3
    ],
    [
      1797292800,
      0.6
    ]
  ]
}
~~~

Sample result field

~~~json
{
  "end": 1797292800,
  "flips": 2,
  "latestSignStreak": 1,
  "last24hBps": 1.2999999999999998,
  "last72hBps": null,
  "totalBps": 1.2999999999999998,
  "coverageHours": 24
}
~~~

## Carry Break-even

POST /okx/perp/carry · 0.02 USDT per call

Long spot and short linear perpetual. Supply equal base quantity, both books, per-fill fees in bps, assumed funding per period, periods and total borrow and adverse basis costs in bps of perp notional.

~~~json
{
  "spot": {
    "bids": [
      [
        99.99,
        10
      ]
    ],
    "asks": [
      [
        100.01,
        10
      ]
    ]
  },
  "perp": {
    "bids": [
      [
        100.01,
        8
      ]
    ],
    "asks": [
      [
        100.03,
        8
      ]
    ]
  },
  "qty": 2,
  "spotFeeBps": 4,
  "perpFeeBps": 2,
  "fundingBps": 1,
  "periods": 3,
  "borrowBps": 0,
  "basisLossBps": 0
}
~~~

Sample result field

~~~json
{
  "executionBps": 3.9992001599686313,
  "feeBps": 11.99840031993601,
  "breakEvenTotalBps": 15.99760047990464,
  "breakEvenPerPeriodBps": 5.332533493301547,
  "periodsAtFixedCosts": 16,
  "scenarioNetBps": -12.99760047990464,
  "reversedFundingNetBps": -18.99760047990464,
  "assumptions": "Same supplied books at exit, fixed notional and costs. Scenario only."
}
~~~

## Loan Health

POST /okx/lending/health · 0.01 USDT per call

Estimate weighted health factor. Supply same-block USD balances and effective liquidation thresholds (%) including any eMode adjustments. No live account query.

~~~json
{
  "block": 22000000,
  "collateral": [
    {
      "asset": "ETH",
      "usd": 2000,
      "thresholdPct": 80
    }
  ],
  "debts": [
    {
      "asset": "USDC",
      "usd": 1000
    }
  ]
}
~~~

Sample result field

~~~json
{
  "block": 22000000,
  "adjustedCollateralUsd": 1600,
  "debtUsd": 1000,
  "healthFactor": 1.6,
  "belowThreshold": false
}
~~~

## Collateral Drawdown

POST /okx/lending/drawdown · 0.01 USDT per call

Apply changePct to matching asset across debts and collateral. Supply same-block USD balances and effective liquidation thresholds (%) including any eMode adjustments. No live account query.

~~~json
{
  "block": 22000000,
  "collateral": [
    {
      "asset": "ETH",
      "usd": 2000,
      "thresholdPct": 80
    }
  ],
  "debts": [
    {
      "asset": "USDC",
      "usd": 1000
    }
  ],
  "asset": "ETH",
  "changePct": -30
}
~~~

Sample result field

~~~json
{
  "before": {
    "block": 22000000,
    "adjustedCollateralUsd": 1600,
    "debtUsd": 1000,
    "healthFactor": 1.6,
    "belowThreshold": false
  },
  "after": {
    "block": 22000000,
    "adjustedCollateralUsd": 1120,
    "debtUsd": 1000,
    "healthFactor": 1.12,
    "belowThreshold": false
  }
}
~~~

## Peg Stress

POST /okx/lending/depeg · 0.01 USDT per call

Apply changePct to matching asset across debts and collateral. Supply same-block USD balances and effective liquidation thresholds (%) including any eMode adjustments. No live account query.

~~~json
{
  "block": 22000000,
  "collateral": [
    {
      "asset": "ETH",
      "usd": 2000,
      "thresholdPct": 80
    }
  ],
  "debts": [
    {
      "asset": "USDC",
      "usd": 1000
    }
  ],
  "asset": "USDC",
  "changePct": 5
}
~~~

Sample result field

~~~json
{
  "before": {
    "block": 22000000,
    "adjustedCollateralUsd": 1600,
    "debtUsd": 1000,
    "healthFactor": 1.6,
    "belowThreshold": false
  },
  "after": {
    "block": 22000000,
    "adjustedCollateralUsd": 1600,
    "debtUsd": 1050,
    "healthFactor": 1.5238095238095237,
    "belowThreshold": false
  }
}
~~~

## Collateral Buffer

POST /okx/lending/buffer · 0.01 USDT per call

Estimate deposit or repayment to reach target health, ignoring caps and fees. Supply same-block USD balances and effective liquidation thresholds (%) including any eMode adjustments. No live account query.

~~~json
{
  "block": 22000000,
  "collateral": [
    {
      "asset": "ETH",
      "usd": 2000,
      "thresholdPct": 80
    }
  ],
  "debts": [
    {
      "asset": "USDC",
      "usd": 1000
    }
  ],
  "target": 2,
  "depositThresholdPct": 80
}
~~~

Sample result field

~~~json
{
  "block": 22000000,
  "adjustedCollateralUsd": 1600,
  "debtUsd": 1000,
  "healthFactor": 1.6,
  "belowThreshold": false,
  "additionalCollateralUsd": 500,
  "alternativeRepayUsd": 200
}
~~~

## Asset Concentration

POST /okx/portfolio/concentration · 0.01 USDT per call

Analyze supplied positive USD holdings across chains. Group by exact labels. Stablecoin flag supplied by caller. No look-through.

~~~json
{
  "positions": [
    {
      "asset": "ETH",
      "protocol": "wallet",
      "chain": "ethereum",
      "usd": 3000,
      "stable": false
    },
    {
      "asset": "USDT",
      "protocol": "aave",
      "chain": "base",
      "usd": 1000,
      "stable": true
    }
  ]
}
~~~

Sample result field

~~~json
{
  "total": 4000,
  "rows": [
    {
      "label": "ETH",
      "usd": 3000,
      "sharePct": 75
    },
    {
      "label": "USDT",
      "usd": 1000,
      "sharePct": 25
    }
  ],
  "exposurePct": 100,
  "hhi": 6250
}
~~~

## Stablecoin Exposure

POST /okx/portfolio/stable · 0.01 USDT per call

Analyze supplied positive USD holdings across chains. Group by exact labels. Stablecoin flag supplied by caller. No look-through.

~~~json
{
  "positions": [
    {
      "asset": "ETH",
      "protocol": "wallet",
      "chain": "ethereum",
      "usd": 3000,
      "stable": false
    },
    {
      "asset": "USDT",
      "protocol": "aave",
      "chain": "base",
      "usd": 1000,
      "stable": true
    }
  ]
}
~~~

Sample result field

~~~json
{
  "total": 4000,
  "rows": [
    {
      "label": "USDT",
      "usd": 1000,
      "sharePct": 25
    }
  ],
  "exposurePct": 25,
  "hhi": 625
}
~~~

## Protocol Exposure

POST /okx/portfolio/protocol · 0.01 USDT per call

Analyze supplied positive USD holdings across chains. Group by exact labels. Stablecoin flag supplied by caller. No look-through.

~~~json
{
  "positions": [
    {
      "asset": "ETH",
      "protocol": "wallet",
      "chain": "ethereum",
      "usd": 3000,
      "stable": false
    },
    {
      "asset": "USDT",
      "protocol": "aave",
      "chain": "base",
      "usd": 1000,
      "stable": true
    }
  ]
}
~~~

Sample result field

~~~json
{
  "total": 4000,
  "rows": [
    {
      "label": "wallet",
      "usd": 3000,
      "sharePct": 75
    },
    {
      "label": "aave",
      "usd": 1000,
      "sharePct": 25
    }
  ],
  "exposurePct": 100,
  "hhi": 6250
}
~~~

## Portfolio Stress

POST /okx/portfolio/stress · 0.01 USDT per call

Analyze supplied positive USD holdings across chains. Group by exact labels. Apply asset shocks in percent. Unspecified assets stay flat.

~~~json
{
  "positions": [
    {
      "asset": "ETH",
      "protocol": "wallet",
      "chain": "ethereum",
      "usd": 3000,
      "stable": false
    },
    {
      "asset": "USDT",
      "protocol": "aave",
      "chain": "base",
      "usd": 1000,
      "stable": true
    }
  ],
  "shocks": [
    {
      "asset": "ETH",
      "pct": -20
    }
  ]
}
~~~

Sample result field

~~~json
{
  "total": 4000,
  "deltaUsd": -600,
  "afterUsd": 3400,
  "deltaPct": -0.15
}
~~~

## Resolution Evidence

POST /okx/prediction/rules · 0.01 USDT per call

Extract matching English or Chinese rule excerpts with keyword heuristics. No external verification or outcome forecast.

~~~json
{
  "text": "Official source: https://example.com/notice by 2027-01-01 12:00 UTC. Otherwise credible reporting may be used."
}
~~~

Sample result field

~~~json
{
  "sources": [
    "Official source: https://example.com/notice by 2027-01-01 12:00 UTC."
  ],
  "dates": [
    "Official source: https://example.com/notice by 2027-01-01 12:00 UTC."
  ],
  "timezone": [
    "Official source: https://example.com/notice by 2027-01-01 12:00 UTC."
  ],
  "fallback": [
    "Otherwise credible reporting may be used."
  ]
}
~~~

## Rule Ambiguity

POST /okx/prediction/ambiguity · 0.01 USDT per call

Extract matching English or Chinese rule excerpts with keyword heuristics. No external verification or outcome forecast.

~~~json
{
  "text": "Official source: https://example.com/notice by 2027-01-01 12:00 UTC. Otherwise credible reporting may be used."
}
~~~

Sample result field

~~~json
{
  "reviewFallback": [
    "Otherwise credible reporting may be used."
  ],
  "missingMarkers": []
}
~~~

## Exit Liquidity

POST /okx/prediction/exit · 0.01 USDT per call

Estimate proceeds from descending [price, shares] bids with a flat fee in bps. Binary contracts priced in (0,1].

~~~json
{
  "bids": [
    [
      0.6,
      10
    ],
    [
      0.55,
      20
    ]
  ],
  "shares": 15,
  "feeBps": 5
}
~~~

Sample result field

~~~json
{
  "avg": 0.5833333333333334,
  "netProceeds": 8.745625,
  "impactPct": 2.777777777777768
}
~~~

## Event Comparison

POST /okx/prediction/compare · 0.01 USDT per call

Compare two caller-selected binary events. Compare price points and rule evidence without assuming equivalence.

~~~json
{
  "a": {
    "text": "Official source: https://example.com/notice by 2027-01-01 12:00 UTC. Otherwise credible reporting may be used.",
    "price": 0.6
  },
  "b": {
    "text": "By 2027-01-02 12:00 UTC per official source.",
    "price": 0.55
  }
}
~~~

Sample result field

~~~json
{
  "spreadPoints": 4.999999999999993,
  "identicalText": false,
  "a": {
    "sources": [
      "Official source: https://example.com/notice by 2027-01-01 12:00 UTC."
    ],
    "dates": [
      "Official source: https://example.com/notice by 2027-01-01 12:00 UTC."
    ],
    "timezone": [
      "Official source: https://example.com/notice by 2027-01-01 12:00 UTC."
    ],
    "fallback": [
      "Otherwise credible reporting may be used."
    ]
  },
  "b": {
    "sources": [
      "By 2027-01-02 12:00 UTC per official source."
    ],
    "dates": [
      "By 2027-01-02 12:00 UTC per official source."
    ],
    "timezone": [
      "By 2027-01-02 12:00 UTC per official source."
    ],
    "fallback": []
  }
}
~~~

## Transaction Receipt

POST /okx/settlement/receipt · 0.01 USDT per call

Read a mined EVM receipt and confirmation count. Missing receipts return 503 without payment. Does not establish delivery.

~~~json
{
  "chain": "xlayer",
  "hash": "0x69357eb720e8bf7545f0af8cb534b3921ebb323deded21ebea48cc9ea8adbea7"
}
~~~

## Token Transfer Match

POST /okx/settlement/transfer · 0.01 USDT per call

Compare ERC20 Transfer logs with exact contract, recipient and atomic amount. No proof of order attribution or token legitimacy.

~~~json
{
  "chain": "xlayer",
  "hash": "0x69357eb720e8bf7545f0af8cb534b3921ebb323deded21ebea48cc9ea8adbea7",
  "token": "0x779ded0c9e1022225f8e0630b35a9b54be713736",
  "recipient": "0x9Da1F5318A45048A41B851385256B698AeA11fca",
  "amount": "10000"
}
~~~

## Timeout Reconciliation

POST /okx/settlement/timeout · 0.01 USDT per call

Check a delayed transaction against a requested confirmation count. Unknown hash returns 503 before payment. Never automatically rebroadcast.

~~~json
{
  "chain": "xlayer",
  "hash": "0x69357eb720e8bf7545f0af8cb534b3921ebb323deded21ebea48cc9ea8adbea7",
  "minConfirmations": 12
}
~~~
