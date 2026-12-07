"""Day-by-day simulation of two reorder-point policies against uncertain supplier lead times.

Policy A (naive): safety stock from demand variability only, assuming the planned lead time is certain.
Policy B (lead-time aware): safety stock also covers lead-time variability, using each supplier's observed
ratio of actual to planned lead time.

Both aim at the same 95% service target. The simulation measures what each actually delivers, and what
it costs in average stock held. Parameters are estimated on weeks 1-104 and tested on weeks 105-156,
so the policies never see the period they are scored on."""
import math, random, statistics
from collections import defaultdict
from .analyse import Z

SIM_START = 104


def weekly_to_daily(weekly, rng):
    days = []
    for units in weekly:
        wk = [0] * 7
        for _ in range(units):
            wk[rng.randrange(7)] += 1
        days += wk
    return days


def supplier_ratios(deliveries, skus):
    """Observed actual/planned lead time per supplier."""
    planned = {s["sku"]: int(s["lead_time_days"]) for s in skus}
    out = defaultdict(list)
    for d in deliveries:
        out[d["supplier"]].append(int(d["actual_lead_days"]) / planned[d["sku"]])
    return out


def reorder_points(train_weekly, planned_lt, ratios, service=0.95):
    d = statistics.fmean(train_weekly) / 7
    sd = statistics.pstdev(train_weekly) / math.sqrt(7)  # daily sd from weekly sd, assuming independent days
    z = Z[service]
    ss_a = z * sd * math.sqrt(planned_lt)
    rop_a = d * planned_lt + ss_a
    mean_l = planned_lt * statistics.fmean(ratios)
    sd_l = planned_lt * statistics.pstdev(ratios)
    ss_b = z * math.sqrt(mean_l * sd ** 2 + (d ** 2) * sd_l ** 2)
    rop_b = d * mean_l + ss_b
    return rop_a, rop_b, d


def simulate(daily, rop, q, lead_sampler, rng, start_stock):
    on_hand, pipeline = start_stock, []  # pipeline: (arrival_day, qty)
    demand = served = stockout_days = 0
    stock_sum = 0
    for day, dem in enumerate(daily):
        arrived = [p for p in pipeline if p[0] <= day]
        pipeline = [p for p in pipeline if p[0] > day]
        on_hand += sum(p[1] for p in arrived)
        take = min(on_hand, dem)
        on_hand -= take
        demand += dem
        served += take
        stockout_days += 1 if take < dem else 0
        pos = on_hand + sum(p[1] for p in pipeline)
        if pos <= rop:
            pipeline.append((day + lead_sampler(rng), (rop + q) - pos))
        stock_sum += on_hand
    return {"demand": demand, "served": served, "stockout_days": stockout_days, "avg_on_hand": stock_sum / len(daily)}


def run(skus, weekly_by_sku, deliveries, seed=5, service=0.95):
    rng = random.Random(seed)
    ratios_by_sup = supplier_ratios(deliveries, skus)
    agg = defaultdict(lambda: {"A": defaultdict(float), "B": defaultdict(float)})
    for s in skus:
        w = weekly_by_sku[s["sku"]]
        lt = int(s["lead_time_days"])
        ratios = ratios_by_sup[s["supplier"]]
        rop_a, rop_b, d = reorder_points(w[:SIM_START], lt, ratios, service)
        test = weekly_to_daily(w[SIM_START:], rng)
        q = max(1, round(d * 14))
        cost = float(s["unit_cost"])
        sampler = lambda r, lt=lt, ratios=ratios: max(1, round(lt * r.choice(ratios)))
        for label, rop in (("A", rop_a), ("B", rop_b)):
            r2 = random.Random(rng.random())
            res = simulate(test, rop, q, sampler, r2, start_stock=rop + q / 2)
            a = agg[s["supplier"]][label]
            a["demand"] += res["demand"]; a["served"] += res["served"]
            a["stock_value"] += res["avg_on_hand"] * cost
            a["stockout_days"] += res["stockout_days"]; a["sku_days"] += len(test)
    return agg


def summarise(agg):
    rows = []
    for sup in sorted(agg):
        a, b = agg[sup]["A"], agg[sup]["B"]
        rows.append({"supplier": sup,
                     "fill_A": a["served"] / a["demand"], "fill_B": b["served"] / b["demand"],
                     "stock_value_A": round(a["stock_value"]), "stock_value_B": round(b["stock_value"])})
    return rows
