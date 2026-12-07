"""Regenerate data, analyse, simulate policies, propose orders, write outputs."""
import sys
sys.path.insert(0, "src")
from pathlib import Path
from collections import Counter
from replenish import generate, analyse, report, sim, orders

BUDGET = 150000
generate.generate("data")
rows, otif = analyse.run("data")
skus, demand, deliv = (analyse.read(f"data/{n}.csv") for n in ("skus", "weekly_demand", "deliveries"))
weekly = {}
for r in demand:
    weekly.setdefault(r["sku"], []).append(int(r["units"]))
sim_rows = sim.summarise(sim.run(skus, weekly, deliv))
ordered, deferred, spent = orders.propose(rows, skus, BUDGET)
Path("output").mkdir(exist_ok=True)
analyse.write_csv(rows, "output/replenishment_plan.csv")
analyse.write_csv(ordered + deferred, "output/purchase_proposal.csv") if ordered + deferred else None
Path("output/report.html").write_text(report.render(rows, otif, 0.95, sim_rows, ordered, deferred, spent, BUDGET))
print(Counter(r["status"] for r in rows), {k: f"{v:.0%}" for k, v in sorted(otif.items())})
print("ordered", len(ordered), round(spent), "deferred", len(deferred))
for r in sim_rows: print(r)
