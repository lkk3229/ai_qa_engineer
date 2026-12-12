import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL")

if not api_key:
    raise ValueError("OPENAI_API_KEY is missing")

if not model:
    raise ValueError("OPENAI_MODEL is missing")

client = OpenAI(api_key=api_key)


def ask_openai(requirement: str) -> str:
    if not requirement or not requirement.strip():
        raise ValueError("Requirement cannot be empty")

    response = client.responses.create(
        model=model,
        instructions=(
            "You are a senior QA engineer. "
            "Answer clearly and focus on software testing."
        ),
        input=requirement
    )

    return response.output_text


if __name__ == "__main__":
    requirement = (
        "Generate five test scenarios for a user login page. "
        "Include positive and negative scenarios."
    )

    result = ask_openai(requirement)
    print(result)