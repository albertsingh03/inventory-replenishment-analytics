"""Generate invented inventory data. Fixed seed, so every run is identical."""
import csv, random
from pathlib import Path

SUPPLIERS = [("S1", "Supplier A", 0.96, 14), ("S2", "Supplier B", 0.88, 21),
             ("S3", "Supplier C", 0.72, 35), ("S4", "Supplier D", 0.93, 10)]
WEEKS = 156


def generate(out_dir, seed=7, n_skus=50):
    rng = random.Random(seed)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    skus, demand, orders = [], [], []
    for i in range(1, n_skus + 1):
        sid = f"SKU{i:03d}"
        sup = rng.choice(SUPPLIERS)
        base = rng.choice([4, 10, 30, 80, 200]) * rng.uniform(0.7, 1.3)
        noise = rng.choice([0.1, 0.25, 0.6, 1.1])  # smooth ... erratic
        cost = round(rng.uniform(2, 400), 2)
        lead_days = max(3, round(rng.gauss(sup[3], sup[3] * 0.2)))
        weekly = []
        for w in range(WEEKS):
            season = 1 + 0.2 * (1 if (w % 52) in range(40, 50) else 0)
            d = max(0, round(rng.gauss(base * season, base * noise)))
            weekly.append(d)
            demand.append((sid, w + 1, d))
        avg = sum(weekly) / WEEKS
        on_hand = max(0, round(avg * rng.choice([0.5, 2, 4, 6, 8, 10, 12, 40])))
        pack = rng.choice([1, 6, 12, 24])
        moq = pack * rng.choice([1, 2, 5, 10])
        skus.append((sid, sup[0], cost, lead_days, on_hand, pack, moq))
        for _ in range(12):  # delivery history: actual lead time as well as on-time and fill
            ontime = rng.random() < sup[2]
            actual = max(1, round(lead_days + rng.gauss(0, 1))) if ontime else round(lead_days * rng.uniform(1.3, 2.0))
            orders.append((sid, sup[0], int(ontime), round(rng.uniform(0.96, 1.0) if ontime else rng.uniform(0.5, 0.95), 2), actual))
    _w(out / "skus.csv", ["sku", "supplier", "unit_cost", "lead_time_days", "on_hand", "pack_size", "moq"], skus)
    _w(out / "weekly_demand.csv", ["sku", "week", "units"], demand)
    _w(out / "deliveries.csv", ["sku", "supplier", "on_time", "fill_rate", "actual_lead_days"], orders)
    _w(out / "suppliers.csv", ["supplier", "name"], [(s[0], s[1]) for s in SUPPLIERS])


def _w(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


if __name__ == "__main__":
    generate("data")
