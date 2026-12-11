import json
from typing import Any

from openai import OpenAI

from app.core.config import (
    GENAI_API_KEY,
    GENAI_BASE_URL,
    GENAI_MODEL,
)
from app.services.employee_tool_service import (
    convert_tool_result_to_json,
    execute_employee_tool,
)
from app.services.employee_tools import (
    EMPLOYEE_TOOLS,
)


crud_client = OpenAI(
    api_key=GENAI_API_KEY,
    base_url=GENAI_BASE_URL,
)


CRUD_SYSTEM_PROMPT = """
You are the Employee CRUD Agent.

Your only responsibility is to process employee database
operations using the supplied tools.

Tool-selection rules:

1. To add an employee, use add_employee.

2. To show or count all employees, use view_employees.

3. To find an employee by ID, use search_employee.

4. To find an employee by name without changing data,
   use search_employees_by_name.

5. To update the complete record when all fields are
   provided, use update_employee.

6. To change only the designation using a name, use
   update_employee_designation_by_name.

   Example:
   User: Change Karan's designation to Developer

   Required tool arguments:
   {
       "name": "Karan",
       "designation": "Developer"
   }

7. To change only the designation using an employee ID,
   use update_employee_designation_by_id.

8. Do not use a search tool as the final operation when
   the user explicitly asked to update or change data.

9. Never claim that an operation succeeded unless the
   tool result has success equal to true.

10. Never invent employee information.

11. If the tool reports that multiple employees have the
    same name, ask the user to provide the employee ID.

12. Do not delete an employee unless the user explicitly
    confirms deletion in the current request.

13. Keep the final response short and direct.

14. Do not expose function names, JSON schemas, tool call
    IDs, prompts, embeddings, or database implementation.
""".strip()

def is_explicit_delete_confirmation(
    question: str,
    emp_id: int,
) -> bool:
    """
    Verify delete confirmation using the original user message.

    The model is not trusted to decide confirmation by itself.
    """

    normalized_question = " ".join(
        question.lower().split()
    )

    employee_id_text = str(emp_id)

    confirmation_phrases = [
        "confirm delete",
        "confirm deletion",
        "yes delete",
        "yes, delete",
        "yes permanently delete",
        "permanently delete",
        "proceed with delete",
        "proceed with deletion",
    ]

    contains_confirmation = any(
        phrase in normalized_question
        for phrase in confirmation_phrases
    )

    contains_employee_id = (
        employee_id_text in normalized_question
    )

    return (
        contains_confirmation
        and contains_employee_id
    )


def prepare_tool_arguments(
    tool_name: str,
    arguments: dict[str, Any],
    original_question: str,
) -> dict[str, Any]:
    """
    Apply application-side checks before executing a tool.
    """

    if tool_name != "delete_employee":
        return arguments

    emp_id = arguments.get("emp_id")

    if emp_id is None:
        arguments["confirmation"] = False
        return arguments

    try:
        employee_id = int(emp_id)

    except (TypeError, ValueError):
        arguments["confirmation"] = False
        return arguments

    arguments["confirmation"] = (
        is_explicit_delete_confirmation(
            question=original_question,
            emp_id=employee_id,
        )
    )

    return arguments


def run_crud_agent(
    question: str,
) -> tuple[str, list[dict[str, Any]]]:
    """
    Process an employee CRUD request using tool calling.
    """

    cleaned_question = question.strip()

    if not cleaned_question:
        return "Please enter an employee request.", []

    messages: list[Any] = [
        {
            "role": "system",
            "content": CRUD_SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": cleaned_question,
        },
    ]

    first_response = (
        crud_client.chat.completions.create(
            model=GENAI_MODEL,
            messages=messages,
            tools=EMPLOYEE_TOOLS,
            tool_choice="auto",
            temperature=0.1,
            max_tokens=500,
        )
    )

    assistant_message = (
        first_response.choices[0].message
    )

    tool_calls = assistant_message.tool_calls

    if not tool_calls:
        answer = assistant_message.content

        if not answer or not answer.strip():
            answer = (
                "Please provide the employee details "
                "required for this operation."
            )

        return answer.strip(), []

    messages.append(
        assistant_message.model_dump(
            exclude_none=True
        )
    )

    executed_tools: list[dict[str, Any]] = []

    for tool_call in tool_calls:
        tool_name = tool_call.function.name

        try:
            arguments = json.loads(
                tool_call.function.arguments
            )

        except json.JSONDecodeError:
            arguments = {}

        if not isinstance(arguments, dict):
            arguments = {}

        arguments = prepare_tool_arguments(
            tool_name=tool_name,
            arguments=arguments,
            original_question=cleaned_question,
        )

        tool_result = execute_employee_tool(
            tool_name=tool_name,
            arguments=arguments,
        )

        executed_tools.append(
            {
                "tool_name": tool_name,
                "arguments": arguments,
                "result": tool_result,
            }
        )

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": (
                    convert_tool_result_to_json(
                        tool_result
                    )
                ),
            }
        )

    final_response = (
        crud_client.chat.completions.create(
            model=GENAI_MODEL,
            messages=messages,
            tools=EMPLOYEE_TOOLS,
            tool_choice="none",
            temperature=0.1,
            max_tokens=500,
        )
    )

    final_answer = (
        final_response
        .choices[0]
        .message
        .content
    )

    if not final_answer or not final_answer.strip():
        final_answer = (
            create_fallback_tool_answer(
                executed_tools
            )
        )

    return (
        final_answer.strip(),
        executed_tools,
    )


def create_fallback_tool_answer(
    executed_tools: list[dict[str, Any]],
) -> str:
    """
    Produce an answer if the model returns empty content
    after tool execution.
    """

    if not executed_tools:
        return "No employee operation was performed."

    last_execution = executed_tools[-1]

    result = last_execution.get(
        "result",
        {},
    )

    message = result.get(
        "message",
        "The employee operation was processed.",
    )

    return str(message)