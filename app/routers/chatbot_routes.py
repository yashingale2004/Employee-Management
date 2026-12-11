from fastapi import APIRouter, HTTPException

from app.models.chatbot_models import (
    ChatRequest,
    ChatResponse,
)
from app.services.chatbot_service import (
    ask_employee_chatbot,
)


router = APIRouter(
    prefix="/api",
    tags=["Multi-Agent Employee Chatbot"],
)


@router.post(
    "/chat",
    response_model=ChatResponse,
)
def chat_with_employee_assistant(
    request: ChatRequest,
):
    """
    Process an employee request using the multi-agent
    Employee Management System.

    The Supervisor Agent selects one of these agents:

    - CRUD Agent
    - RAG Agent
    - General Agent
    """

    try:
        (
            answer,
            executed_tools,
            selected_agent,
            routing_reason,
        ) = ask_employee_chatbot(
            question=request.question,
        )

        return ChatResponse(
            answer=answer,
            executed_tools=executed_tools,
            selected_agent=selected_agent,
            routing_reason=routing_reason,
        )

    except Exception as error:
        print(
            "Multi-agent chatbot error:",
            type(error).__name__,
            str(error),
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "The employee chatbot could not "
                "process the request."
            ),
        ) from error