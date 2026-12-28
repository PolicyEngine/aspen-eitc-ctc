"""Household model versions shared with the calculator's Model note."""

import json
from pathlib import Path


VERSIONS_FILE = Path("frontend/lib/data/modelVersions.json")
HOUSEHOLD_MODEL_VERSIONS = json.loads(
    (Path(__file__).resolve().parents[1] / VERSIONS_FILE).read_text()
)
