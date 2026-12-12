import pytest
import json
from unittest.mock import patch, MagicMock

from app.case_generator import (
    generate_test_cases,
    validate_test_cases
)


@pytest.fixture
def valid_test_cases():

    cases = []

    for i in range(1, 6):

        cases.append({
            "test_case_id": f"TC{i:03}",
            "scenario": f"Login scenario {i}",
            "test_type": (
                "positive" if i == 1 else "negative"
            ),
            "steps": [
                "Open login page",
                "Enter credentials",
                "Click Login"
            ],
            "expected_result": "Expected login behavior"
        })

    return {"test_cases": cases}


def test_valid_test_cases(valid_test_cases):

    assert validate_test_cases(valid_test_cases) is True


def test_missing_test_cases_field():

    with pytest.raises(ValueError):
        validate_test_cases({})


def test_less_than_five_test_cases(valid_test_cases):

    valid_test_cases["test_cases"].pop()

    with pytest.raises(ValueError):
        validate_test_cases(valid_test_cases)


def test_duplicate_test_case_id(valid_test_cases):

    valid_test_cases["test_cases"][1]["test_case_id"] = "TC001"

    with pytest.raises(ValueError):
        validate_test_cases(valid_test_cases)


def test_missing_expected_result(valid_test_cases):

    del valid_test_cases["test_cases"][0]["expected_result"]

    with pytest.raises(ValueError):
        validate_test_cases(valid_test_cases)


def test_missing_negative_scenario(valid_test_cases):

    for case in valid_test_cases["test_cases"]:
        case["test_type"] = "positive"

    with pytest.raises(ValueError):
        validate_test_cases(valid_test_cases)
        
@patch("app.case_generator.chat")
def test_generate_test_cases(mock_chat, valid_test_cases):

    mock_response = MagicMock()

    mock_response.message.content = json.dumps(valid_test_cases)

    mock_chat.return_value = mock_response

    result = generate_test_cases(
        "Generate login test cases"
    )

    assert len(result["test_cases"]) == 5

    assert validate_test_cases(result) is True

    mock_chat.assert_called_once()