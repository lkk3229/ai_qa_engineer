from pathlib import Path


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Prompt template location
PROMPT_FILE = BASE_DIR / "prompts" / "test_case_prompt.txt"


def load_prompt_template() -> str:

    if not PROMPT_FILE.exists():
        raise FileNotFoundError(
            f"Prompt template not found: {PROMPT_FILE}"
        )

    return PROMPT_FILE.read_text(encoding="utf-8")


def build_test_case_prompt(
    requirement: str,
    count: int = 5
) -> str:

    if not isinstance(requirement, str) or not requirement.strip():
        raise ValueError("Requirement cannot be empty")

    if type(count) is not int or count < 2 or count > 50:
        raise ValueError(
            "Test case count must be between 2 and 50"
        )

    template = load_prompt_template()

    prompt = template.format(
        requirement=requirement.strip(),
        count=count
    )

    return prompt