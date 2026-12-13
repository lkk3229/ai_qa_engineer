import json
import time

from app.logger_config import logger
from app.prompt_manager import build_test_case_prompt
from app.ollama_client import chat_with_retry
from app.exceptions import LLMInvalidResponseError


def generate_test_cases(
    requirement: str,
    count: int = 5,
    max_validation_retries: int = 2
) -> dict:

    if (
        type(max_validation_retries) is not int
        or max_validation_retries < 0
    ):
        raise ValueError(
            "max_validation_retries must be non-negative"
        )

    prompt = build_test_case_prompt(
        requirement=requirement,
        count=count
    )

    start_time = time.perf_counter()

    logger.info(
        "Test generation started | count=%s",
        count
    )

    last_error = None

    for attempt in range(max_validation_retries + 1):

        logger.info(
            "Generation attempt %s/%s",
            attempt + 1,
            max_validation_retries + 1
        )

        try:

            result = chat_with_retry(prompt)

            test_cases = json.loads(result)

            validate_test_cases(
                test_cases,
                expected_count=count
            )

            elapsed = time.perf_counter() - start_time

            logger.info(
                "Test generation successful | "
                "attempt=%s | duration=%.3f seconds",
                attempt + 1,
                elapsed
            )

            return test_cases

        except (json.JSONDecodeError, ValueError) as error:

            last_error = error

            logger.warning(
                "Response validation failed | "
                "attempt=%s | error=%s",
                attempt + 1,
                type(error).__name__
            )

            if attempt < max_validation_retries:

                prompt = (
                    build_test_case_prompt(
                        requirement=requirement,
                        count=count
                    )
                    + "\n\nIMPORTANT CORRECTION:\n"
                    + "Your previous response failed validation.\n"
                    + f"Validation error: {error}\n"
                    + "Regenerate the complete JSON response.\n"
                    + f"Generate exactly {count} test cases.\n"
                    + "Include at least one positive scenario.\n"
                    + "Include at least one negative scenario.\n"
                    + "Follow all required JSON fields."
                )

    elapsed = time.perf_counter() - start_time

    logger.error(
        "Test generation failed | "
        "attempts=%s | duration=%.3f seconds",
        max_validation_retries + 1,
        elapsed
    )

    raise LLMInvalidResponseError(
        f"AI response validation failed after "
        f"{max_validation_retries + 1} attempts: "
        f"{last_error}"
    )
    
def validate_test_cases(
    data: dict,
    expected_count: int = 5
) -> bool:


    if not isinstance(data, dict):
        raise ValueError("Response must be a JSON object")

    if "test_cases" not in data:
        raise ValueError("Missing test_cases field")

    test_cases = data["test_cases"]

    if not isinstance(test_cases, list):
        raise ValueError("test_cases must be a list")

    if len(test_cases) != expected_count:
        raise ValueError(
        f"Exactly {expected_count} test cases are required"
    )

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
    An e-commerce application allows customers
    to add products to their shopping cart.

    Customers can:
    1. Add a product.
    2. Update product quantity.
    3. Remove a product.
    4. View the cart total.
    """

    result = generate_test_cases(
        requirement=requirement,
        count=5
    )

    print(json.dumps(result, indent=4))