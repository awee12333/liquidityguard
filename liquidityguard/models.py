from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime
import uuid

HealthStatus = Literal["critical", "warning", "healthy", "optimal"]

class LiquidityPool(BaseModel):
    name: str
    dex: str
    token_a: str
    token_b: str
    tvl_usd: float = 0.0
    volume_24h: float = 0.0
    fee_tier: float = 0.3  # %
    price_ratio: float = 1.0

class ILPrediction(BaseModel):
    pool_name: str
    current_il_pct: float = 0.0
    predicted_il_24h: float = 0.0
    predicted_il_7d: float = 0.0
    confidence: float = 0.8
    price_correlation: float = 0.0

class PoolAnalysis(BaseModel):
    run_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:16])
    pool_name: str
    health_status: HealthStatus = "healthy"
    il_prediction: ILPrediction | None = None
    rebalance_needed: bool = False
    rebalance_suggestion: str = ""
    risk_factors: list[str] = []
    summary: str = ""
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TokenUsage(BaseModel):
    agent_name: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    model: str = ""
