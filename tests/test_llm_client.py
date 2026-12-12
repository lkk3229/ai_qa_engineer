import pytest
from unittest.mock import patch

from app.openai_client import ask_openai


def test_empty_requirement():
    with pytest.raises(ValueError):
        ask_openai("")


def test_whitespace_requirement():
    with pytest.raises(ValueError):
        ask_openai("   ")


@patch("app.openai_client.client.responses.create")
def test_successful_api_response(mock_create):

    mock_create.return_value.output_text = (
        "1. Valid login\n"
        "2. Invalid password\n"
        "3. Empty username"
    )

    result = ask_openai("Test login functionality")

    assert "Valid login" in result
    assert "Invalid password" in result
    mock_create.assert_called_once()