# LiquidityGuard — Product Requirements Document

**Version:** 1.0
**Date:** 2026-05-22
**Status:** Draft for MiMo 100T Grant Application
**Target Token Consumption:** 3,000,000 tokens/day

---

## 1. Executive Summary

| Field | Value |
|---|---|
| **Project Name** | LiquidityGuard |
| **Tagline** | *Predict the loss before the loss predicts you.* |
| **One-line Description** | A multi-agent system for predictive impermanent loss analysis, rug pull detection, and real-time liquidity pool health monitoring across DeFi protocols. |
| **Domain** | DeFi Liquidity / Risk Management |
| **Target Daily Token Consumption** | 3M tokens/day (≈ 90M/month, 1.1B/year) |
| **Key Differentiator** | **Predictive** IL analysis (forecasted loss curves under volatility scenarios) vs. industry-standard **reactive** monitoring (which only reports loss after it happens). |
| **Primary Stack** | Python 3.10+, MiMo API (OpenAI-compatible), SQLite, Click+Rich CLI, FastAPI+SPA, pytest |

LiquidityGuard runs four cooperating agents — one deterministic scanner and three LLM reasoners — to give liquidity providers a 24/7 risk co-pilot. The deterministic Pool Scanner anchors the system in verified on-chain truth; the LLM agents provide reasoning, pattern matching, and natural-language alerting on top of that ground truth.

---

## 2. Problem Statement

### 2.1 The Problem

Liquidity providers (LPs) in automated market makers (AMMs) face two compounding losses that are difficult to anticipate:

1. **Impermanent Loss (IL)** — When the price ratio of pooled tokens diverges from the entry ratio, LPs receive less value than if they had simply held the underlying tokens. IL is mathematically deterministic given price movement, but **predicting future price movement** is the hard part.
2. **Rug Pulls** — Malicious developers withdraw all liquidity (or exploit minting / fee privileges) and disappear with LP funds. According to Chainalysis, rug pulls accounted for over $2.8B in DeFi losses across 2021–2024 cycles.

Existing tools (DeBank, Zapper, APY.vision, RugDoc) are **reactive**: they tell you what already happened. By the time a dashboard shows IL of -12% or a rug pull warning, the LP's capital is already impaired.

### 2.2 Target Users

| Persona | Pain Point | LiquidityGuard Value |
|---|---|---|
| **Retail LPs** | Don't understand IL math; chase APY without modeling downside. | Plain-language IL forecasts with scenario sliders. |
| **Yield Farmers** | Hop pools weekly; need fast triage of new opportunities. | One-shot pool risk score before depositing. |
| **LP Fund Managers** | Manage 7–9 figure pool positions across protocols. | Continuous monitoring + webhook alerts + audit trail. |
| **DAO Treasurers** | Hold protocol-owned liquidity; accountable to token holders. | Compliance-grade reporting + rug pull early warning. |

### 2.3 Current Tooling Limitations

- **Static APY displays** — show historical yield, ignore volatility-adjusted returns.
- **No predictive IL** — no tool simulates IL under user-chosen volatility regimes.
- **Manual rug pull research** — users must read contracts, check team docs, scan socials.
- **Alert fatigue** — generic Etherscan/Discord alerts lack context and prioritization.
- **No cross-tool reasoning** — separate dashboards for prices, contracts, social signals.

---

## 3. Architecture Design

### 3.1 Multi-Agent Pipeline

```
                     ┌──────────────────────────────────────────────┐
                     │              LiquidityGuard Core             │
                     └──────────────────────────────────────────────┘

  On-chain RPC ──▶ ┌───────────────────┐
  DEX subgraphs    │ 1. Pool Scanner   │ (deterministic, no LLM)
  Price oracles    │   - reads chain   │ ─────────┐
                   │   - computes TVL  │          │
                   │   - reserve ratio │          ▼
                   └───────────────────┘   PoolSnapshot
                                                  │
                            ┌─────────────────────┼─────────────────────┐
                            ▼                     ▼                     ▼
                  ┌───────────────────┐ ┌───────────────────┐ ┌───────────────────┐
                  │ 2. IL Predictor   │ │ 3. Rug Pull       │ │ (parallel fan-out)│
                  │    (LLM)          │ │    Detector (LLM) │ │                   │
                  │ - vol regimes     │ │ - contract heur.  │ │                   │
                  │ - 24h/7d/30d IL   │ │ - holder concen.  │ │                   │
                  │ - confidence band │ │ - team signals    │ │                   │
                  └───────────────────┘ └───────────────────┘ └───────────────────┘
                            │                     │
                            └──────────┬──────────┘
                                       ▼
                            ┌───────────────────┐
                            │ 4. Alert Manager  │ (LLM)
                            │  - dedupe         │
                            │  - prioritize     │
                            │  - format         │
                            │  - dispatch       │
                            └───────────────────┘
                                       │
            ┌──────────────────────────┼──────────────────────────┐
            ▼                          ▼                          ▼
       Webhook out               CLI (Rich TUI)              Web UI (SPA)
       (Discord/Slack/           - live dashboard            - portfolio view
        Telegram)                - per-pool drilldown        - historical charts
```

### 3.2 Agent Roles

| # | Agent | Type | Cadence | Purpose |
|---|---|---|---|---|
| 1 | Pool Scanner | Deterministic | 60s | Pulls reserve, TVL, fee, holder data; emits `PoolSnapshot`. |
| 2 | IL Predictor | LLM | On snapshot delta | Forecasts IL across volatility scenarios. |
| 3 | Rug Pull Detector | LLM | On snapshot + every 6h | Scores rug pull risk on a 0–100 scale. |
| 4 | Alert Manager | LLM | On any agent output | Dedupes, prioritizes, formats, dispatches. |

### 3.3 Data Flow

1. **Scheduler** (APScheduler) ticks every 60 seconds.
2. **Pool Scanner** queries on-chain RPC + DEX subgraphs → writes `PoolSnapshot` to SQLite.
3. **Diff detector** compares latest snapshot against the last persisted snapshot for that pool.
4. If material change (TVL ±2%, reserve drift ±1%, new holder >0.5% supply, contract event), fan out to LLM agents.
5. LLM agents read snapshot + recent history, return Pydantic-validated outputs.
6. **Alert Manager** ingests all agent outputs, applies dedup/priority rules, dispatches.
7. All token usage logged to SQLite (`token_usage` table) per call.

### 3.4 Error Handling

| Failure Mode | Strategy |
|---|---|
| RPC node timeout | Retry with exponential backoff; failover to next node in pool. |
| LLM rate limit | Token-bucket limiter (configurable); requeue with jitter. |
| LLM malformed JSON | Re-prompt once with strict schema reminder; if still bad, fall back to deterministic risk score and emit `parse_error` event. |
| LLM hallucinated pool address | Validate every address against scanner output; reject mismatches. |
| Webhook delivery failure | 3 retries with backoff; persist to `failed_alerts`, surface in CLI. |
| SQLite lock | WAL mode + connection pool; bounded queue for writes. |
| Graceful shutdown | SIGTERM → drain queue → flush token usage → close DB. |

---

## 4. Agent Specifications

### 4.1 Agent 1 — Pool Scanner (deterministic)

**Purpose:** Establish ground truth. No LLM calls. This is the system's anchor against hallucination.

**Input model:**
```python
class ScanRequest(BaseModel):
    chain: Literal["ethereum", "arbitrum", "base", "polygon", "bsc"]
    pool_address: str = Field(pattern=r"^0x[a-fA-F0-9]{40}$")
    protocol: Literal["uniswap_v2", "uniswap_v3", "curve", "balancer", "sushiswap"]
```

**Output model:**
```python
class PoolSnapshot(BaseModel):
    pool_address: str
    chain: str
    protocol: str
    timestamp: datetime
    token0_symbol: str
    token1_symbol: str
    token0_reserve: Decimal
    token1_reserve: Decimal
    tvl_usd: Decimal
    fee_tier_bps: int
    volume_24h_usd: Decimal
    holder_count: int
    top10_holder_share: float = Field(ge=0, le=1)
    liquidity_locked: bool
    contract_verified: bool
    contract_age_days: int
    raw_chain_data: dict  # for downstream LLM context
```

**Token consumption:** 0 (deterministic).

---

### 4.2 Agent 2 — IL Predictor (LLM)

**Purpose:** Forecast impermanent loss across plausible volatility scenarios over 24h / 7d / 30d horizons.

**Input model:** `PoolSnapshot` + `IL_Context` (last 30 days of price/vol).

**Output model:**
```python
class ILScenario(BaseModel):
    horizon: Literal["24h", "7d", "30d"]
    vol_regime: Literal["low", "median", "high", "tail"]
    expected_il_pct: float        # negative = loss
    expected_fees_pct: float      # offsetting income
    net_pnl_pct: float
    confidence: float = Field(ge=0, le=1)
    reasoning: str

class ILForecast(BaseModel):
    pool_address: str
    timestamp: datetime
    scenarios: list[ILScenario]   # 3 horizons × 4 regimes = 12 entries
    summary: str                  # 1-2 sentence headline
    recommended_action: Literal["enter", "hold", "reduce", "exit"]
```

**Token consumption per call:** ~3,000 prompt + ~1,200 completion = **~4,200 tokens**.

**System prompt outline:**
- Role: quantitative risk analyst specialized in AMM mechanics.
- Constraints: never invent reserves; ground every claim in `PoolSnapshot.raw_chain_data`.
- Method: compute IL = `2·sqrt(p) / (1+p) − 1` for price ratio `p`; combine with provided vol distribution; cross-check against fee income.
- Output: strict JSON matching `ILForecast` schema. No prose outside JSON.
- Refuse if input lacks 30d price history; emit `insufficient_data`.

---

### 4.3 Agent 3 — Rug Pull Detector (LLM)

**Purpose:** Score rug pull risk 0–100 across 8 weighted heuristic dimensions, plus narrative explanation.

**Input model:** `PoolSnapshot` + `ContractContext` (verified source if available, deployer history, social signals).

**Output model:**
```python
class RugSignal(BaseModel):
    name: str                     # e.g. "mint_function_present"
    triggered: bool
    severity: Literal["info", "low", "medium", "high", "critical"]
    evidence: str                 # quoted from on-chain data

class RugRiskReport(BaseModel):
    pool_address: str
    timestamp: datetime
    risk_score: int = Field(ge=0, le=100)
    risk_band: Literal["green", "yellow", "orange", "red", "critical"]
    signals: list[RugSignal]
    narrative: str                # 3-5 sentence plain-language summary
    recommendation: Literal["safe", "caution", "avoid", "exit_immediately"]
```

**Heuristic dimensions:** liquidity lock status, contract verification, owner privileges (mint/pause/blacklist), top-10 holder concentration, deployer history, contract age, audit presence, social signal anomalies.

**Token consumption per call:** ~4,500 prompt + ~1,000 completion = **~5,500 tokens**.

**System prompt outline:**
- Role: smart contract security analyst.
- Constraints: no claim without on-chain evidence; quote function names / storage slots.
- Method: score each dimension 0–10, apply documented weights (in prompt), sum to 0–100.
- Output: strict JSON matching `RugRiskReport`.
- Bias: false positives preferred over false negatives — when uncertain, escalate one band.

---

### 4.4 Agent 4 — Alert Manager (LLM)

**Purpose:** Convert raw agent outputs into prioritized, deduplicated, channel-formatted notifications.

**Input model:**
```python
class AlertContext(BaseModel):
    snapshot: PoolSnapshot
    il_forecast: ILForecast | None
    rug_report: RugRiskReport | None
    user_thresholds: UserThresholds
    recent_alerts_24h: list[AlertSummary]   # for dedup
```

**Output model:**
```python
class Alert(BaseModel):
    alert_id: str                 # ULID
    pool_address: str
    severity: Literal["info", "warning", "urgent", "critical"]
    title: str = Field(max_length=80)
    body_markdown: str = Field(max_length=2000)
    channels: list[Literal["webhook", "cli", "web", "email"]]
    suppress_until: datetime | None
    related_alert_ids: list[str]
```

**Token consumption per call:** ~2,000 prompt + ~600 completion = **~2,600 tokens**.

**System prompt outline:**
- Role: on-call engineer writing pager-style alerts.
- Constraints: title under 80 chars, body actionable, no marketing language.
- Dedup rule: if a similar alert exists in `recent_alerts_24h` and severity hasn't increased, suppress.
- Output: strict JSON; if no alert needed, return `{"alert": null, "reason": "..."}`.

---

## 5. Token Consumption Plan

### 5.1 Per-Agent Per-Pool Per-Day

| Agent | Tokens/call | Calls/pool/day | Tokens/pool/day |
|---|---:|---:|---:|
| Pool Scanner | 0 | 1,440 | 0 |
| IL Predictor | 4,200 | 30 (delta-triggered) | 126,000 |
| Rug Pull Detector | 5,500 | 8 (delta + 6h cron) | 44,000 |
| Alert Manager | 2,600 | 25 (filtered fan-out) | 65,000 |
| **Per pool total** | | | **235,000** |

### 5.2 Daily / Weekly / Monthly Projections

To hit **3M tokens/day**, target ≈ **13 actively monitored pools** at full delta-triggered cadence.

| Window | Tokens |
|---|---:|
| Daily | 3,055,000 |
| Weekly | 21,385,000 |
| Monthly | 91,650,000 |
| Annual | 1,115,075,000 |

### 5.3 Scaling Strategy

| Stage | Pools | Daily tokens | Lever |
|---|---:|---:|---|
| MVP | 5 | 1.2M | Initial dogfood. |
| Grant target | **13** | **3.0M** | Default for grant evaluation. |
| Pro tier | 50 | 11.5M | Paid users; per-account quotas. |
| Enterprise | 200+ | 47M+ | Fund manager tier; dedicated worker pool. |

**Scaling levers:**
- **Adaptive cadence:** stable pools → polled less often; volatile pools → every snapshot.
- **Tiered models:** mimo-v2.5 for routine scoring, mimo-100t for ambiguous edge cases.
- **Snapshot batching:** bundle correlated pools (same protocol, same chain) into shared LLM context to amortize prompt tokens.
- **Cache hit on system prompts:** reuse cached prompt prefixes per agent (>40% savings on prompt tokens).

---

## 6. Technical Stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.10+ | Async, Pydantic v2, mature DeFi libs (web3.py). |
| LLM API | MiMo (OpenAI-compatible) at `https://platform.xiaomimimo.com/v1/chat/completions` | Grant requirement; OpenAI SDK works unmodified. |
| Models | `mimo-v2.5` (default), `mimo-100t` (escalation) | Cost/quality split. |
| LLM client | `openai.OpenAI` with custom `base_url` + httpx retry middleware | Standard, well-tested. |
| Storage | SQLite (WAL mode) | Single-binary deploy; sufficient through 200 pools. |
| Scheduler | APScheduler | Async-friendly cron. |
| CLI | Click + Rich | Live dashboards, color-coded risk bands. |
| Web | FastAPI + Vanilla SPA (HTMX + Alpine) | Minimal JS footprint, server-driven. |
| On-chain | web3.py + httpx (subgraph) | Ethereum + L2s. |
| Testing | pytest + respx (HTTP mocks) + freezegun | No network in unit tests. |
| Observability | Structured logs (structlog) + token usage table | Audit trail per call. |
| Packaging | `uv` + `pyproject.toml` | Fast, reproducible. |

### 6.1 SQLite Schema (token tracking)

```sql
CREATE TABLE token_usage (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,                -- ISO8601 UTC
  agent TEXT NOT NULL,             -- pool_scanner | il_predictor | rug_detector | alert_manager
  model TEXT NOT NULL,             -- mimo-v2.5 | mimo-100t
  pool_address TEXT,
  run_id TEXT NOT NULL,
  prompt_tokens INTEGER NOT NULL,
  completion_tokens INTEGER NOT NULL,
  total_tokens INTEGER NOT NULL,
  cost_usd_estimate REAL,
  latency_ms INTEGER,
  status TEXT NOT NULL             -- ok | retry | error
);
CREATE INDEX idx_usage_agent_day ON token_usage(agent, substr(ts,1,10));
CREATE INDEX idx_usage_pool ON token_usage(pool_address);
```

---

## 7. Implementation Roadmap

### Phase 1 — MVP (Weeks 1–2)
- Pool Scanner against Uniswap v2/v3 on Ethereum.
- IL Predictor with Pydantic schema + golden-test fixtures.
- SQLite token tracking.
- CLI: `liquidityguard scan <pool>` returns scored snapshot + IL forecast.
- Test suite (pytest) with mocked MiMo transport, 80% coverage.

**Exit criteria:** scan + forecast 5 pools end-to-end, all token calls logged.

### Phase 2 — Risk + Alerting (Weeks 3–4)
- Rug Pull Detector with 8-dimension heuristic.
- Alert Manager with dedup + webhook dispatch.
- Multi-chain (add Arbitrum, Base, Polygon).
- CLI live dashboard (Rich).

**Exit criteria:** 13 pools monitored continuously for 7 days; 3M tokens/day sustained.

### Phase 3 — Web + Persistence (Weeks 5–6)
- FastAPI dashboard (portfolio view, historical charts, alert log).
- User accounts + per-account thresholds.
- Discord / Slack / Telegram webhook formatters.
- Backtesting harness for IL Predictor accuracy.

**Exit criteria:** SPA usable end-to-end; backtest report on last 90 days.

### Phase 4 — Production hardening (Weeks 7–8)
- Multi-RPC failover, circuit breakers.
- Adaptive cadence + tiered model routing.
- Compliance-grade audit log export (CSV/JSON).
- Public docs site, install scripts, demo video.

**Exit criteria:** publishable v1.0; SLO ≥99% on 24h uptime; cost-per-monitored-pool documented.

---

## 8. Success Metrics

### 8.1 Token Targets
- **Daily floor:** 2.5M tokens (sustained for 30+ days).
- **Daily target:** 3.0M tokens.
- **Burst capacity:** 5M tokens on volatile market days.

### 8.2 Accuracy Benchmarks

| Metric | Target |
|---|---|
| IL Predictor — directional accuracy (24h horizon) | ≥ 75% |
| IL Predictor — MAE on net-PnL forecast | ≤ 1.5 percentage points |
| Rug Pull Detector — recall on labeled rug set | ≥ 90% |
| Rug Pull Detector — precision (red+critical band) | ≥ 70% |
| Alert Manager — duplicate alert rate | ≤ 5% |
| Alert Manager — median time-to-dispatch | ≤ 10s from snapshot |

### 8.3 User Metrics (Phase 3+)
- 100 signed-up LPs in first 30 days post-launch.
- 20 weekly active users by week 8.
- Net Promoter Score ≥ 30 after 60 days.

### 8.4 Reliability
- Pipeline uptime ≥ 99% over rolling 7 days.
- LLM call success rate (excluding rate limits) ≥ 98%.
- Mean snapshot-to-alert latency < 30s.

---

## 9. Risk Mitigation

### 9.1 Technical Risks

| Risk | Mitigation |
|---|---|
| LLM hallucinates pool data | Deterministic Pool Scanner is the only source of truth; LLM outputs validated against snapshot. |
| Pydantic schema drift | Pinned schema versions + golden fixtures in test suite. |
| SQLite contention at scale | WAL mode + bounded write queue; migrate to Postgres at >100 pools. |
| Forecast overconfidence | Confidence bands required in `ILScenario`; UI shows interval, never a point estimate alone. |

### 9.2 API Dependencies

| Dependency | Risk | Mitigation |
|---|---|---|
| MiMo API | Rate limits, downtime. | Token bucket + retry; circuit breaker that degrades to deterministic-only mode. |
| Ethereum RPC | Provider outage. | Multi-provider pool (Alchemy, Infura, public). |
| DEX subgraphs | Indexing lag. | Cross-check reserves on-chain; flag staleness > 5 minutes. |
| Price oracle | Manipulation. | Use Chainlink + DEX TWAP + reject if disagree by >2%. |

### 9.3 Scaling Challenges

- **Cost per monitored pool** — must stay under target through cache reuse and tiered routing.
- **Cold start** — new pools have <30 days of history; predictor returns `insufficient_data` rather than guessing.
- **Multi-chain consistency** — abstract chain-specific quirks behind a `ChainAdapter` interface.
- **Alert fatigue** — dedup window + severity escalation policy + per-user thresholds.

### 9.4 Adversarial / Misuse
- Rug Pull Detector outputs are advisory, never financial advice; UI surfaces a disclaimer.
- Public risk scores could be gamed by deployers — keep heuristic weights configurable but documented; rotate minor weights quarterly.

---

## 10. Grant Application Narrative

### 10.1 Why LiquidityGuard Deserves MiMo Tokens

LiquidityGuard is a **token-hungry product by design, not by accident**. Every monitored pool requires continuous reasoning:

- 30+ IL forecasts per day per pool, each spanning 12 scenarios.
- 8 daily rug pull re-evaluations as on-chain state evolves.
- 25 alert decisions per day where the LLM weighs context against user thresholds.

Unlike chatbots — which consume tokens episodically — LiquidityGuard's value scales **linearly with token spend**: more pools, more horizons, more frequent re-evaluation directly translates to better LP outcomes. The 3M tokens/day target is conservative; pro-tier deployments will sustain 10M+.

### 10.2 Ecosystem Benefits

1. **Showcases MiMo for high-stakes financial reasoning** — IL math, contract heuristics, and adversarial detection are concrete demonstrations of the model's analytical capability.
2. **Open audit trail** — every LLM call logged, every output schema-validated; contributes a reusable template for *agentic risk systems* across the MiMo ecosystem.
3. **Cross-chain coverage** — pulls activity from EVM L1s and L2s, broadening MiMo's footprint in the DeFi risk-tooling space currently dominated by closed-source incumbents.
4. **Reusable agent patterns** — the deterministic-anchor + LLM-reasoner architecture is directly applicable to insurance, lending, and treasury monitoring; LiquidityGuard becomes a reference implementation.

### 10.3 Long-Term Vision

| Horizon | Milestone |
|---|---|
| **6 months** | 200 monitored pools across 5 chains; 50M tokens/day sustained; 500 active users. |
| **12 months** | Insurance partnership: LiquidityGuard's risk score feeds a parametric IL coverage product. |
| **24 months** | DAO-governed risk methodology; community-contributed heuristics; expand to lending positions, perps funding, and delta-neutral strategies. |
| **36 months** | The default risk co-pilot for on-chain capital — quoted in DAO treasury reports, embedded in wallet UIs, referenced in audits. |

LiquidityGuard turns MiMo into a **continuously-running risk analyst** for DeFi capital. That's a product the ecosystem doesn't have, a token consumption profile that's both substantial and growing, and a showcase that argues — credibly — that MiMo can be trusted with money.

---

*End of PRD v1.0.*


---

## Frontend (React Web Application)

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript |
| Styling | Tailwind CSS + shadcn/ui |
| State | Zustand |
| Data Fetching | TanStack Query (React Query) |
| Charts | Recharts + D3.js |
| WebSocket | native WebSocket for real-time feeds |
| Build | Vite (for dev), Next.js (production) |

### Pages
| # | Page |
|---|------|
| 1 | LP Dashboard |
| 2 | Pool Monitor |
| 3 | IL Predictor |
| 4 | Rebalance Advisor |
| 5 | Historical Analysis |

### Key Components
- `<ILChart />`
- `<PoolHealthGauge />`
- `<RebalanceRecommendation />`
- `<LiquidityHeatmap />`
- `<PriceCorrelation />`

### API Integration
The React frontend connects to the FastAPI backend:
- REST endpoints for CRUD operations and historical data
- WebSocket for real-time streaming (alerts, live metrics)
- Authentication via JWT tokens

### Design System
- Dark theme (primary: slate-900, accent: brand color per project)
- Responsive: mobile-first, works on tablet and desktop
- Accessible: WCAG 2.1 AA compliant
- Animations: Framer Motion for transitions

