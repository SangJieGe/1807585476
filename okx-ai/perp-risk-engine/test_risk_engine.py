import unittest

from risk_engine import RiskInput, calculate_risk


class RiskEngineTest(unittest.TestCase):
    def test_long_position(self):
        result = calculate_risk(
            RiskInput(1000, 1, 100000, 98000, 20, "long")
        )
        self.assertAlmostEqual(result["risk_budget_usdt"], 10)
        self.assertAlmostEqual(result["quantity"], 0.005)
        self.assertAlmostEqual(result["position_notional_usdt"], 500)
        self.assertAlmostEqual(result["initial_margin_usdt"], 25)

    def test_short_position(self):
        result = calculate_risk(
            RiskInput(1000, 2, 100000, 102000, 10, "short")
        )
        self.assertAlmostEqual(result["risk_budget_usdt"], 20)
        self.assertAlmostEqual(result["quantity"], 0.01)
        self.assertAlmostEqual(result["position_notional_usdt"], 1000)

    def test_invalid_stop_direction(self):
        with self.assertRaises(ValueError):
            calculate_risk(RiskInput(1000, 1, 100000, 101000, 10, "long"))


if __name__ == "__main__":
    unittest.main()
