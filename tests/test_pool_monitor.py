from liquidityguard.agents.pool_monitor import PoolMonitor
class TestPoolMonitor:
    def setup_method(self): self.monitor = PoolMonitor()
    def test_get_all_pools(self):
        pools = self.monitor.get_all_pools()
        assert len(pools) >= 6
    def test_get_pool(self):
        p = self.monitor.get_pool("ETH/USDC 0.3%")
        assert p is not None
        assert p.dex == "Uniswap V3"
    def test_get_unknown_pool(self):
        assert self.monitor.get_pool("FAKE/POOL") is None
