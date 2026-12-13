import time
import httpx

from ollama import chat, Client, ResponseError

from app.logger_config import logger

from app.exceptions import (
    LLMConnectionError,
    LLMTimeoutError,
    LLMModelNotFoundError,
    LLMResponseError
)


# --------------------------------------------------
# Reliable Ollama Client with Retry and Logging
# --------------------------------------------------

def chat_with_retry(
    prompt: str,
    model: str = "qwen3.5:4b",
    max_retries: int = 2,
    timeout: float = 300
) -> str:

    # Validate prompt
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    # Validate retry count
    if type(max_retries) is not int or max_retries < 0:
        raise ValueError("max_retries must be non-negative")

    # Validate timeout
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not 0 < timeout < float("inf")
    ):
        raise ValueError("timeout must be a positive finite number")

    # Create Ollama client
    client = Client(timeout=timeout)

    # Retry loop
    for attempt in range(max_retries + 1):

        logger.info(
            "Ollama request attempt %s/%s | model=%s",
            attempt + 1,
            max_retries + 1,
            model
        )

        try:
            # Send request to Ollama
            response = client.chat(
    model=model,
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ],
    format="json",
    think=False,
    options={
        "temperature": 0,
        "num_ctx": 2048,
        "num_predict": 1200
    }
)

            # Extract response
            result = response.message.content

            if not result or not result.strip():
                raise ValueError(
                    "LLM returned an empty response"
                )

            # Log successful request
            logger.info(
                "Ollama request successful | model=%s",
                model
            )

            return result

        # ------------------------------------------
        # Handle Ollama API errors
        # ------------------------------------------
        except ResponseError as error:

            logger.warning(
                "Ollama API error | status=%s | attempt=%s",
                error.status_code,
                attempt + 1
            )

            # Model not found
            if error.status_code == 404:

                raise LLMModelNotFoundError(
                    f"Model '{model}' was not found. "
                    f"Run: ollama pull {model}"
                ) from error

            # Retry temporary server errors
            if error.status_code in (429, 500, 502, 503, 504):

                if attempt < max_retries:

                    logger.info(
                        "Retrying Ollama request..."
                    )

                    time.sleep(min(2 ** attempt, 4))
                    continue

            raise LLMResponseError(
                f"Ollama API failed with status "
                f"{error.status_code}: {error}"
            ) from error

        # ------------------------------------------
        # Handle timeout errors
        # ------------------------------------------
        except httpx.TimeoutException as error:

            logger.warning(
                "Ollama timeout | attempt=%s",
                attempt + 1
            )

            if attempt < max_retries:

                logger.info(
                    "Retrying after timeout..."
                )

                time.sleep(min(2 ** attempt, 4))
                continue

            raise LLMTimeoutError(
                f"Ollama request timed out after "
                f"{max_retries + 1} attempts."
            ) from error

        # ------------------------------------------
        # Handle connection errors
        # ------------------------------------------
        except (httpx.ConnectError, ConnectionError) as error:

            logger.error(
                "Cannot connect to Ollama | attempt=%s",
                attempt + 1
            )

            raise LLMConnectionError(
                "Cannot connect to Ollama. "
                "Verify that the Ollama application is running."
            ) from error


# --------------------------------------------------
# Basic Ollama Client - Lesson 1
# --------------------------------------------------

def ask_ollama(requirement: str) -> str:

    if not requirement or not requirement.strip():
        raise ValueError(
            "Requirement cannot be empty"
        )

    response = chat(
        model="qwen3.5:4b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a Senior QA Automation Engineer. "
                    "Generate clear and useful software test cases."
                )
            },
            {
                "role": "user",
                "content": requirement
            }
        ]
    )

    result = response.message.content

    if not result or not result.strip():
        raise ValueError(
            "LLM returned an empty response"
        )

    return result


# --------------------------------------------------
# Main Execution
# --------------------------------------------------

if __name__ == "__main__":

    requirement = """
    Generate 5 test scenarios for login functionality.

    Include:
    1. Test Case ID
    2. Test Scenario
    3. Test Steps
    4. Expected Result

    Cover positive and negative scenarios.
    """

    result = ask_ollama(requirement)

    print(result)