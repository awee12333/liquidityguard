# 💧 LiquidityGuard

**Predict the loss before the loss predicts you.**

Multi-agent liquidity pool monitoring with IL prediction, health analysis, and rebalance recommendations. Powered by MiMo API.

## Architecture
```
Pool Data → [1. PoolMonitor] → [2. ILPredictor] → [3. HealthAnalyzer]    ─┐
              (Deterministic)    (LLM: mimo-v2.5)  [4. RebalanceAdvisor]  ─┘ (parallel)
                                                    (LLM: mimo-v2.5pro)
```

| Agent | Type | Model | Purpose |
|-------|------|-------|---------|
| Pool Monitor | Deterministic | — | Track pool metrics (TVL, volume, fees) |
| IL Predictor | LLM | mimo-v2.5 | Predict impermanent loss 24h/7d |
| Health Analyzer | LLM | mimo-v2.5 | Assess pool health and risk factors |
| Rebalance Advisor | LLM | mimo-v2.5pro | Recommend rebalance strategies |

**Token target:** ~8M tokens/day

## Quick Start
```bash
uv venv .venv && source .venv/bin/activate && uv pip install -e ".[dev]"
export MIMO_API_KEY="your-key"
liquidityguard analyze "ETH/USDC 0.3%"
liquidityguard pools
uvicorn liquidityguard.api.app:app --port 8000
```
### Frontend
```bash
cd frontend && npm install && npm run dev
```
## License
Apache 2.0
