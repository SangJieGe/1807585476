from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from risk_engine import RiskInput, calculate_risk

app = FastAPI(title="Perp Risk Engine", version="0.1.0")


class RiskRequest(BaseModel):
    equity_usdt: float = Field(gt=0)
    risk_pct: float = Field(gt=0, le=100)
    entry_price: float = Field(gt=0)
    stop_price: float = Field(gt=0)
    leverage: float = Field(gt=0)
    side: str
    target_adverse_move_pct: float | None = Field(default=None, gt=0, lt=100)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/v1/perp/risk")
def risk(req: RiskRequest):
    try:
        return calculate_risk(RiskInput(**req.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
