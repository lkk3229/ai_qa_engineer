import pytest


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