import json
from typing import Any, Callable

from app.services.employee_service import (
    add_employee,
    delete_employee,
    search_employee,
    search_employees_by_name,
    update_employee,
    update_employee_designation,
    view_employees,
)
from app.services.rag_service import (
    sync_employees_to_vector_database,
)


def validate_employee_data(
    name: str,
    age: int,
    salary: float,
    designation: str,
) -> tuple[bool, str]:
    """
    Validate employee values before changing TiDB.
    """

    if not name or not name.strip():
        return (
            False,
            "Employee name cannot be empty.",
        )

    if age < 18 or age > 100:
        return (
            False,
            "Employee age must be between 18 and 100.",
        )

    if salary < 0:
        return (
            False,
            "Employee salary cannot be negative.",
        )

    if not designation or not designation.strip():
        return (
            False,
            "Employee designation cannot be empty.",
        )

    return True, "Employee data is valid."


def synchronize_vector_database() -> int:
    """
    Synchronize employee records from TiDB
    into ChromaDB.
    """

    return sync_employees_to_vector_database()


def tool_add_employee(
    emp_id: int,
    name: str,
    age: int,
    salary: float,
    designation: str,
) -> dict[str, Any]:
    """
    Add an employee and synchronize ChromaDB.
    """

    valid, validation_message = validate_employee_data(
        name=name,
        age=age,
        salary=salary,
        designation=designation,
    )

    if not valid:
        return {
            "success": False,
            "message": validation_message,
            "employee": None,
        }

    success, message = add_employee(
        emp_id=emp_id,
        name=name.strip(),
        age=age,
        salary=salary,
        designation=designation.strip(),
    )

    employee = None
    synchronized_employees = None

    if success:
        employee = search_employee(emp_id)

        synchronized_employees = (
            synchronize_vector_database()
        )

    return {
        "success": success,
        "message": message,
        "employee": employee,
        "synchronized_employees": (
            synchronized_employees
        ),
    }


def tool_view_employees() -> dict[str, Any]:
    """
    Return all employees.
    """

    employees = view_employees()

    return {
        "success": True,
        "message": (
            f"{len(employees)} employee record(s) found."
        ),
        "count": len(employees),
        "employees": employees,
    }


def tool_search_employee(
    emp_id: int,
) -> dict[str, Any]:
    """
    Find one employee by employee ID.
    """

    employee = search_employee(emp_id)

    if employee is None:
        return {
            "success": False,
            "message": "Employee not found.",
            "employee": None,
        }

    return {
        "success": True,
        "message": "Employee found.",
        "employee": employee,
    }


def tool_search_employees_by_name(
    name: str,
) -> dict[str, Any]:
    """
    Search employees using their exact name.
    """

    cleaned_name = name.strip()

    if not cleaned_name:
        return {
            "success": False,
            "message": "Employee name cannot be empty.",
            "count": 0,
            "employees": [],
        }

    employees = search_employees_by_name(
        cleaned_name
    )

    if not employees:
        return {
            "success": False,
            "message": (
                f"No employee named {cleaned_name} "
                "was found."
            ),
            "count": 0,
            "employees": [],
        }

    return {
        "success": True,
        "message": (
            f"{len(employees)} employee record(s) "
            f"named {cleaned_name} were found."
        ),
        "count": len(employees),
        "employees": employees,
    }


def tool_update_employee(
    emp_id: int,
    name: str,
    age: int,
    salary: float,
    designation: str,
) -> dict[str, Any]:
    """
    Update the complete employee record.
    """

    valid, validation_message = validate_employee_data(
        name=name,
        age=age,
        salary=salary,
        designation=designation,
    )

    if not valid:
        return {
            "success": False,
            "message": validation_message,
            "employee": None,
        }

    success, message = update_employee(
        emp_id=emp_id,
        name=name.strip(),
        age=age,
        salary=salary,
        designation=designation.strip(),
    )

    employee = None
    synchronized_employees = None

    if success:
        employee = search_employee(emp_id)

        synchronized_employees = (
            synchronize_vector_database()
        )

    return {
        "success": success,
        "message": message,
        "employee": employee,
        "synchronized_employees": (
            synchronized_employees
        ),
    }


def tool_update_employee_designation_by_name(
    name: str,
    designation: str,
) -> dict[str, Any]:
    """
    Update only an employee's designation by name.

    The update is performed only if exactly one
    employee has the supplied name.
    """

    cleaned_name = name.strip()
    cleaned_designation = designation.strip()

    if not cleaned_name:
        return {
            "success": False,
            "message": "Employee name cannot be empty.",
            "employee": None,
        }

    if not cleaned_designation:
        return {
            "success": False,
            "message": (
                "Employee designation cannot be empty."
            ),
            "employee": None,
        }

    matching_employees = search_employees_by_name(
        cleaned_name
    )

    if not matching_employees:
        return {
            "success": False,
            "message": (
                f"No employee named {cleaned_name} "
                "was found."
            ),
            "employee": None,
        }

    if len(matching_employees) > 1:
        matching_employee_ids = [
            employee["emp_id"]
            for employee in matching_employees
        ]

        return {
            "success": False,
            "message": (
                f"Multiple employees named {cleaned_name} "
                "were found. Please provide the employee ID."
            ),
            "matching_employee_ids": (
                matching_employee_ids
            ),
            "employees": matching_employees,
        }

    existing_employee = matching_employees[0]

    emp_id = existing_employee["emp_id"]

    success, message = (
        update_employee_designation(
            emp_id=emp_id,
            designation=cleaned_designation,
        )
    )

    updated_employee = None
    synchronized_employees = None

    if success:
        updated_employee = search_employee(emp_id)

        synchronized_employees = (
            synchronize_vector_database()
        )

    return {
        "success": success,
        "message": message,
        "employee": updated_employee,
        "synchronized_employees": (
            synchronized_employees
        ),
    }


def tool_update_employee_designation_by_id(
    emp_id: int,
    designation: str,
) -> dict[str, Any]:
    """
    Update only an employee designation using ID.
    """

    cleaned_designation = designation.strip()

    if not cleaned_designation:
        return {
            "success": False,
            "message": (
                "Employee designation cannot be empty."
            ),
            "employee": None,
        }

    existing_employee = search_employee(emp_id)

    if existing_employee is None:
        return {
            "success": False,
            "message": "Employee not found.",
            "employee": None,
        }

    success, message = (
        update_employee_designation(
            emp_id=emp_id,
            designation=cleaned_designation,
        )
    )

    updated_employee = None
    synchronized_employees = None

    if success:
        updated_employee = search_employee(emp_id)

        synchronized_employees = (
            synchronize_vector_database()
        )

    return {
        "success": success,
        "message": message,
        "employee": updated_employee,
        "synchronized_employees": (
            synchronized_employees
        ),
    }


def tool_delete_employee(
    emp_id: int,
    confirmation: bool,
) -> dict[str, Any]:
    """
    Delete an employee after explicit confirmation.
    """

    if confirmation is not True:
        return {
            "success": False,
            "confirmation_required": True,
            "message": (
                "Deletion was not performed. "
                "Please confirm the deletion."
            ),
            "deleted_employee": None,
        }

    employee = search_employee(emp_id)

    if employee is None:
        return {
            "success": False,
            "confirmation_required": False,
            "message": "Employee not found.",
            "deleted_employee": None,
        }

    success, message = delete_employee(emp_id)

    synchronized_employees = None

    if success:
        synchronized_employees = (
            synchronize_vector_database()
        )

    return {
        "success": success,
        "confirmation_required": False,
        "message": message,
        "deleted_employee": (
            employee if success else None
        ),
        "synchronized_employees": (
            synchronized_employees
        ),
    }


def execute_employee_tool(
    tool_name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    """
    Execute the function selected by the CRUD Agent.
    """

    employee_tools: dict[
        str,
        Callable[..., Any],
    ] = {
        "add_employee": tool_add_employee,
        "view_employees": tool_view_employees,
        "search_employee": tool_search_employee,
        "search_employees_by_name": (
            tool_search_employees_by_name
        ),
        "update_employee": tool_update_employee,
        "update_employee_designation_by_name": (
            tool_update_employee_designation_by_name
        ),
        "update_employee_designation_by_id": (
            tool_update_employee_designation_by_id
        ),
        "delete_employee": tool_delete_employee,
    }

    tool_function = employee_tools.get(tool_name)

    if tool_function is None:
        return {
            "success": False,
            "message": f"Unknown tool: {tool_name}",
        }

    try:
        return tool_function(**arguments)

    except TypeError as error:
        return {
            "success": False,
            "message": (
                "Invalid arguments were supplied "
                "to the employee tool."
            ),
            "error": str(error),
        }

    except Exception as error:
        return {
            "success": False,
            "message": (
                "An error occurred while executing "
                "the employee operation."
            ),
            "error_type": type(error).__name__,
            "error": str(error),
        }


def convert_tool_result_to_json(
    result: dict[str, Any],
) -> str:
    """
    Convert a tool result into JSON.
    """

    return json.dumps(
        result,
        ensure_ascii=False,
        default=str,
    )