import pymysql

from fastapi import APIRouter, HTTPException, Path

from app.models.schemas import EmployeeCreate, EmployeeUpdate
from app.services.employee_service import (
    add_employee,
    view_employees,
    search_employee,
    update_employee,
    delete_employee,
)


router = APIRouter(
    prefix="/api/employees",
    tags=["Employees"],
)


# ---------------------------------------------------
# Add employee
# Final URL: POST /api/employees
# ---------------------------------------------------


@router.post("", status_code=201)
def api_add_employee(emp: EmployeeCreate):
    try:
        success, message = add_employee(
            emp.emp_id,
            emp.name.strip(),
            emp.age,
            emp.salary,
            emp.designation.strip(),
        )

    except pymysql.MySQLError as error:
        print("Error while adding employee:", error)

        raise HTTPException(
            status_code=500,
            detail="Database error while adding employee.",
        ) from error

    if not success:
        raise HTTPException(
            status_code=409,
            detail=message,
        )

    try:
        created_employee = search_employee(emp.emp_id)

    except pymysql.MySQLError as error:
        print(
            "Error while retrieving created employee:",
            error,
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Employee was added, but an error occurred "
                "while retrieving it."
            ),
        ) from error

    return {
        "message": message,
        "employee": created_employee,
    }


# ---------------------------------------------------
# View all employees
# Final URL: GET /api/employees
# ---------------------------------------------------


@router.get("")
def api_view_employees():
    try:
        employees = view_employees()

    except pymysql.MySQLError as error:
        print("Error while viewing employees:", error)

        raise HTTPException(
            status_code=500,
            detail="Database error while retrieving employees.",
        ) from error

    return {
        "count": len(employees),
        "employees": employees,
    }


# ---------------------------------------------------
# Search employee
# Final URL: GET /api/employees/{emp_id}
# ---------------------------------------------------


@router.get("/{emp_id}")
def api_search_employee(
    emp_id: int = Path(gt=0),
):
    try:
        employee = search_employee(emp_id)

    except pymysql.MySQLError as error:
        print("Error while searching employee:", error)

        raise HTTPException(
            status_code=500,
            detail="Database error while searching employee.",
        ) from error

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found.",
        )

    return employee


# ---------------------------------------------------
# Update employee
# Final URL: PUT /api/employees/{emp_id}
# ---------------------------------------------------


@router.put("/{emp_id}")
def api_update_employee(
    emp: EmployeeUpdate,
    emp_id: int = Path(gt=0),
):
    try:
        success, message = update_employee(
            emp_id,
            emp.name.strip(),
            emp.age,
            emp.salary,
            emp.designation.strip(),
        )

    except pymysql.MySQLError as error:
        print("Error while updating employee:", error)

        raise HTTPException(
            status_code=500,
            detail="Database error while updating employee.",
        ) from error

    if not success:
        raise HTTPException(
            status_code=404,
            detail=message,
        )

    try:
        updated_employee = search_employee(emp_id)

    except pymysql.MySQLError as error:
        print(
            "Error while retrieving updated employee:",
            error,
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Employee was updated, but an error occurred "
                "while retrieving it."
            ),
        ) from error

    return {
        "message": message,
        "employee": updated_employee,
    }


# ---------------------------------------------------
# Delete employee
# Final URL: DELETE /api/employees/{emp_id}
# ---------------------------------------------------


@router.delete("/{emp_id}")
def api_delete_employee(
    emp_id: int = Path(gt=0),
):
    try:
        success, message = delete_employee(emp_id)

    except pymysql.MySQLError as error:
        print("Error while deleting employee:", error)

        raise HTTPException(
            status_code=500,
            detail="Database error while deleting employee.",
        ) from error

    if not success:
        raise HTTPException(
            status_code=404,
            detail=message,
        )

    return {
        "message": message,
    }