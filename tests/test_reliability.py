import json

import httpx
import pytest

from unittest.mock import patch, MagicMock
from ollama import ResponseError

from app.ollama_client import chat_with_retry
from app.case_generator import generate_test_cases

from app.exceptions import (
    LLMConnectionError,
    LLMTimeoutError,
    LLMModelNotFoundError,
    LLMResponseError,
    LLMInvalidResponseError
)


@patch("app.ollama_client.Client")
def test_successful_response(mock_client):

    mock_client.return_value.chat.return_value.message.content = (
        '{"test_cases": []}'
    )

    result = chat_with_retry("Generate test cases")

    assert json.loads(result) == {"test_cases": []}

    mock_client.return_value.chat.assert_called_once()


@patch("app.ollama_client.Client")
def test_connection_failure(mock_client):

    mock_client.return_value.chat.side_effect = ConnectionError(
        "Connection refused"
    )

    with pytest.raises(LLMConnectionError):
        chat_with_retry("Generate test cases")


@patch("app.ollama_client.Client")
def test_model_not_found(mock_client):

    mock_client.return_value.chat.side_effect = ResponseError(
        "Model not found",
        status_code=404
    )

    with pytest.raises(LLMModelNotFoundError):
        chat_with_retry("Generate test cases")


@patch("app.ollama_client.time.sleep")
@patch("app.ollama_client.Client")
def test_timeout_retry(mock_client, mock_sleep):

    mock_client.return_value.chat.side_effect = (
        httpx.ReadTimeout("Request timed out")
    )

    with pytest.raises(LLMTimeoutError):
        chat_with_retry(
            "Generate test cases",
            max_retries=2
        )

    assert mock_client.return_value.chat.call_count == 3

    assert mock_sleep.call_count == 2


@patch("app.ollama_client.time.sleep")
@patch("app.ollama_client.Client")
def test_retry_then_success(mock_client, mock_sleep):

    success = MagicMock()
    success.message.content = '{"test_cases": []}'

    mock_client.return_value.chat.side_effect = [
        httpx.ReadTimeout("Temporary timeout"),
        success
    ]

    result = chat_with_retry(
        "Generate test cases",
        max_retries=2
    )

    assert json.loads(result) == {"test_cases": []}

    assert mock_client.return_value.chat.call_count == 2

    mock_sleep.assert_called_once()


@patch("app.ollama_client.Client")
def test_non_retryable_error(mock_client):

    mock_client.return_value.chat.side_effect = ResponseError(
        "Bad request",
        status_code=400
    )

    with pytest.raises(LLMResponseError):
        chat_with_retry("Generate test cases")

    mock_client.return_value.chat.assert_called_once()


@patch("app.case_generator.chat_with_retry")
def test_invalid_json(mock_chat):

    mock_chat.return_value = "This is not JSON"

    with pytest.raises(LLMInvalidResponseError):
        generate_test_cases("Generate login test cases")


@patch("app.case_generator.chat_with_retry")
def test_invalid_schema(mock_chat):

    mock_chat.return_value = json.dumps({
        "test_cases": []
    })

    with pytest.raises(LLMInvalidResponseError):
        generate_test_cases("Generate login test cases")
        
@patch("app.case_generator.chat_with_retry")
def test_validation_retry_then_success(
    mock_chat,
    valid_test_cases
):

    invalid_response = {
        "test_cases": []
    }

    mock_chat.side_effect = [
        json.dumps(invalid_response),
        json.dumps(valid_test_cases)
    ]

    result = generate_test_cases(
        requirement="Generate login test cases",
        count=5,
        max_validation_retries=2
    )

    assert len(result["test_cases"]) == 5

    assert mock_chat.call_count == 2