EMPLOYEE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_employee",
            "description": (
                "Add a new employee to the database. "
                "Use only when employee ID, name, age, "
                "salary, and designation are available."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": (
                            "Unique employee ID."
                        ),
                    },
                    "name": {
                        "type": "string",
                        "description": (
                            "Full employee name."
                        ),
                    },
                    "age": {
                        "type": "integer",
                        "description": (
                            "Employee age from 18 to 100."
                        ),
                    },
                    "salary": {
                        "type": "number",
                        "description": (
                            "Employee salary."
                        ),
                    },
                    "designation": {
                        "type": "string",
                        "description": (
                            "Employee job designation."
                        ),
                    },
                },
                "required": [
                    "emp_id",
                    "name",
                    "age",
                    "salary",
                    "designation",
                ],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "view_employees",
            "description": (
                "Retrieve all employees. Use when the "
                "user asks to show, list, view, or count "
                "all employees."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_employee",
            "description": (
                "Search for one employee using an exact "
                "employee ID."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": (
                            "Exact employee ID to search."
                        ),
                    },
                },
                "required": [
                    "emp_id",
                ],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_employees_by_name",
            "description": (
                "Search for employees by exact name. "
                "Use this only when the user wants to "
                "find or view employees by name. Do not "
                "use this as the final operation when the "
                "user requested an update."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": (
                            "Exact employee name."
                        ),
                    },
                },
                "required": [
                    "name",
                ],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_employee",
            "description": (
                "Update the complete employee record. "
                "Use only when employee ID, name, age, "
                "salary, and designation are all supplied."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": (
                            "Employee ID to update."
                        ),
                    },
                    "name": {
                        "type": "string",
                        "description": (
                            "New or existing employee name."
                        ),
                    },
                    "age": {
                        "type": "integer",
                        "description": (
                            "New or existing employee age."
                        ),
                    },
                    "salary": {
                        "type": "number",
                        "description": (
                            "New or existing salary."
                        ),
                    },
                    "designation": {
                        "type": "string",
                        "description": (
                            "New or existing designation."
                        ),
                    },
                },
                "required": [
                    "emp_id",
                    "name",
                    "age",
                    "salary",
                    "designation",
                ],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": (
                "update_employee_designation_by_name"
            ),
            "description": (
                "Update only an employee's designation "
                "using the employee name. Use this tool "
                "for requests such as: change Karan's "
                "designation to Developer. Do not use a "
                "search tool for that update request."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": (
                            "Name of the employee to update."
                        ),
                    },
                    "designation": {
                        "type": "string",
                        "description": (
                            "New employee designation."
                        ),
                    },
                },
                "required": [
                    "name",
                    "designation",
                ],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": (
                "update_employee_designation_by_id"
            ),
            "description": (
                "Update only an employee's designation "
                "using the exact employee ID."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": (
                            "Employee ID to update."
                        ),
                    },
                    "designation": {
                        "type": "string",
                        "description": (
                            "New employee designation."
                        ),
                    },
                },
                "required": [
                    "emp_id",
                    "designation",
                ],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_employee",
            "description": (
                "Delete an employee using employee ID. "
                "Deletion requires explicit confirmation "
                "from the user."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "emp_id": {
                        "type": "integer",
                        "description": (
                            "Employee ID to delete."
                        ),
                    },
                    "confirmation": {
                        "type": "boolean",
                        "description": (
                            "True only when the user "
                            "explicitly confirmed deletion."
                        ),
                    },
                },
                "required": [
                    "emp_id",
                    "confirmation",
                ],
                "additionalProperties": False,
            },
        },
    },
]