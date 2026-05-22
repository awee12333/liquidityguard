# LiquidityGuard

## Domain
DeFi Liquidity

## Description
Liquidity pool monitoring, impermanent loss prediction, and rug pull detection

## Multi-Agent Architecture
- Agent 1: Pool Scanner
- Agent 2: IL Predictor
- Agent 3: Rug Pull Detector
- Agent 4: Alert Manager

## Target Token Consumption
~3M/day

## MiMo API Integration
- Model: mimo-v2.5 (or mimo-100t)
- Endpoint: OpenAI-compatible (https://platform.xiaomimimo.com/v1/chat/completions)
- Pattern: Multi-agent pipeline with token tracking

## Key Patterns (from successful repos)
1. Deterministic + LLM hybrid (verified facts → LLM reasoning)
2. Pydantic models for type safety
3. SQLite token tracking
4. CLI + Web dashboard
5. Async pipeline with retry logic
6. Comprehensive test suite
7. Proof bundle (screenshots, reports)
