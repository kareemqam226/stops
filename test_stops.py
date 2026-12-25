import unittest

from stops import (CONTRACTS, atr, contracts_allowed, risk_for_stop,
                   round_trip_cost, stop_distance, table, true_ranges)


def bars(prices):
    return [{"ts": str(i), "open": p, "high": p + 2, "low": p - 2, "close": p}
            for i, p in enumerate(prices)]


class TestAtr(unittest.TestCase):
    def test_true_ranges_count(self):
        self.assertEqual(len(true_ranges(bars([1, 2, 3, 4]))), 3)

    def test_true_range_uses_gaps(self):
        b = [{"ts": "0", "open": 10, "high": 11, "low": 9, "close": 10},
             {"ts": "1", "open": 20, "high": 22, "low": 19, "close": 21}]
        self.assertAlmostEqual(true_ranges(b)[0], 12)

    def test_atr_needs_enough_bars(self):
        self.assertIsNone(atr(bars([1, 2, 3]), period=14))

    def test_atr_is_mean_of_last_period(self):
        b = bars([100 + i for i in range(20)])
        self.assertAlmostEqual(atr(b, period=14), 4.0)


class TestSizing(unittest.TestCase):
    def test_stop_distance_scales(self):
        self.assertEqual(stop_distance(10.0, 2.0), 20.0)

    def test_nq_cost(self):
        self.assertAlmostEqual(round_trip_cost(CONTRACTS["NQ"]), 12.5)

    def test_risk_includes_costs(self):
        self.assertAlmostEqual(risk_for_stop(CONTRACTS["NQ"], 10.0), 200.0 + 12.5)

    def test_wide_stop_allows_nothing_on_nq(self):
        self.assertEqual(contracts_allowed(CONTRACTS["NQ"], 100.0), 0)

    def test_micro_allows_something(self):
        self.assertGreaterEqual(contracts_allowed(CONTRACTS["MNQ"], 100.0), 1)

    def test_table_rows(self):
        rows = table(CONTRACTS["NQ"], 50.0, multiples=(1.0, 2.0))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["stop_points"], 50.0)
        self.assertEqual(rows[1]["stop_ticks"], 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
