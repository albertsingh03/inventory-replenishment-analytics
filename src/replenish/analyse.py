"""Classification, safety stock, reorder points and supplier performance.
Standard textbook formulas; every assumption is a parameter."""
import csv, math, statistics
from pathlib import Path

Z = {0.90: 1.2816, 0.95: 1.6449, 0.98: 2.0537}


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def abc_classes(values, a_share=0.8, b_share=0.95):
    """values: {sku: annual value}. A = SKUs making the first 80% of value, B to 95%, C the rest."""
    total = sum(values.values())
    out, run = {}, 0.0
    for sku, v in sorted(values.items(), key=lambda kv: (-kv[1], kv[0])):
        run += v
        before = (run - v) / total if total else 1
        out[sku] = "A" if before < a_share else "B" if before < b_share else "C"
    return out


def xyz_class(weekly, x_max=0.5, y_max=1.0):
    mean = statistics.fmean(weekly)
    if mean == 0:
        return "Z", None
    cv = statistics.pstdev(weekly) / mean
    return ("X" if cv <= x_max else "Y" if cv <= y_max else "Z"), cv


def safety_stock(weekly, lead_days, service=0.95):
    """z * sigma_weekly * sqrt(lead time in weeks). Assumes independent weeks and fixed lead time."""
    sigma = statistics.pstdev(weekly)
    return Z[service] * sigma * math.sqrt(lead_days / 7)


def reorder_point(weekly, lead_days, service=0.95):
    return statistics.fmean(weekly) * lead_days / 7 + safety_stock(weekly, lead_days, service)


def stock_status(on_hand, rop, avg_weekly, overstock_weeks=26):
    if on_hand <= 0:
        return "stockout"
    if on_hand < rop:
        return "reorder now"
    if avg_weekly > 0 and on_hand / avg_weekly > overstock_weeks:
        return "overstock"
    return "ok"


def supplier_otif(deliveries):
    """OTIF = share of deliveries that were on time AND filled at least 95%."""
    res = {}
    for d in deliveries:
        r = res.setdefault(d["supplier"], [0, 0])
        r[1] += 1
        if int(d["on_time"]) == 1 and float(d["fill_rate"]) >= 0.95:
            r[0] += 1
    return {s: (a / n) for s, (a, n) in res.items()}


def run(data_dir, service=0.95):
    d = Path(data_dir)
    skus, demand, deliv = read(d / "skus.csv"), read(d / "weekly_demand.csv"), read(d / "deliveries.csv")
    weekly = {}
    for r in demand:
        weekly.setdefault(r["sku"], []).append(int(r["units"]))
    values = {s["sku"]: statistics.fmean(weekly[s["sku"]]) * 52 * float(s["unit_cost"]) for s in skus}
    abc = abc_classes(values)
    rows = []
    for s in skus:
        w = weekly[s["sku"]]
        lt = int(s["lead_time_days"])
        xyz, cv = xyz_class(w)
        rop = reorder_point(w, lt, service)
        avg = statistics.fmean(w)
        rows.append({
            "sku": s["sku"], "supplier": s["supplier"], "class": abc[s["sku"]] + xyz,
            "annual_value": round(values[s["sku"]]), "avg_weekly": round(avg, 1),
            "cv": None if cv is None else round(cv, 2), "lead_time_days": lt,
            "safety_stock": round(safety_stock(w, lt, service)), "reorder_point": round(rop),
            "on_hand": int(s["on_hand"]), "weeks_cover": round(int(s["on_hand"]) / avg, 1) if avg else None,
            "status": stock_status(int(s["on_hand"]), rop, avg)})
    return rows, supplier_otif(deliv)


def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
