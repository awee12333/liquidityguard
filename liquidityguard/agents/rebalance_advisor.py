from __future__ import annotations
import json
from .base import BaseAgent
from ..models import LiquidityPool, ILPrediction
from ..config import MODEL_DEEP

class RebalanceAdvisor(BaseAgent):
    name = "rebalance_advisor"
    model = MODEL_DEEP
    system_prompt = """You are a liquidity position rebalancing advisor. Recommend whether to rebalance, withdraw, or hold based on IL predictions and market outlook.

Return JSON: {"rebalance_needed": bool, "suggestion": "string", "urgency": "immediate|soon|monitor|none", "expected_improvement_pct": float}
"""
    async def advise(self, pool: LiquidityPool, il: ILPrediction, health: dict) -> dict:
        prompt = f"Advise on {pool.name}:\nHealth: {health.get('health_status')}\nCurrent IL: {il.current_il_pct:.2f}%\n7d IL: {il.predicted_il_7d:.2f}%\nRisks: {health.get('risk_factors', [])}"
        response, usage = await self.call_llm(prompt)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"rebalance_needed": False, "suggestion": "Hold", "urgency": "none", "expected_improvement_pct": 0}
