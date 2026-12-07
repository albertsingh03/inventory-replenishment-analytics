"""Turn 'reorder now' flags into a purchase proposal that respects pack size, minimum order quantity and a budget."""
import math


def order_qty(on_hand, reorder_point, avg_weekly, pack, moq, cover_weeks=2):
    """Order up to reorder point + `cover_weeks` of demand, rounded up to whole packs, never below the MOQ."""
    target = reorder_point + avg_weekly * cover_weeks
    need = max(0, target - on_hand)
    if need == 0:
        return 0
    qty = math.ceil(need / pack) * pack
    return max(qty, moq)


def propose(plan_rows, sku_rows, budget):
    """Most urgent first (fewest weeks of cover). Orders that do not fit the remaining budget are deferred, not shrunk,
    because shrinking below the MOQ is not allowed by the supplier."""
    sku = {s["sku"]: s for s in sku_rows}
    cand = []
    for r in plan_rows:
        if r["status"] not in ("stockout", "reorder now"):
            continue
        s = sku[r["sku"]]
        q = order_qty(r["on_hand"], r["reorder_point"], r["avg_weekly"], int(s["pack_size"]), int(s["moq"]))
        cand.append({"sku": r["sku"], "supplier": r["supplier"], "qty": q, "cost": round(q * float(s["unit_cost"]), 2),
                     "weeks_cover": r["weeks_cover"] if r["weeks_cover"] is not None else 0, "class": r["class"]})
    cand.sort(key=lambda c: (c["weeks_cover"], c["sku"]))
    spent, ordered, deferred = 0.0, [], []
    for c in cand:
        if spent + c["cost"] <= budget:
            spent += c["cost"]; ordered.append(c)
        else:
            deferred.append(c)
    return ordered, deferred, spent
