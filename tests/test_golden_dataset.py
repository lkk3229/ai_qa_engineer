import json
from pathlib import Path

import pytest

from app.coverage_validator import validate_coverage
from app.quality_gate import check_quality_gate


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "golden_test_cases.json"


def load_golden_dataset():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["golden_datasets"]


@pytest.mark.parametrize(
    "dataset",
    load_golden_dataset(),
    ids=lambda data: data["requirement_id"]
)
def test_golden_dataset(dataset):

    # Step 1: Prepare generated test cases
    generated_cases = {
        "test_cases": [
            {"scenario": scenario}
            for scenario in dataset["generated_scenarios"]
        ]
    }

    # Step 2: Calculate requirement coverage
    result = validate_coverage(
        generated_cases,
        dataset["expected_scenarios"]
    )

    # Step 3: Check minimum coverage threshold
    quality_passed = check_quality_gate(
        result,
        min_coverage=80
    )

    # Step 4: Display results
    print(
        f"\nRequirement: {dataset['requirement_id']}"
    )

    print(
        f"Coverage: {result['coverage_percentage']}%"
    )

    print(
        f"Missing: {result['missing_scenarios']}"
    )

    print(
        f"Quality Gate: {'PASS' if quality_passed else 'FAIL'}"
    )

    # Step 5: Validate coverage calculation
    assert 0 <= result["coverage_percentage"] <= 100