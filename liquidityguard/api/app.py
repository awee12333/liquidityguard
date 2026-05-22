from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..db import get_db
from ..agents.pool_monitor import PoolMonitor

app = FastAPI(title="LiquidityGuard API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/api/status")
def get_status():
    conn = get_db()
    analyses = conn.execute("SELECT COUNT(*) as c FROM analyses").fetchone()
    tokens = conn.execute("SELECT COALESCE(SUM(total_tokens),0) as t FROM token_usage").fetchone()
    return {"status": "healthy", "total_analyses": analyses["c"], "total_tokens": tokens["t"]}

@app.get("/api/pools")
def get_pools():
    monitor = PoolMonitor()
    return {"pools": [p.model_dump() for p in monitor.get_all_pools()]}

@app.get("/api/analyses")
def get_analyses():
    conn = get_db()
    rows = conn.execute("SELECT * FROM analyses ORDER BY timestamp DESC LIMIT 20").fetchall()
    return {"analyses": [dict(r) for r in rows]}
