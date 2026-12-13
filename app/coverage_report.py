import json
from pathlib import Path

from app.coverage_validator import validate_coverage
from app.quality_gate import check_quality_gate


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "golden_test_cases.json"

REPORT_DIR = BASE_DIR / "reports"


def generate_coverage_report():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    report = []

    for dataset in data["golden_datasets"]:

        generated_cases = {
            "test_cases": [
                {"scenario": scenario}
                for scenario in dataset["generated_scenarios"]
            ]
        }

        coverage = validate_coverage(
            generated_cases,
            dataset["expected_scenarios"]
        )

        quality_passed = check_quality_gate(
            coverage,
            min_coverage=80
        )

        report.append({
            "requirement_id": dataset["requirement_id"],
            "module": dataset["module"],
            "coverage_percentage": coverage["coverage_percentage"],
            "missing_scenarios": coverage["missing_scenarios"],
            "quality_gate": "PASS" if quality_passed else "FAIL"
        })

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_file = REPORT_DIR / "coverage_report.json"

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report


if __name__ == "__main__":

    results = generate_coverage_report()

    for result in results:

        print(
            f"{result['requirement_id']} | "
            f"{result['module']} | "
            f"Coverage: {result['coverage_percentage']}% | "
            f"Quality Gate: {result['quality_gate']}"
        )