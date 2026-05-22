import click, asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from .pipeline import LiquidityPipeline
from .agents.pool_monitor import PoolMonitor

console = Console()

@click.group()
def cli():
    """LiquidityGuard — Predict the loss before the loss predicts you."""
    pass

@cli.command()
@click.argument("pool_name")
def analyze(pool_name: str):
    """Analyze a liquidity pool."""
    console.print(Panel(f"[bold indigo]LiquidityGuard[/] — Analyzing {pool_name}..."))
    pipeline = LiquidityPipeline()
    result = asyncio.run(pipeline.analyze_pool(pool_name))
    color_map = {"critical":"red","warning":"yellow","healthy":"green","optimal":"cyan"}
    c = color_map.get(result.health_status, "white")
    console.print(f"\n[bold]Pool:[/] {result.pool_name}")
    console.print(f"[bold]Health:[/] [{c}]{result.health_status.upper()}[/]")
    if result.il_prediction:
        console.print(f"[bold]IL 24h:[/] {result.il_prediction.predicted_il_24h:.2f}%")
        console.print(f"[bold]IL 7d:[/] {result.il_prediction.predicted_il_7d:.2f}%")
    console.print(f"[bold]Rebalance:[/] {'Yes' if result.rebalance_needed else 'No'}")

@cli.command()
def pools():
    """List monitored pools."""
    monitor = PoolMonitor()
    table = Table(title="Monitored Pools")
    table.add_column("Pool"); table.add_column("DEX"); table.add_column("TVL", justify="right"); table.add_column("Volume 24h", justify="right")
    for p in monitor.get_all_pools():
        table.add_row(p.name, p.dex, f"${p.tvl_usd/1e6:.0f}M", f"${p.volume_24h/1e6:.0f}M")
    console.print(table)

@cli.command()
def status():
    """System status."""
    from .config import MIMO_API_KEY
    from .db import get_db
    console.print(Panel("[bold indigo]LiquidityGuard Status[/]"))
    console.print(f"  API Key: {'✅' if MIMO_API_KEY else '❌'}")
    conn = get_db()
    rows = conn.execute("SELECT COUNT(*) as c FROM analyses").fetchone()
    console.print(f"  Analyses: {rows['c']}")
