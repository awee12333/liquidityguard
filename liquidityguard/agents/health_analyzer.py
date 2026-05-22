from __future__ import annotations
import json
from .base import BaseAgent
from ..models import LiquidityPool, ILPrediction
from ..config import MODEL_DEFAULT

class HealthAnalyzer(BaseAgent):
    name = "health_analyzer"
    model = MODEL_DEFAULT
    system_prompt = """You are a liquidity pool health analyst. Assess pool health based on TVL, volume, IL, and market conditions.

Return JSON: {"health_status": "critical|warning|healthy|optimal", "risk_factors": ["string"], "utilization_rate": float}
"""
    async def analyze(self, pool: LiquidityPool, il: ILPrediction) -> dict:
        prompt = f"Analyze health of {pool.name}:\nTVL: ${pool.tvl_usd:,.0f}\nVolume: ${pool.volume_24h:,.0f}\nFee: {pool.fee_tier}%\nCurrent IL: {il.current_il_pct:.2f}%\nPredicted 7d IL: {il.predicted_il_7d:.2f}%"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"health_status": "healthy", "risk_factors": [], "utilization_rate": 0.5}
