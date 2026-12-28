import sys
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from household_calculation import (
    _marginal_tax_rates,
    build_household_situation,
    calculate_household_impact,
)
from policyengine_us import Simulation
from reforms import create_aspen_household_reform, create_aspen_reform


class MarginalTaxRatesTest(unittest.TestCase):
    def test_each_point_has_the_rate_of_the_step_above_it(self):
        rates = _marginal_tax_rates([0, 100, 200, 300], [50, 150, 200, 180])

        for rate, expected in zip(rates, [0, 0.5, 1.2, 1.2], strict=True):
            self.assertAlmostEqual(rate, expected)


class HouseholdImpactTest(unittest.TestCase):
    request = {
        "age_head": 30,
        "age_spouse": None,
        "dependent_ages": [3],
        "income": 25_000,
        "year": 2026,
        "max_earnings": 200_000,
        "state_code": "IA",
        "in_nyc": False,
    }

    @classmethod
    def setUpClass(cls):
        cls.result = calculate_household_impact(cls.request)

    def test_hours_are_set_even_at_zero_earnings(self):
        situation = build_household_situation({**self.request, "income": 0})
        self.assertEqual(
            situation["people"]["you"]["weekly_hours_worked_before_lsr"],
            {"2026": 35},
        )

    def test_rates_match_each_net_income_curve(self):
        incomes = self.result["income_range"]
        for policy in ("baseline", "reform"):
            net = self.result[f"{policy}_net_income"]
            rates = self.result[f"{policy}_mtr"]
            self.assertEqual(len(rates), len(incomes))
            for i, rate in enumerate(rates):
                start = min(i, len(incomes) - 2)
                gain = net[start + 1] - net[start]
                step = incomes[start + 1] - incomes[start]
                self.assertAlmostEqual(rate, 1 - gain / step, msg=f"{policy} at {i}")

    def test_household_reform_omits_only_the_compatibility_reform(self):
        with patch("reforms.create_microsimulation_compatibility_reform") as compatibility:
            national = create_aspen_reform()
        self.assertIs(national[3], compatibility.return_value)
        with patch("reforms.create_aspen_reform", return_value=national):
            household = create_aspen_household_reform()
        self.assertEqual(household, national[:3] + national[4:])

    def test_earnings_are_taxed_under_the_household_reform(self):
        simulation = Simulation(
            situation=build_household_situation(self.request),
            reform=create_aspen_household_reform(),
        )
        point = self.result["income_range"].index(100_000)
        self.assertGreater(simulation.calculate("income_tax", 2026)[point], 0)

    def test_high_earners_pay_an_ordinary_rate(self):
        point = self.result["income_range"].index(100_000)

        for name in ("baseline_mtr", "reform_mtr"):
            self.assertGreater(self.result[name][point], 0.2)
            self.assertLess(self.result[name][point], 0.6)

    def test_the_reform_raises_net_income_for_a_low_paid_parent(self):
        self.assertGreater(self.result["benefit_at_income"]["difference"], 0)


if __name__ == "__main__":
    unittest.main()
