import random, sys, unittest
sys.path.insert(0, "src")
from replenish import orders, sim


class Orders(unittest.TestCase):
    def test_rounds_up_to_pack_and_respects_moq(self):
        self.assertEqual(orders.order_qty(on_hand=11, reorder_point=50, avg_weekly=10, pack=12, moq=0), 60)  # need 59 -> 5 packs of 12
        self.assertEqual(orders.order_qty(10, 50, 10, pack=12, moq=120), 120)

    def test_no_order_when_stock_covers(self):
        self.assertEqual(orders.order_qty(500, 50, 10, 12, 12), 0)

    def test_budget_defers_not_shrinks(self):
        plan = [{"sku": "A", "supplier": "S", "status": "reorder now", "on_hand": 0, "reorder_point": 100, "avg_weekly": 10, "weeks_cover": 0.0, "class": "AX"},
                {"sku": "B", "supplier": "S", "status": "reorder now", "on_hand": 10, "reorder_point": 100, "avg_weekly": 10, "weeks_cover": 1.0, "class": "BX"}]
        skus = [{"sku": "A", "pack_size": "1", "moq": "1", "unit_cost": "10"}, {"sku": "B", "pack_size": "1", "moq": "1", "unit_cost": "10"}]
        ordered, deferred, spent = orders.propose(plan, skus, budget=1200)
        self.assertEqual([o["sku"] for o in ordered], ["A"])
        self.assertEqual([d["sku"] for d in deferred], ["B"])
        self.assertLessEqual(spent, 1200)


class Sim(unittest.TestCase):
    def test_no_lead_time_variance_policies_agree(self):
        w = [10, 12, 9, 11] * 26
        a, b, _ = sim.reorder_points(w, 7, [1.0, 1.0, 1.0])
        self.assertAlmostEqual(a, b)

    def test_lead_time_variance_raises_reorder_point(self):
        w = [10, 12, 9, 11] * 26
        a, b, _ = sim.reorder_points(w, 7, [1.0, 1.5, 2.0])
        self.assertGreater(b, a)

    def test_sim_with_ample_stock_serves_everything(self):
        r = sim.simulate([3] * 100, rop=10, q=50, lead_sampler=lambda _: 2, rng=random.Random(1), start_stock=1000)
        self.assertEqual(r["served"], r["demand"])

    def test_sim_with_no_stock_and_no_orders_serves_nothing(self):
        r = sim.simulate([3] * 10, rop=-1, q=0, lead_sampler=lambda _: 2, rng=random.Random(1), start_stock=0)
        self.assertEqual(r["served"], 0)

    def test_daily_split_preserves_units(self):
        d = sim.weekly_to_daily([5, 0, 12], random.Random(1))
        self.assertEqual(sum(d), 17)
        self.assertEqual(len(d), 21)


if __name__ == "__main__":
    unittest.main()
