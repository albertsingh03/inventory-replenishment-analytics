"""Regenerate data, analyse, write outputs."""
import sys
sys.path.insert(0, "src")
from pathlib import Path
from replenish import generate, analyse, report

generate.generate("data")
rows, otif = analyse.run("data")
Path("output").mkdir(exist_ok=True)
analyse.write_csv(rows, "output/replenishment_plan.csv")
Path("output/report.html").write_text(report.render(rows, otif, 0.95))
from collections import Counter
print(Counter(r["status"] for r in rows), {k: f"{v:.0%}" for k, v in sorted(otif.items())})
