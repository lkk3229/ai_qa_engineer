import pytest

from app.coverage_validator import validate_coverage
from app.quality_gate import check_quality_gate


@pytest.mark.parametrize(
    "generated_scenarios, expected_scenarios",
    [
        (
            [
                "Add product",
                "Update quantity",
                "Remove product",
                "View cart total"
            ],
            [
                "Add product",
                "Update quantity",
                "Remove product",
                "View cart total"
            ]
        )
    ]
)
def test_requirement_quality_gate(
    generated_scenarios,
    expected_scenarios
):

    generated_cases = {
        "test_cases": [
            {"scenario": scenario}
            for scenario in generated_scenarios
        ]
    }

    result = validate_coverage(
        generated_cases,
        expected_scenarios
    )

    assert check_quality_gate(
        result,
        min_coverage=80
    ), (
        f"Quality gate failed. "
        f"Coverage: {result['coverage_percentage']}%. "
        f"Missing: {result['missing_scenarios']}"
    )