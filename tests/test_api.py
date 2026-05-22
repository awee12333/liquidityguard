from fastapi.testclient import TestClient
from liquidityguard.api.app import app
class TestAPI:
    def setup_method(self): self.client = TestClient(app)
    def test_status(self): assert self.client.get("/api/status").status_code == 200
    def test_pools(self):
        resp = self.client.get("/api/pools")
        assert len(resp.json()["pools"]) >= 6
    def test_analyses(self): assert self.client.get("/api/analyses").status_code == 200
