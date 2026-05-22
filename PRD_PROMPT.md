# PRD: LiquidityGuard

## Project Info
- **Name**: LiquidityGuard
- **Domain**: DeFi Liquidity
- **Description**: Liquidity pool monitoring, impermanent loss prediction, and rug pull detection
- **Target Token Consumption**: 3M/day

## Problem
Liquidity providers face impermanent loss and rug pulls. No predictive tools exist.

## Target Users
Liquidity providers, yield farmers, LP managers

## Key Differentiator
Predictive IL analysis vs reactive monitoring

## Multi-Agent Architecture
- **Pool Scanner** (deterministic): Monitors liquidity pool health
- **IL Predictor** (llm): Predicts impermanent loss scenarios
- **Rug Pull Detector** (llm): Detects rug pull warning signs
- **Alert Manager** (llm): Manages and dispatches alerts

## Instructions
Generate a comprehensive Product Requirements Document (PRD) for this MiMo 100T Grant project.

The PRD should include:
1. **Executive Summary** - Project name, tagline, one-line description, target token consumption, key differentiator
2. **Problem Statement** - Detailed problem, target user, current limitations
3. **Architecture Design** - Multi-agent pipeline diagram (ASCII), agent roles, data flow, error handling
4. **Agent Specifications** - For each agent: name, purpose, input/output models (Pydantic), token consumption estimate, system prompt outline
5. **Token Consumption Plan** - Per-agent breakdown, daily/weekly/monthly projections, scaling strategy
6. **Technical Stack** - Python 3.10+, MiMo API (OpenAI-compatible), SQLite, Click+Rich CLI, FastAPI+SPA, pytest
7. **Implementation Roadmap** - 4 phases from MVP to production
8. **Success Metrics** - Token targets, accuracy benchmarks, user metrics
9. **Risk Mitigation** - Technical risks, API dependencies, scaling challenges
10. **Grant Application Narrative** - Why this deserves MiMo tokens, ecosystem benefits, long-term vision

## Reference Patterns (from successful repos)
- **Deterministic + LLM hybrid**: Use deterministic agents for verified facts, LLM agents for reasoning
- **Pydantic models**: Type-safe data contracts between agents
- **SQLite tracking**: Per-agent, per-day, per-run token tracking
- **Async pipeline**: Retry logic, timeout management, graceful shutdown
- **CLI + Web**: Click+Rich CLI, FastAPI+SPA or Flask dashboard
- **Test suite**: pytest with mocked transports, no network dependency

## MiMo API Details
- **Endpoint**: https://platform.xiaomimimo.com/v1/chat/completions (OpenAI-compatible)
- **Model**: mimo-v2.5 or mimo-100t
- **Client**: openai.OpenAI or httpx with retry logic
- **Token tracking**: Log every call to SQLite with prompt_tokens, completion_tokens, agent, model

Write the PRD as a well-structured Markdown file. Be specific with numbers and estimates.
