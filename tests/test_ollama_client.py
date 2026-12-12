import pytest
from unittest.mock import patch

from app.ollama_client import ask_ollama


def test_empty_requirement():

    with pytest.raises(ValueError):
        ask_ollama("")


def test_whitespace_requirement():

    with pytest.raises(ValueError):
        ask_ollama("   ")


@patch("app.ollama_client.chat")
def test_successful_response(mock_chat):

    mock_chat.return_value.message.content = (
        "TC001: Valid login\n"
        "TC002: Invalid password\n"
        "TC003: Empty username"
    )

    result = ask_ollama("Generate login test cases")

    assert "Valid login" in result
    assert "Invalid password" in result

    mock_chat.assert_called_once()


@patch("app.ollama_client.chat")
def test_empty_llm_response(mock_chat):

    mock_chat.return_value.message.content = ""

    with pytest.raises(ValueError):
        ask_ollama("Generate login test cases")