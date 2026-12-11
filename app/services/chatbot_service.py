from typing import Any

from app.agents.crud_agent import run_crud_agent
from app.agents.general_agent import run_general_agent
from app.agents.rag_agent import run_rag_agent
from app.agents.supervisor_agent import select_agent


def ask_employee_chatbot(
    question: str,
) -> tuple[
    str,
    list[dict[str, Any]],
    str,
    str,
]:
    """
    Process a user request through the multi-agent system.

    Flow:

    1. The Supervisor Agent reads the user's request.
    2. The Supervisor Agent selects a specialist agent.
    3. The selected specialist agent processes the request.
    4. The final answer is returned to the API router.

    Return values:

    - answer:
      Final response that should be displayed to the user.

    - executed_tools:
      Details of any CRUD tools executed by the CRUD Agent.

    - selected_agent:
      Name of the specialist selected by the Supervisor Agent.

    - routing_reason:
      Explanation of why the Supervisor selected that agent.
    """

    cleaned_question = question.strip()

    if not cleaned_question:
        return (
            "Please enter a question.",
            [],
            "general_agent",
            "The user submitted an empty question.",
        )

    try:
        supervisor_decision = select_agent(
            question=cleaned_question,
        )

    except Exception as error:
        print(
            "Supervisor Agent error:",
            type(error).__name__,
            str(error),
        )

        return (
            (
                "The assistant could not determine how "
                "to process your request."
            ),
            [],
            "general_agent",
            "The Supervisor Agent was unavailable.",
        )

    selected_agent = supervisor_decision.get(
        "agent",
        "general_agent",
    )

    routing_reason = supervisor_decision.get(
        "reason",
        "No routing reason was provided.",
    )

    print(
        "Supervisor selected agent:",
        selected_agent,
    )

    print(
        "Supervisor routing reason:",
        routing_reason,
    )

    try:
        if selected_agent == "crud_agent":
            answer, executed_tools = run_crud_agent(
                question=cleaned_question,
            )

        elif selected_agent == "rag_agent":
            answer, executed_tools = run_rag_agent(
                question=cleaned_question,
            )

        elif selected_agent == "general_agent":
            answer, executed_tools = run_general_agent(
                question=cleaned_question,
            )

        else:
            print(
                "Unknown agent selected:",
                selected_agent,
            )

            selected_agent = "general_agent"

            routing_reason = (
                "The Supervisor Agent returned an unknown "
                "agent, so the General Agent was used."
            )

            answer, executed_tools = run_general_agent(
                question=cleaned_question,
            )

    except Exception as error:
        print(
            "Specialist Agent error:",
            type(error).__name__,
            str(error),
        )

        return (
            (
                "The selected employee assistant could not "
                "process your request."
            ),
            [],
            selected_agent,
            routing_reason,
        )

    if not answer or not answer.strip():
        answer = (
            "The assistant could not generate a response."
        )

    if executed_tools is None:
        executed_tools = []

    return (
        answer.strip(),
        executed_tools,
        selected_agent,
        routing_reason,
    )