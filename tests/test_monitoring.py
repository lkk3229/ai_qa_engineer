import json
import logging

from unittest.mock import patch

from app.case_generator import generate_test_cases


@patch("app.case_generator.chat_with_retry")
def test_success_logging(
    mock_chat,
    valid_test_cases,
    caplog
):

    mock_chat.return_value = json.dumps(valid_test_cases)

    with caplog.at_level(
        logging.INFO,
        logger="ai_qa_engineer"
    ):

        result = generate_test_cases(
            requirement="Generate login test cases",
            count=5
        )

    assert len(result["test_cases"]) == 5

    assert "Test generation started" in caplog.text
    assert "Test generation successful" in caplog.text


@patch("app.case_generator.chat_with_retry")
def test_validation_failure_logging(
    mock_chat,
    caplog
):

    mock_chat.return_value = json.dumps({
        "test_cases": []
    })

    with caplog.at_level(
        logging.WARNING,
        logger="ai_qa_engineer"
    ):

        try:
            generate_test_cases(
                requirement="Generate login test cases",
                count=5,
                max_validation_retries=0
            )

        except ValueError:
            pass

    assert "Response validation failed" in caplog.text


@patch("app.case_generator.chat_with_retry")
@patch("app.case_generator.time.perf_counter")
def test_latency_logging(
    mock_timer,
    mock_chat,
    valid_test_cases,
    caplog
):

    mock_timer.side_effect = [100.0, 102.5]

    mock_chat.return_value = json.dumps(valid_test_cases)

    with caplog.at_level(
        logging.INFO,
        logger="ai_qa_engineer"
    ):

        generate_test_cases(
            requirement="Generate login test cases",
            count=5
        )

    assert "duration=2.500 seconds" in caplog.text