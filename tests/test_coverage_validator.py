import pytest

from app.coverage_validator import validate_coverage


def test_full_coverage():

    generated_cases = {
        "test_cases": [
            {"scenario": "Add product to cart"},
            {"scenario": "Update quantity"},
            {"scenario": "Remove product"},
            {"scenario": "View cart total"}
        ]
    }

    expected = [
        "Add product",
        "Update quantity",
        "Remove product",
        "View cart total"
    ]

    result = validate_coverage(
        generated_cases,
        expected
    )

    assert result["coverage_percentage"] == 100
    assert result["missing_scenarios"] == []


def test_partial_coverage():

    generated_cases = {
        "test_cases": [
            {"scenario": "Add product to cart"},
            {"scenario": "Update quantity"},
            {"scenario": "View cart total"}
        ]
    }

    expected = [
        "Add product",
        "Update quantity",
        "Remove product",
        "View cart total"
    ]

    result = validate_coverage(
        generated_cases,
        expected
    )

    assert result["coverage_percentage"] == 75
    assert "Remove product" in result["missing_scenarios"]


def test_no_coverage():

    generated_cases = {
        "test_cases": [
            {"scenario": "User login"},
            {"scenario": "Password reset"}
        ]
    }

    expected = [
        "Add product",
        "Remove product"
    ]

    result = validate_coverage(
        generated_cases,
        expected
    )

    assert result["coverage_percentage"] == 0
    assert len(result["missing_scenarios"]) == 2