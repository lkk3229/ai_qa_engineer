from ollama import chat


def ask_ollama(requirement: str) -> str:

    if not requirement or not requirement.strip():
        raise ValueError("Requirement cannot be empty")

    response = chat(
        model="llama3.2",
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
        raise ValueError("LLM returned an empty response")

    return result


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