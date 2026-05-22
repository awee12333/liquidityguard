from __future__ import annotations
from ..models import LiquidityPool

class PoolMonitor:
    """Deterministic agent: monitors liquidity pool metrics."""
    name = "pool_monitor"
    POOLS = [
        LiquidityPool(name="ETH/USDC 0.3%", dex="Uniswap V3", token_a="ETH", token_b="USDC", tvl_usd=450_000_000, volume_24h=120_000_000, fee_tier=0.3, price_ratio=3200),
        LiquidityPool(name="ETH/USDT 0.3%", dex="Uniswap V3", token_a="ETH", token_b="USDT", tvl_usd=280_000_000, volume_24h=85_000_000, fee_tier=0.3, price_ratio=3198),
        LiquidityPool(name="WBTC/ETH 0.3%", dex="Uniswap V3", token_a="WBTC", token_b="ETH", tvl_usd=180_000_000, volume_24h=45_000_000, fee_tier=0.3, price_ratio=18.5),
        LiquidityPool(name="ETH/DAI 0.3%", dex="Uniswap V3", token_a="ETH", token_b="DAI", tvl_usd=95_000_000, volume_24h=28_000_000, fee_tier=0.3, price_ratio=3201),
        LiquidityPool(name="stETH/ETH", dex="Curve", token_a="stETH", token_b="ETH", tvl_usd=1_200_000_000, volume_24h=35_000_000, fee_tier=0.04, price_ratio=0.998),
        LiquidityPool(name="3pool (DAI/USDC/USDT)", dex="Curve", token_a="DAI", token_b="USDC", tvl_usd=800_000_000, volume_24h=65_000_000, fee_tier=0.01, price_ratio=1.0),
    ]
    def get_all_pools(self) -> list[LiquidityPool]:
        return list(self.POOLS)
    def get_pool(self, name: str) -> LiquidityPool | None:
        for p in self.POOLS:
            if p.name.lower() == name.lower():
                return p
        return None
