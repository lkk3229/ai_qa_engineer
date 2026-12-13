import json
from pathlib import Path

import pytest
from unittest.mock import patch
from app.coverage_validator import validate_coverage

from app.case_generator import (
    generate_test_cases,
    validate_test_cases
)


# Locate project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate JSON dataset
DATA_FILE = BASE_DIR / "data" / "requirements.json"


# Load requirements
def load_requirements():

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["requirements"]


# Parameterized test
@pytest.mark.parametrize(
    "requirement",
    load_requirements(),
    ids=lambda req: req["requirement_id"]
)
def test_requirement_data(requirement):

    assert requirement["requirement_id"]

    assert requirement["module"]

    assert requirement["description"]

    assert requirement["test_case_count"] > 0

    assert len(requirement["expected_scenarios"]) > 0
    
@pytest.mark.parametrize(
    "requirement",
    load_requirements(),
    ids=lambda req: req["requirement_id"]
)
@patch("app.case_generator.chat_with_retry")
def test_ai_test_case_generation(
    mock_chat,
    requirement
):

    count = requirement["test_case_count"]

    # Create mocked AI-generated test cases
    test_cases = []

    for i in range(1, count + 1):

        test_cases.append({
            "test_case_id": f"TC{i:03}",
            "scenario": f"Test scenario {i}",
            "test_type": (
                "positive" if i == 1 else "negative"
            ),
            "steps": [
                "Open application",
                "Perform test action",
                "Verify result"
            ],
            "expected_result": "Expected behavior"
        })

    mock_response = {
        "test_cases": test_cases
    }

    # Simulate Ollama response
    mock_chat.return_value = json.dumps(mock_response)

    # Execute actual application logic
    result = generate_test_cases(
        requirement=requirement["description"],
        count=count
    )

    # Validate generated test cases
    assert len(result["test_cases"]) == count

    assert validate_test_cases(
        result,
        expected_count=count
    ) is True

    # Verify mocked Ollama was called
    mock_chat.assert_called_once()
    
@pytest.mark.parametrize(
    "requirement",
    load_requirements(),
    ids=lambda req: req["requirement_id"]
)
def test_requirement_coverage(requirement):

    expected = requirement["expected_scenarios"]

    # Simulate generated AI test cases
    generated_cases = {
        "test_cases": [
            {
                "scenario": scenario
            }
            for scenario in expected
        ]
    }

    # Validate coverage
    result = validate_coverage(
        generated_cases,
        expected
    )

    assert result["coverage_percentage"] == 100

    assert result["missing_scenarios"] == []