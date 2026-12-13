import pytest

from app.prompt_manager import (
    load_prompt_template,
    build_test_case_prompt
)


def test_template_loads():

    template = load_prompt_template()

    assert template
    assert "{requirement}" in template
    assert "{count}" in template


def test_prompt_contains_requirement():

    prompt = build_test_case_prompt(
        "User should login using username and password",
        count=5
    )

    assert "User should login" in prompt


def test_prompt_contains_count():

    prompt = build_test_case_prompt(
        "Test login functionality",
        count=10
    )

    assert "exactly 10" in prompt


def test_empty_requirement():

    with pytest.raises(ValueError):
        build_test_case_prompt("", count=5)


def test_invalid_count():

    with pytest.raises(ValueError):
        build_test_case_prompt(
            "Test login",
            count=0
        )


@pytest.mark.parametrize(
    "count",
    [2, 5, 10, 20]
)
def test_multiple_test_case_counts(count):

    prompt = build_test_case_prompt(
        "Test shopping cart",
        count=count
    )

    assert f"exactly {count}" in prompt