"""One-page HTML report."""
import html
from collections import Counter


def render(rows, otif, service, sim_rows=(), ordered=(), deferred=(), spent=0, budget=0):
    status = Counter(r["status"] for r in rows)
    cls = Counter(r["class"] for r in rows)
    act = sorted([r for r in rows if r["status"] in ("stockout", "reorder now")],
                 key=lambda r: -r["annual_value"])[:10]
    over = sorted([r for r in rows if r["status"] == "overstock"], key=lambda r: -r["annual_value"])[:5]
    def tr(r): return "<tr>" + "".join(f"<td>{html.escape(str(r[k]))}</td>" for k in
        ("sku", "class", "on_hand", "reorder_point", "weeks_cover", "supplier")) + "</tr>"
    head = "<tr><th>SKU</th><th>Class</th><th>On hand</th><th>Reorder pt</th><th>Weeks cover</th><th>Supplier</th></tr>"
    sup = "".join(f"<tr><td>{html.escape(s)}</td><td>{v:.0%}</td></tr>" for s, v in sorted(otif.items()))
    simrows = "".join(f"<tr><td>{html.escape(r['supplier'])}</td><td>{r['fill_A']:.1%}</td><td>{r['fill_B']:.1%}</td><td>${r['stock_value_A']:,}</td><td>${r['stock_value_B']:,}</td></tr>" for r in sim_rows)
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
<h2>Policy test: does ignoring supplier lead-time variability cost service?</h2>
<p>Day-by-day simulation of the last 52 weeks. Policy A sizes safety stock from demand variability only. Policy B also covers supplier lead-time variability. Same 95% target; fill rate is the share of demand served from stock.</p>
<table><tr><th>Supplier</th><th>Fill A</th><th>Fill B</th><th>Avg stock value A</th><th>Avg stock value B</th></tr>{simrows}</table>
<h2>Purchase proposal (budget ${budget:,.0f})</h2>
<p>{len(ordered)} orders, ${spent:,.0f} spent. {len(deferred)} deferred, most urgent first within budget. Quantities respect pack size and MOQ.</p>
<p>Limits: assumes independent weekly demand and that past supplier lead-time patterns repeat; single stocking point, no demand correlation between SKUs.</p>"""
