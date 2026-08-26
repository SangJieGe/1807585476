from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskInput:
    equity_usdt: float
    risk_pct: float
    entry_price: float
    stop_price: float
    leverage: float
    side: str
    target_adverse_move_pct: float | None = None


def calculate_risk(x: RiskInput) -> dict:
    if x.equity_usdt <= 0:
        raise ValueError("equity_usdt must be > 0")
    if not 0 < x.risk_pct <= 100:
        raise ValueError("risk_pct must be in (0, 100]")
    if x.entry_price <= 0 or x.stop_price <= 0:
        raise ValueError("entry_price and stop_price must be > 0")
    if x.leverage <= 0:
        raise ValueError("leverage must be > 0")
    if x.side not in {"long", "short"}:
        raise ValueError("side must be long or short")

    stop_distance = abs(x.entry_price - x.stop_price)
    if stop_distance == 0:
        raise ValueError("entry_price and stop_price must differ")

    # Directional sanity check: stop must be adverse to the position.
    if x.side == "long" and x.stop_price >= x.entry_price:
        raise ValueError("long stop_price must be below entry_price")
    if x.side == "short" and x.stop_price <= x.entry_price:
        raise ValueError("short stop_price must be above entry_price")

    risk_budget = x.equity_usdt * x.risk_pct / 100.0
    quantity = risk_budget / stop_distance
    notional = quantity * x.entry_price
    initial_margin = notional / x.leverage
    stop_distance_pct = stop_distance / x.entry_price * 100.0

    target = x.target_adverse_move_pct
    extra_margin = None
    if target is not None:
        if not 0 < target < 100:
            raise ValueError("target_adverse_move_pct must be in (0, 100)")
        adverse_loss = notional * target / 100.0
        extra_margin = max(0.0, adverse_loss - x.equity_usdt + initial_margin)

    # Generic isolated-margin liquidation estimate. This is intentionally
    # labeled an estimate because exchanges use instrument-specific MMR,
    # fees, funding, and liquidation-price formulas.
    generic_liq_buffer_pct = 100.0 / x.leverage
    if x.side == "long":
        estimated_liq_price = x.entry_price * (1 - generic_liq_buffer_pct / 100.0)
    else:
        estimated_liq_price = x.entry_price * (1 + generic_liq_buffer_pct / 100.0)

    return {
        "risk_budget_usdt": round(risk_budget, 8),
        "quantity": round(quantity, 8),
        "position_notional_usdt": round(notional, 8),
        "initial_margin_usdt": round(initial_margin, 8),
        "stop_distance_price": round(stop_distance, 8),
        "stop_distance_pct": round(stop_distance_pct, 8),
        "estimated_liquidation_price": round(estimated_liq_price, 8),
        "liquidation_estimate_warning": "Generic estimate only; exchange-specific MMR, fees and funding are not included.",
        "extra_margin_for_target_move_usdt": None if extra_margin is None else round(extra_margin, 8),
    }
