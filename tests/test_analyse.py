import sys, tempfile, unittest
sys.path.insert(0, "src")
from replenish import analyse, generate


class T(unittest.TestCase):
    def test_abc_covers_value_in_order(self):
        c = analyse.abc_classes({"a": 80, "b": 15, "c": 5})
        self.assertEqual(c, {"a": "A", "b": "B", "c": "C"})

    def test_xyz(self):
        self.assertEqual(analyse.xyz_class([10, 10, 10, 10])[0], "X")
        self.assertEqual(analyse.xyz_class([0, 0, 0, 40])[0], "Z")
        self.assertEqual(analyse.xyz_class([0, 0])[0], "Z")

    def test_safety_stock_zero_when_demand_constant(self):
        self.assertEqual(analyse.safety_stock([5] * 10, 14), 0)

    def test_safety_stock_grows_with_lead_time(self):
        w = [1, 9, 2, 8, 3, 7]
        self.assertGreater(analyse.safety_stock(w, 28), analyse.safety_stock(w, 7))

    def test_reorder_point_hand_check(self):
        w = [10, 10, 10, 10]  # 10/week, 14 days = 20 units, no variance
        self.assertAlmostEqual(analyse.reorder_point(w, 14), 20)

    def test_status(self):
        self.assertEqual(analyse.stock_status(0, 5, 2), "stockout")
        self.assertEqual(analyse.stock_status(4, 5, 2), "reorder now")
        self.assertEqual(analyse.stock_status(100, 5, 2), "overstock")
        self.assertEqual(analyse.stock_status(20, 5, 2), "ok")

    def test_otif_needs_on_time_and_filled(self):
        d = [{"supplier": "S", "on_time": "1", "fill_rate": "0.99"},
             {"supplier": "S", "on_time": "1", "fill_rate": "0.80"},
             {"supplier": "S", "on_time": "0", "fill_rate": "1.0"},
             {"supplier": "S", "on_time": "1", "fill_rate": "0.95"}]
        self.assertEqual(analyse.supplier_otif(d)["S"], 0.5)

    def test_deterministic_generation(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            generate.generate(a); generate.generate(b)
            self.assertEqual(open(a + "/weekly_demand.csv").read(), open(b + "/weekly_demand.csv").read())

    def test_pipeline_runs(self):
        with tempfile.TemporaryDirectory() as a:
            generate.generate(a)
            rows, otif = analyse.run(a)
            self.assertEqual(len(rows), 50)
            self.assertTrue(all(0 <= v <= 1 for v in otif.values()))


if __name__ == "__main__":
    unittest.main()
