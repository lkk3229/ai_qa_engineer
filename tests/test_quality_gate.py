import pytest

from app.quality_gate import check_quality_gate


@pytest.mark.parametrize(
    "coverage, expected",
    [
        (100, True),
        (90, True),
        (80, True),
        (75, False),
        (50, False),
        (0, False)
    ]
)
def test_quality_gate(coverage, expected):

    result = {
        "coverage_percentage": coverage
    }

    assert check_quality_gate(
        result,
        min_coverage=80
    ) is expected


def test_invalid_threshold():

    with pytest.raises(ValueError):
        check_quality_gate(
            {"coverage_percentage": 90},
            min_coverage=120
        )


def test_invalid_coverage():

    with pytest.raises(ValueError):
        check_quality_gate(
            {"coverage_percentage": -10}
        )