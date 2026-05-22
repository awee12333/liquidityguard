from __future__ import annotations
import json
from .base import BaseAgent
from ..models import LiquidityPool, ILPrediction
from ..config import MODEL_DEFAULT

class ILPredictor(BaseAgent):
    name = "il_predictor"
    model = MODEL_DEFAULT
    system_prompt = """You are an impermanent loss prediction specialist. Predict IL for liquidity pools based on price volatility, correlation, and market conditions.

Return JSON: {"current_il_pct": float, "predicted_il_24h": float, "predicted_il_7d": float, "confidence": 0.0-1.0, "price_correlation": float}
"""
    async def predict(self, pool: LiquidityPool) -> ILPrediction:
        prompt = f"Predict IL for {pool.name}:\nDEX: {pool.dex}\nTokens: {pool.token_a}/{pool.token_b}\nTVL: ${pool.tvl_usd:,.0f}\nVolume 24h: ${pool.volume_24h:,.0f}\nPrice ratio: {pool.price_ratio}"
        response, usage = await self.call_llm(prompt)
        try:
            data = json.loads(response)
            return ILPrediction(pool_name=pool.name, **data)
        except (json.JSONDecodeError, KeyError, TypeError):
            return ILPrediction(pool_name=pool.name)
