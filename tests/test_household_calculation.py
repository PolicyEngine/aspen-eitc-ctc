import sys
import unittest
from pathlib import Path


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from household_calculation import (
    _marginal_tax_rates,
    calculate_household_impact,
)


class MarginalTaxRatesTest(unittest.TestCase):
    def test_each_point_has_the_rate_of_the_step_above_it(self):
        rates = _marginal_tax_rates([0, 100, 200, 300], [50, 150, 200, 180])

        for rate, expected in zip(rates, [0, 0.5, 1.2, 1.2], strict=True):
            self.assertAlmostEqual(rate, expected)


class HouseholdImpactTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = calculate_household_impact(
            {
                "age_head": 30,
                "age_spouse": None,
                "dependent_ages": [3],
                "income": 25_000,
                "year": 2026,
                "max_earnings": 200_000,
                "state_code": "IA",
                "in_nyc": False,
            }
        )

    def test_high_earners_pay_an_ordinary_rate(self):
        point = self.result["income_range"].index(100_000)

        for name in ("baseline_mtr", "reform_mtr"):
            self.assertGreater(self.result[name][point], 0.2)
            self.assertLess(self.result[name][point], 0.6)

    def test_the_reform_raises_net_income_for_a_low_paid_parent(self):
        self.assertGreater(self.result["benefit_at_income"]["difference"], 0)


if __name__ == "__main__":
    unittest.main()
