import pytest, json, httpx, respx
from liquidityguard.agents.il_predictor import ILPredictor
from liquidityguard.agents.health_analyzer import HealthAnalyzer
from liquidityguard.agents.rebalance_advisor import RebalanceAdvisor
from liquidityguard.token_tracker import TokenTracker
from liquidityguard.models import LiquidityPool, ILPrediction

MOCK_IL = {"choices":[{"message":{"content":json.dumps({"current_il_pct":1.2,"predicted_il_24h":1.5,"predicted_il_7d":3.2,"confidence":0.8,"price_correlation":0.65})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}
MOCK_HEALTH = {"choices":[{"message":{"content":json.dumps({"health_status":"healthy","risk_factors":["High IL exposure"],"utilization_rate":0.7})}}],"usage":{"prompt_tokens":500,"completion_tokens":100}}
MOCK_REBALANCE = {"choices":[{"message":{"content":json.dumps({"rebalance_needed":False,"suggestion":"Hold position","urgency":"monitor","expected_improvement_pct":0.5})}}],"usage":{"prompt_tokens":600,"completion_tokens":120}}

@pytest.fixture
def tracker(db_path): return TokenTracker("test", db_path)
@pytest.fixture
def pool(): return LiquidityPool(name="ETH/USDC", dex="Uniswap", token_a="ETH", token_b="USDC", tvl_usd=450000000, volume_24h=120000000)

@pytest.mark.asyncio
class TestILPredictor:
    @respx.mock
    async def test_predict(self, tracker, pool):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_IL))
        agent = ILPredictor(tracker=tracker)
        result = await agent.predict(pool)
        await agent.close()
        assert result.predicted_il_7d == 3.2

@pytest.mark.asyncio
class TestHealthAnalyzer:
    @respx.mock
    async def test_analyze(self, tracker, pool):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_HEALTH))
        agent = HealthAnalyzer(tracker=tracker)
        il = ILPrediction(pool_name="ETH/USDC", current_il_pct=1.2, predicted_il_7d=3.2)
        result = await agent.analyze(pool, il)
        await agent.close()
        assert result["health_status"] == "healthy"

@pytest.mark.asyncio
class TestRebalanceAdvisor:
    @respx.mock
    async def test_advise(self, tracker, pool):
        respx.post("https://api.xiaomimimo.com/v1/chat/completions").mock(return_value=httpx.Response(200, json=MOCK_REBALANCE))
        agent = RebalanceAdvisor(tracker=tracker)
        il = ILPrediction(pool_name="ETH/USDC", current_il_pct=1.2, predicted_il_7d=3.2)
        result = await agent.advise(pool, il, {"health_status": "healthy"})
        await agent.close()
        assert result["rebalance_needed"] == False
