from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Request body accepted by POST /api/chat.
    """

    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description=(
            "Employee question or CRUD request."
        ),
        examples=[
            "Show all employees",
            "Find employee 101",
            (
                "Add employee 105 named Rahul, age 25, "
                "salary 50000, designation Developer"
            ),
            "Who is working as a Developer?",
        ],
    )


class ChatResponse(BaseModel):
    """
    Response returned by POST /api/chat.
    """

    answer: str

    selected_agent: str

    routing_reason: str

    executed_tools: list[dict[str, Any]] = Field(
        default_factory=list,
    )