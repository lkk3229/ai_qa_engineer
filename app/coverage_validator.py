def validate_coverage(
    generated_cases: dict,
    expected_scenarios: list
) -> dict:

    test_cases = generated_cases["test_cases"]

    generated_text = " ".join(
        case["scenario"].lower()
        for case in test_cases
    )

    covered = []
    missing = []

    for expected in expected_scenarios:

        if expected.lower() in generated_text:
            covered.append(expected)
        else:
            missing.append(expected)

    coverage = (
        len(covered) / len(expected_scenarios) * 100
        if expected_scenarios else 0
    )

    return {
        "coverage_percentage": round(coverage, 2),
        "covered_scenarios": covered,
        "missing_scenarios": missing
    }