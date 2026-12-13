def check_quality_gate(
    coverage_result: dict,
    min_coverage: float = 80
) -> bool:

    if not 0 <= min_coverage <= 100:
        raise ValueError(
            "Coverage threshold must be between 0 and 100"
        )

    coverage = coverage_result["coverage_percentage"]

    if not 0 <= coverage <= 100:
        raise ValueError(
            "Coverage percentage must be between 0 and 100"
        )

    return coverage >= min_coverage