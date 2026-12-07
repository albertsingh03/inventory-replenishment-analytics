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
6. **Policy simulation** (`src/replenish/sim.py`). Day-by-day simulation of the final 52 weeks, with parameters learned only from the first 104. Policy A sizes safety stock from demand variability alone. Policy B also covers supplier lead-time variability, using each supplier's observed ratio of actual to planned lead time. Same 95% target; the simulation measures the service each really delivers and the stock it needs.
7. **Purchase proposal** (`src/replenish/orders.py`). Order up to the reorder point plus two weeks of demand, rounded up to whole packs and never below the supplier MOQ. Most urgent first within a budget; orders that do not fit are deferred, not shrunk, because a quantity below the MOQ is not allowed.

## Run it

Python 3.9+, standard library only.

```
python3 run.py                          # regenerates data, writes output/
python3 -B -m unittest discover -s tests -q
```

Outputs: `output/replenishment_plan.csv` (one row per SKU) and `output/report.html` (one-page summary).

## What the sample run shows

On the generated data (50 SKUs, 156 weeks, 4 suppliers):

- 13 SKUs are below their reorder point and 4 are overstocked.
- Supplier on-time-in-full ranges from about 71% (the slowest, longest-lead supplier) to 94%.
- **Policy test.** For the unreliable supplier, ignoring lead-time variability delivered about 88% fill against the 95% target. Covering it brought fill to about 99.6%, but average stock value roughly doubled (about $382k to $745k). For reliable suppliers the difference was small. The point is the trade-off: lead-time variability is expensive to ignore, and also expensive to cover, so it argues for fixing or replacing the unreliable supplier.
- **Purchase proposal.** With a $150,000 budget, the 4 most urgent orders fit and 9 are deferred.

These figures describe invented data and show the method only.

## Limits

- Assumes independent days within a week and independent SKUs, normally distributed demand error, and that observed lead-time ratios for a supplier repeat in the future.
- Single stocking point: no multi-store or multi-echelon network.
- Ignores shelf life, promotions, volume discounts and transport costs.
- Thresholds (80/95%, 0.5/1.0, 26 weeks) are common conventions, not tuned values.
- No claim about performance on real inventory.

## Tests

17 tests check the formulas by hand (for example, constant demand gives zero safety stock), the OTIF rule, class boundaries, pack and MOQ rounding, budget deferral, that the two policies agree when lead time is certain, and that generation is deterministic.
