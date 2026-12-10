from fastapi import APIRouter

from app.models.schemas import *

from app.services.chatbot_service import *

router = APIRouter(
    prefix="/api/chat",
    tags=["Chatbot"]
)

@router.post("")
def chat(
    request: ChatRequest
):

    answer = ask_employee_chatbot(
        request.question
    )

    return ChatResponse(
        question=request.question,
        answer=answer
    )