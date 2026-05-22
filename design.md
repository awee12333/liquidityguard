# LiquidityGuard — UI/UX Design Document

**Version:** 1.0  
**Date:** 2026-05-22  
**Framework:** Next.js 14 + Tailwind CSS + shadcn/ui + Recharts  
**Domain:** DeFi liquidity pool monitoring and IL protection

---

## 1. Design Identity

### 1.1 Brand

- **Name:** LiquidityGuard
- **Icon:** Water droplet with shield
- **Tagline:** *Protecting liquidity providers from impermanent loss*

### 1.2 Color Palette

```css
:root {
  /* Primary — Ocean Teal */
  --primary: #0891B2;           /* Cyan — liquidity, water */
  --primary-hover: #22D3EE;
  --primary-muted: #0E7490;
  --primary-light: #CFFAFE;

  /* Accent — Coral */
  --accent: #F97316;            /* Orange — IL warning */
  --accent-hover: #FB923C;
  --accent-muted: #EA580C;

  /* Semantic */
  --healthy: #059669;           /* Green — pool healthy */
  --warning: #D97706;           /* Amber — IL increasing */
  --critical: #DC2626;          /* Red — high IL */
  --info: #3B82F6;              /* Blue — informational */

  /* Background */
  --bg-primary: #0F172A;
  --bg-secondary: #1E293B;
  --bg-tertiary: #334155;
  --text-primary: #F8FAFC;
  --text-secondary: #94A3B8;

  /* Protocol Colors */
  --uniswap: #FF007A;
  --sushi: #FA52A0;
  --curve: #FF6B6B;
  --balancer: #1E1E1E;
  --pancakeswap: #D1884F;
}
```

---

## 2. Layout

```
┌──────────────────────────────────────────────────────────────┐
│  💧 LiquidityGuard       Pools: 245  ⚠️ 12 high IL  ⚙️     │
├────────────┬─────────────────────────────────────────────────┤
│ 📊 Overview│  Page Content Area                              │
│ 🏊 Pools   │                                                 │
│ 📉 IL      │                                                 │
│   Monitor  │                                                 │
│ 🔔 Alerts  │                                                 │
│ 📈 Analytics│                                                │
│ 📋 Reports │                                                 │
│ ⚙️ Settings│                                                 │
├────────────┴─────────────────────────────────────────────────┤
│  245 pools tracked · $890M TVL · Avg IL: 2.3% · 12 alerts   │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Page Designs

### 3.1 Dashboard (`/`)

```
┌──────────────────────────────────────────────────────────────┐
│  📊 Liquidity Dashboard                      Last 24 hours ▼│
├────────┬────────┬────────┬────────┬──────────────────────────┤
│ Pools  │  TVL   │  Avg   │ Alerts │                          │
│Tracked │        │   IL   │ Active │  IL Distribution         │
│  245   │ $890M  │  2.3%  │   12   │  ┌─────────────────┐    │
│        │ ↑ 3.2% │ ↓ 0.5% │ ⚠️     │  │ 🟢 <1%:    145  │    │
│        │        │        │        │  │ 🟡 1-5%:   78   │    │
│        │        │        │        │  │ 🔴 >5%:    22    │    │
├────────┴────────┴────────┴────────┤  └─────────────────┘    │
│                                    │                          │
│  TVL Trend (7 days)                │  Top Pools by TVL       │
│  $900M│        ╭────              │  ┌─────────────────┐    │
│  $850M│   ╭───╯                   │  │ ETH/USDC  $245M │    │
│  $800M│──╯                        │  │ WBTC/ETH  $180M │    │
│       └───────────────────        │  │ USDC/USDT $120M │    │
│        Mon  Tue  Wed  Thu  Fri    │  │ ETH/DAI    $89M │    │
│                                    │  └─────────────────┘    │
├────────────────────────────────────┤                          │
│  High IL Alerts                    │  Protocol Distribution  │
│  ┌─────────────────────────────┐   │  ┌─────────────────┐    │
│  │ 🔴 UNI-V3 ETH/USDT          │   │  │ Uniswap:  120  │    │
│  │ IL: 8.2% · TVL: $45M       │   │  │ Curve:     45  │    │
│  │ Range: $2800-$3200          │   │  │ Sushi:     35  │    │
│  ├─────────────────────────────┤   │  │ Balancer:  25  │    │
│  │ 🟡 CRV 3pool                │   │  │ Pancake:   20  │    │
│  │ IL: 3.1% · TVL: $120M      │   │  └─────────────────┘    │
│  └─────────────────────────────┘   │                          │
└────────────────────────────────────┴──────────────────────────┘
```

---

### 3.2 Pool Detail (`/pools/:id`)

```
┌──────────────────────────────────────────────────────────────┐
│  🏊 Uniswap V3 — ETH/USDC (0.3%)                            │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  Pool Info                                │
│  │              │  Protocol: Uniswap V3                     │
│  │  ETH / USDC  │  Fee Tier: 0.3%                          │
│  │   0.3%       │  TVL: $245M                               │
│  │              │  24h Volume: $89M                         │
│  └──────────────┘  APR: 24.5%                               │
│                   Current Price: 1 ETH = $3,200 USDC        │
│                                                              │
│  Impermanent Loss Tracking                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ IL%│                                                  │   │
│  │ 10%│              ╭──╮                                │   │
│  │  8%│         ╭───╯  ╰──╮                             │   │
│  │  6%│    ╭───╯          ╰──╮                          │   │
│  │  4%│───╯                  ╰───  ← Current: 4.2%     │   │
│  │  2%│                                                  │   │
│  │  0%└────────────────────────────                     │   │
│  │    $2800  $3000  $3200  $3400  $3600                 │   │
│  │              ETH Price                                │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Position Analysis                                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Your Position: $12,400                                │   │
│  │ Deposited: $12,000 (1 ETH + $3,200 USDC)             │   │
│  │ Current Value: $12,400                                │   │
│  │ IL: -$520 (-4.2%)                                     │   │
│  │ Fees Earned: +$920 (+7.7%)                            │   │
│  │ Net P&L: +$400 (+3.3%) ✅                             │   │
│  │                                                       │   │
│  │ Recommendation: "Position is profitable despite IL.   │   │
│  │ Current range is within historical volatility.        │   │
│  │ Consider rebalancing if ETH moves past $3,400."       │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

---

## 4. Component Library

| Component | Description |
|-----------|-------------|
| `PoolCard` | TVL, APR, IL, protocol badge |
| `ILChart` | IL curve across price range |
| `TVLAreaChart` | TVL trend over time |
| `PositionCard` | P&L, fees, net return |
| `AlertCard` | IL threshold alert |
| `LiquidityGauge` | Pool health gauge |
| `RangeSlider` | Concentrated liquidity range |
| `ProtocolBadge` | Uniswap/Curve/Sushi icon |

---

## 5-9. Standard

**Colors:** Teal primary, coral accent, liquidity/water theme  
**Charts:** IL curve, TVL trend, APR comparison  
**Responsive:** Pool grid 1-col mobile, 2-col tablet, 3-col desktop  
**Animations:** IL curve draw (800ms), TVL counter (500ms)  
**Stack:** Next.js, Tailwind, shadcn/ui, Recharts, Uniswap SDK, DeFiLlama

---

*Design document generated for LiquidityGuard — MiMo 100T Grant Application*


---

## Frontend Design (React/Next.js)

### Color Palette
- **Background**: `slate-950` (#020617) → `slate-900` (#0f172a)
- **Surface**: `slate-800` (#1e293b)
- **Border**: `slate-700` (#334155)
- **Text Primary**: `slate-50` (#f8fafc)
- **Text Secondary**: `slate-400` (#94a3b8)
- **Accent**: `indigo-500` (#6366f1)
- **Accent Hover**: `indigo-400`
- **Success**: `green-500` (#22c55e)
- **Warning**: `amber-500` (#f59e0b)
- **Error**: `red-500` (#ef4444)

### Typography
- **Headings**: Inter (700, 600)
- **Body**: Inter (400)
- **Monospace**: JetBrains Mono (code, addresses, hashes)

### Layout
- **Sidebar**: 256px fixed, collapsible on mobile
- **Header**: 64px, sticky, contains search + notifications
- **Content**: fluid, max-w-7xl centered
- **Cards**: rounded-xl, border slate-700, shadow-lg

### Component Library (shadcn/ui)
- Button, Card, Table, Badge, Dialog, Tooltip
- Chart (Recharts wrapper), DataTable (TanStack Table)
- Toast notifications, Command palette (⌘K)

### Responsive Breakpoints
- Mobile: < 768px (sidebar hidden, stack layout)
- Tablet: 768-1024px (sidebar collapsed)
- Desktop: > 1024px (full layout)

### Real-time Updates
- WebSocket connection for live data feeds
- Optimistic UI updates
- Skeleton loading states
- Auto-reconnect with exponential backoff

