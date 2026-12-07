# Inventory Replenishment Analytics

Which items should a supply chain team order now, which are tying up cash, and which suppliers are hurting service? A small, reproducible analysis on invented data.

All data is generated (`src/replenish/generate.py`, fixed seed). No real company, product or supplier is represented.

## The business problem

Planners balance two costs: running out (lost sales, expediting) and holding too much (cash, write-offs). Treating every SKU the same wastes effort. Effort belongs on high-value items, and safety stock should reflect how erratic demand is and how long the supplier takes.

## Approach

1. **ABC by annual value.** A = SKUs making the first 80% of value, B to 95%, C the rest.
2. **XYZ by demand variability.** Coefficient of variation of weekly demand: X (steady, up to 0.5), Y (up to 1.0), Z (erratic).
3. **Safety stock and reorder point.** `z x weekly demand std dev x sqrt(lead time in weeks)`, and `average demand over lead time + safety stock`. Service level is a parameter (default 95%).
4. **Status.** Stockout, reorder now (on hand below reorder point), overstock (more than 26 weeks of cover) or ok.
5. **Supplier OTIF.** A delivery counts only if it was on time and at least 95% filled.

## Run it

Python 3.9+, standard library only.

```
python3 run.py                          # regenerates data, writes output/
python3 -B -m unittest discover -s tests -q
```

Outputs: `output/replenishment_plan.csv` (one row per SKU) and `output/report.html` (one-page summary).

## What the sample run shows

On the generated data of 50 SKUs: 20 need ordering, 4 are overstocked, and supplier OTIF ranges from about 71% (the slowest, longest-lead supplier) to 98%. Those figures describe invented data and show the method only.

## Limits

- Assumes independent weekly demand, a fixed lead time per SKU and normally distributed demand error.
- Ignores pack sizes, minimum order quantities, budgets, shelf life and promotions.
- Thresholds (80/95%, 0.5/1.0, 26 weeks) are common conventions, not tuned values.
- No claim about performance on real inventory.

## Tests

Unit tests check the formulas by hand (for example, constant demand gives zero safety stock), the OTIF rule, class boundaries and that data generation is deterministic.
