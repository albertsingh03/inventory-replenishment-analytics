"""One-page HTML report."""
import html
from collections import Counter


def render(rows, otif, service):
    status = Counter(r["status"] for r in rows)
    cls = Counter(r["class"] for r in rows)
    act = sorted([r for r in rows if r["status"] in ("stockout", "reorder now")],
                 key=lambda r: -r["annual_value"])[:10]
    over = sorted([r for r in rows if r["status"] == "overstock"], key=lambda r: -r["annual_value"])[:5]
    def tr(r): return "<tr>" + "".join(f"<td>{html.escape(str(r[k]))}</td>" for k in
        ("sku", "class", "on_hand", "reorder_point", "weeks_cover", "supplier")) + "</tr>"
    head = "<tr><th>SKU</th><th>Class</th><th>On hand</th><th>Reorder pt</th><th>Weeks cover</th><th>Supplier</th></tr>"
    sup = "".join(f"<tr><td>{html.escape(s)}</td><td>{v:.0%}</td></tr>" for s, v in sorted(otif.items()))
    return f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Replenishment report (synthetic data)</title>
<style>body{{font:15px system-ui;max-width:860px;margin:24px auto;padding:0 16px;color:#1b1f24}}
table{{border-collapse:collapse;width:100%;margin:8px 0 24px}}td,th{{border-bottom:1px solid #ddd;padding:6px;text-align:left}}
.k{{display:flex;gap:12px;flex-wrap:wrap}}.k div{{background:#f3f5f7;padding:12px 16px;border-radius:8px}}.n{{font-size:26px;font-weight:600}}</style>
<h1>Replenishment report</h1><p>Invented data. Service level {service:.0%}. Reorder point = demand over lead time + safety stock.</p>
<div class=k><div><div class=n>{len(rows)}</div>SKUs</div><div><div class=n>{status['stockout']+status['reorder now']}</div>need ordering</div>
<div><div class=n>{status['overstock']}</div>overstocked</div><div><div class=n>{cls['AX']+cls['AY']+cls['AZ']}</div>A-class SKUs</div></div>
<h2>Order first (highest annual value)</h2><table>{head}{''.join(tr(r) for r in act)}</table>
<h2>Largest overstock</h2><table>{head}{''.join(tr(r) for r in over)}</table>
<h2>Supplier on-time-in-full</h2><table><tr><th>Supplier</th><th>OTIF</th></tr>{sup}</table>
<p>Limits: assumes independent weekly demand and fixed lead times; no pack sizes, MOQs or budgets.</p>"""
