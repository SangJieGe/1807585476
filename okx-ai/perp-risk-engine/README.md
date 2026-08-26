# Perp Risk Engine

A deterministic, non-custodial perpetual-futures risk calculator designed as an Agent-facing microservice.

## MVP

Given account equity, risk budget, entry, stop-loss, leverage, and side, calculate:

- maximum loss budget
- position notional
- base margin
- stop-loss distance
- maximum quantity
- required margin
- liquidation-buffer estimate
- additional margin required to survive a target adverse move

The engine does **not** place trades, access wallets, or provide directional trading advice.

## Core endpoint

`POST /v1/perp/risk`

Example request:

```json
{
  "equity_usdt": 1000,
  "risk_pct": 1,
  "entry_price": 100000,
  "stop_price": 98000,
  "leverage": 20,
  "side": "long"
}
```

The first release intentionally uses deterministic formulas and clearly labels liquidation as an estimate. Exchange-specific liquidation rules should be added as adapters rather than pretending one generic formula is exact for every venue.

## Pricing target

Initial OKX.AI A2MCP price target: **0.02 USDT per risk calculation**.

This is deliberately low because the product is intended to be called repeatedly by trading Agents.
