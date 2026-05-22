import pytest, json, httpx, respx
from liquidityguard.pipeline import LiquidityPipeline
MOCK = {"choices":[{"message":{"content":json.dumps({"current_il_pct":1.0,"predicted_il_24h":1.5,"predicted_il_7d":2.8,"confidence":0.8,"price_correlation":0.6,"health_status":"healthy","risk_factors":[],"utilization_rate":0.7,"rebalance_needed":False,"suggestion":"Hold","urgency":"none","expected_improvement_pct":0})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}
@pytest.mark.asyncio
class TestPipeline:
    @respx.mock
    async def test_analyze_pool(self, db_path):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK))
        pipeline = LiquidityPipeline(db_path=db_path)
        result = await pipeline.analyze_pool("ETH/USDC 0.3%")
        assert result.pool_name == "ETH/USDC 0.3%"
    @respx.mock
    async def test_unknown_pool(self, db_path):
        pipeline = LiquidityPipeline(db_path=db_path)
        result = await pipeline.analyze_pool("FAKE/POOL")
        assert "Unknown" in result.summary
