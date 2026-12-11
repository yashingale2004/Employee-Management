from openai import OpenAI

from app.core.config import (
    GENAI_API_KEY,
    GENAI_BASE_URL,
    GENAI_MODEL,
)


general_client = OpenAI(
    api_key=GENAI_API_KEY,
    base_url=GENAI_BASE_URL,
)


GENERAL_SYSTEM_PROMPT = """
You are the general assistant for an Employee Management System.

You may:
- greet the user
- explain the supported employee operations
- guide the user to ask an employee-related question

The system supports:
- adding employees
- viewing all employees
- searching by employee ID
- updating employees
- deleting employees after confirmation
- answering questions about stored employee records

Do not answer general knowledge questions.
Do not invent employee information.
Do not claim to have performed a database operation.
Keep the answer short and direct.
""".strip()


def run_general_agent(
    question: str,
) -> tuple[str, list[dict]]:
    """
    Handle greetings, help requests, and unrelated questions.
    """

    cleaned_question = question.strip()

    if not cleaned_question:
        return (
            "Please enter an employee-related question.",
            [],
        )

    response = (
        general_client.chat.completions.create(
            model=GENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": GENERAL_SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": cleaned_question,
                },
            ],
            temperature=0.2,
            max_tokens=200,
        )
    )

    answer = response.choices[0].message.content

    if not answer or not answer.strip():
        answer = (
            "I can help you add, view, search, update, "
            "or delete employees and answer questions "
            "about stored employee records."
        )

    return answer.strip(), []