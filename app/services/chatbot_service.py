import json

from openai import OpenAI

from app.core.config import *

from app.services.employee_service import view_employees

client = OpenAI(
    api_key=GENAI_API_KEY,
    base_url=GENAI_BASE_URL
)

def ask_employee_chatbot(question):

    employees = view_employees()

    context = json.dumps(
        employees,
        indent=2
    )

    prompt = f"""
    Employees:
    {context}

    Question:
    {question}
    """

    response = client.chat.completions.create(
        model=GENAI_MODEL,
        messages=[
            {
                "role":"user",
                "content":prompt
            }
        ]
    )

    return response.choices[0].message.content