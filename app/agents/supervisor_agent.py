import json
from typing import Literal, TypedDict

from openai import OpenAI

from app.core.config import (
    GENAI_API_KEY,
    GENAI_BASE_URL,
    GENAI_MODEL,
)


supervisor_client = OpenAI(
    api_key=GENAI_API_KEY,
    base_url=GENAI_BASE_URL,
)


AgentName = Literal[
    "crud_agent",
    "rag_agent",
    "general_agent",
]


class SupervisorDecision(TypedDict):
    agent: AgentName
    reason: str


SUPERVISOR_SYSTEM_PROMPT = """
You are the supervisor of an Employee Management System.

Your only responsibility is to select the correct specialist
agent for the user's request.

Available agents:

1. crud_agent

Use crud_agent whenever the user wants to:
- add or create an employee
- insert an employee
- view or list all employees
- count employees
- search or find an employee by exact employee ID
- update or modify an employee
- delete or remove an employee
- confirm an employee deletion

Examples:
- Add employee 101
- Show all employees
- How many employees are there?
- Find employee 105
- Update employee 103
- Delete employee 104
- Confirm delete employee 104

2. rag_agent

Use rag_agent when the user asks an informational or analytical
question about employee data.

Examples:
- Who is a Software Engineer?
- What is Rahul's designation?
- Which retrieved employee has the highest salary?
- Tell me about Yash
- What is the age of the employee named Priya?

3. general_agent

Use general_agent when:
- the user greets the assistant
- the user asks what the assistant can do
- the request is unrelated to employee data
- the request is unclear

Return only valid JSON with this exact structure:

{
  "agent": "crud_agent",
  "reason": "The user requested an employee database operation."
}

Do not return Markdown.
Do not answer the user's actual question.
Only select one agent.
""".strip()


def parse_supervisor_decision(
    response_text: str,
) -> SupervisorDecision:
    """
    Convert the Supervisor Agent's JSON response into
    a validated routing decision.
    """

    try:
        decision = json.loads(response_text)

    except json.JSONDecodeError:
        return {
            "agent": "general_agent",
            "reason": (
                "The supervisor returned invalid JSON."
            ),
        }

    selected_agent = decision.get(
        "agent",
        "general_agent",
    )

    allowed_agents = {
        "crud_agent",
        "rag_agent",
        "general_agent",
    }

    if selected_agent not in allowed_agents:
        selected_agent = "general_agent"

    reason = decision.get(
        "reason",
        "No routing reason was provided.",
    )

    return {
        "agent": selected_agent,
        "reason": str(reason),
    }


def select_agent(
    question: str,
) -> SupervisorDecision:
    """
    Ask the Supervisor Agent to select a specialist agent.
    """

    cleaned_question = question.strip()

    if not cleaned_question:
        return {
            "agent": "general_agent",
            "reason": "The user's question is empty.",
        }

    response = (
        supervisor_client.chat.completions.create(
            model=GENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": SUPERVISOR_SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": cleaned_question,
                },
            ],
            temperature=0,
            max_tokens=150,
        )
    )

    response_text = (
        response.choices[0].message.content
    )

    if not response_text:
        return {
            "agent": "general_agent",
            "reason": (
                "The supervisor returned an empty response."
            ),
        }

    return parse_supervisor_decision(
        response_text.strip()
    )