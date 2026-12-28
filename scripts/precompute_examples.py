"""Pre-compute household impact data for the 3 example households.

Runs the household server's own calculation, so an example shows what a visitor
gets for the same household. Install the versions that modal_app.py pins.

Usage:
    python scripts/precompute_examples.py
"""

import json
import os
import sys
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_versions import HOUSEHOLD_MODEL_VERSIONS

OUTPUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "frontend",
    "public",
    "data",
    "examples",
)

YEAR = 2026
MAX_EARNINGS = 200000

EXAMPLES = [
    {
        "id": "nyc_single_parent",
        "label": "Single parent, 1 child (NYC)",
        "age_head": 30,
        "age_spouse": None,
        "dependent_ages": [3],
        "income": 35000,
        "state_code": "NY",
        "in_nyc": True,
    },
    {
        "id": "in_married_2kids",
        "label": "Married couple, 2 children (IN)",
        "age_head": 35,
        "age_spouse": 33,
        "dependent_ages": [4, 8],
        "income": 55000,
        "state_code": "IN",
        "in_nyc": False,
    },
    {
        "id": "ca_married_nokids",
        "label": "Married couple, no children (CA)",
        "age_head": 40,
        "age_spouse": 38,
        "dependent_ages": [],
        "income": 80000,
        "state_code": "CA",
        "in_nyc": False,
    },
]


def _round_list(values: list[float], decimals: int = 2) -> list[float]:
    return [round(value, decimals) for value in values]


def precompute_example(ex: dict) -> dict:
    """The household server's own answer for one example, rounded for the file."""
    # Imported here: another model version can fail to import before its check.
    from household_calculation import calculate_household_impact

    check_loaded_models()
    result = calculate_household_impact(
        {
            "age_head": ex["age_head"],
            "age_spouse": ex["age_spouse"],
            "dependent_ages": ex["dependent_ages"],
            "income": ex["income"],
            "year": YEAR,
            "max_earnings": MAX_EARNINGS,
            "state_code": ex["state_code"],
            "in_nyc": ex["in_nyc"],
        }
    )
    return round_result(result)


def round_result(result: dict) -> dict:
    return {
        "income_range": _round_list(result["income_range"], 0),
        "net_income_change": _round_list(result["net_income_change"]),
        "baseline_net_income": _round_list(result["baseline_net_income"]),
        "reform_net_income": _round_list(result["reform_net_income"]),
        "baseline_mtr": _round_list(result["baseline_mtr"], 4),
        "reform_mtr": _round_list(result["reform_mtr"], 4),
        "benefit_at_income": {
            name: round(value, 2)
            for name, value in result["benefit_at_income"].items()
        },
        "x_axis_max": MAX_EARNINGS,
    }


def check_model_versions():
    for name, expected in HOUSEHOLD_MODEL_VERSIONS.items():
        try:
            package = distribution(name)
        except PackageNotFoundError:
            raise SystemExit(f"Expected {name}=={expected}, found no package metadata.")
        if package.version != expected:
            raise SystemExit(f"Expected {name}=={expected}, found {package.version}.")


def check_loaded_models():
    """A local checkout can shadow the package that supplied the metadata."""
    for name, expected in HOUSEHOLD_MODEL_VERSIONS.items():
        package = distribution(name)
        module = name.replace("-", "_")
        loaded = Path(sys.modules[module].__file__).resolve()
        if loaded != package.locate_file(f"{module}/__init__.py").resolve():
            raise SystemExit(f"Expected {name}=={expected}, but imported {loaded}.")


def main():
    check_model_versions()
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for ex in EXAMPLES:
        print(f"\n[{ex['id']}] {ex['label']}...")
        result = precompute_example(ex)

        path = os.path.join(OUTPUT_DIR, f"{ex['id']}.json")
        with open(path, "w") as f:
            json.dump(result, f)
        size_kb = os.path.getsize(path) / 1024
        print(f"  Saved: {path} ({size_kb:.1f} KB)")

    print("\nDone.")


if __name__ == "__main__":
    main()
