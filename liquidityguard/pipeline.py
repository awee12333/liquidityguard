from __future__ import annotations
import asyncio, uuid, json
from .agents.pool_monitor import PoolMonitor
from .agents.il_predictor import ILPredictor
from .agents.health_analyzer import HealthAnalyzer
from .agents.rebalance_advisor import RebalanceAdvisor
from .token_tracker import TokenTracker
from .models import PoolAnalysis, ILPrediction
from .db import get_db

class LiquidityPipeline:
    def __init__(self, db_path: str | None = None):
        self.run_id = uuid.uuid4().hex[:16]
        self.db_path = db_path
        self.tracker = TokenTracker(self.run_id, db_path)

    async def analyze_pool(self, pool_name: str) -> PoolAnalysis:
        monitor = PoolMonitor()
        pool = monitor.get_pool(pool_name)
        if not pool:
            return PoolAnalysis(pool_name=pool_name, summary=f"Unknown pool: {pool_name}")

        # Stage 1: IL Prediction (LLM)
        predictor = ILPredictor(tracker=self.tracker)
        try:
            il = await predictor.predict(pool)
        finally:
            await predictor.close()

        # Stage 2: Health + Rebalance (parallel LLM)
        health_agent = HealthAnalyzer(tracker=self.tracker)
        rebalance_agent = RebalanceAdvisor(tracker=self.tracker)
        try:
            health, rebalance = await asyncio.gather(
                health_agent.analyze(pool, il),
                rebalance_agent.advise(pool, il, {}),
                return_exceptions=True,
            )
            if isinstance(health, Exception): health = {"health_status": "healthy", "risk_factors": []}
            if isinstance(rebalance, Exception): rebalance = {"rebalance_needed": False, "suggestion": "Error"}
        finally:
            await health_agent.close(); await rebalance_agent.close()

        analysis = PoolAnalysis(
            run_id=self.run_id, pool_name=pool_name,
            health_status=health.get("health_status", "healthy"),
            il_prediction=il, rebalance_needed=rebalance.get("rebalance_needed", False),
            rebalance_suggestion=rebalance.get("suggestion", ""),
            risk_factors=health.get("risk_factors", []),
            summary=f"{pool_name}: {health.get('health_status', 'unknown')} | IL 7d: {il.predicted_il_7d:.2f}%",
        )
        self._persist(analysis)
        return analysis

    def _persist(self, analysis: PoolAnalysis):
        conn = get_db(self.db_path)
        conn.execute("INSERT OR REPLACE INTO analyses (run_id,pool_name,health_status,rebalance_needed,summary) VALUES (?,?,?,?,?)",
            (analysis.run_id, analysis.pool_name, analysis.health_status, int(analysis.rebalance_needed), analysis.summary))
        conn.commit()
