import json
from ollama import chat


def generate_test_cases(requirement: str) -> dict:

    # Validate input
    if not requirement or not requirement.strip():
        raise ValueError("Requirement cannot be empty")

    # Prepare prompt
    prompt = f"""
    You are a Senior QA Engineer.

    Generate exactly 5 software test cases
    for the following requirement:

    {requirement}

    Requirements:
    - Include positive and negative scenarios.
    - Generate unique test case IDs.
    - Provide clear test steps.
    - Provide expected results.
    - Do not invent application behavior.

    Return a JSON object with this structure:

    {{
        "test_cases": [
            {{
                "test_case_id": "TC001",
                "scenario": "Valid login",
                "test_type": "positive",
                "steps": [
                    "Enter valid username",
                    "Enter valid password",
                    "Click Login"
                ],
                "expected_result": "Login successful"
            }}
        ]
    }}
    """

    # Call Ollama
    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        format="json"
    )

    # Extract response
    result = response.message.content

    if not result or not result.strip():
        raise ValueError("LLM returned an empty response")

    # Convert JSON string to Python dictionary
    try:
        test_cases = json.loads(result)

    except json.JSONDecodeError as error:
        raise ValueError(
            "LLM returned invalid JSON"
        ) from error

    validate_test_cases(test_cases)

    return test_cases

def validate_test_cases(data: dict) -> bool:

    if not isinstance(data, dict):
        raise ValueError("Response must be a JSON object")

    if "test_cases" not in data:
        raise ValueError("Missing test_cases field")

    test_cases = data["test_cases"]

    if not isinstance(test_cases, list):
        raise ValueError("test_cases must be a list")

    if len(test_cases) != 5:
        raise ValueError("Exactly 5 test cases are required")

    required_fields = [
        "test_case_id",
        "scenario",
        "test_type",
        "steps",
        "expected_result"
    ]

    ids = set()
    types = set()

    for case in test_cases:

        if not isinstance(case, dict):
            raise ValueError("Each test case must be an object")

        for field in required_fields:

            if field not in case:
                raise ValueError(
                    f"Missing required field: {field}"
                )

        for field in [
            "test_case_id",
            "scenario",
            "test_type",
            "expected_result"
        ]:
            if not isinstance(case[field], str) or not case[field].strip():
                raise ValueError(f"Invalid or empty field: {field}")

        if (
            not isinstance(case["steps"], list)
            or not case["steps"]
            or any(
                not isinstance(step, str) or not step.strip()
                for step in case["steps"]
            )
        ):
            raise ValueError("Steps must be a non-empty list of strings")

        case_id = case["test_case_id"]

        if case_id in ids:
            raise ValueError("Duplicate test case ID")

        ids.add(case_id)

        test_type = case["test_type"].lower()

        if test_type not in {"positive", "negative"}:
            raise ValueError("Invalid test type")

        types.add(test_type)

    if not {"positive", "negative"}.issubset(types):
        raise ValueError(
            "Both positive and negative scenarios are required"
        )

    return True

if __name__ == "__main__":

    requirement = """
    User should be able to log in
    using a valid username and password.
    """

    result = generate_test_cases(requirement)

    print(json.dumps(result, indent=4))