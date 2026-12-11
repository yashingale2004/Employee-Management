from decimal import Decimal

import pymysql

from app.db.connection import create_connection


def prepare_employee(employee):
    """
    Convert the Decimal salary returned by TiDB to float
    so the employee can be returned as JSON.
    """

    if employee is None:
        return None

    employee = dict(employee)

    if isinstance(employee.get("salary"), Decimal):
        employee["salary"] = float(
            employee["salary"]
        )

    return employee


def add_employee(
    emp_id: int,
    name: str,
    age: int,
    salary: float,
    designation: str,
) -> tuple[bool, str]:
    """
    Insert a new employee into TiDB.
    """

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO employee (
                    emp_id,
                    name,
                    age,
                    salary,
                    designation
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    emp_id,
                    name.strip(),
                    age,
                    salary,
                    designation.strip(),
                ),
            )

        connection.commit()

        return True, "Employee added successfully."

    except pymysql.err.IntegrityError:
        connection.rollback()

        return False, "Employee ID already exists."

    except pymysql.MySQLError:
        connection.rollback()
        raise

    finally:
        connection.close()


def view_employees() -> list[dict]:
    """
    Return all employees from TiDB.
    """

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    emp_id,
                    name,
                    age,
                    salary,
                    designation
                FROM employee
                ORDER BY emp_id
                """
            )

            records = cursor.fetchall()

        return [
            prepare_employee(record)
            for record in records
        ]

    finally:
        connection.close()


def search_employee(
    emp_id: int,
):
    """
    Return one employee using employee ID.
    """

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    emp_id,
                    name,
                    age,
                    salary,
                    designation
                FROM employee
                WHERE emp_id = %s
                """,
                (emp_id,),
            )

            employee = cursor.fetchone()

        return prepare_employee(employee)

    finally:
        connection.close()


def search_employees_by_name(
    name: str,
) -> list:
    """
    Return employees whose names exactly match the
    supplied name.

    The name comparison is case-insensitive.
    """

    cleaned_name = name.strip()

    if not cleaned_name:
        return []

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    emp_id,
                    name,
                    age,
                    salary,
                    designation
                FROM employee
                WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s))
                ORDER BY emp_id
                """,
                (cleaned_name,),
            )

            employees = cursor.fetchall()

        return [
            prepare_employee(employee)
            for employee in employees
        ]

    finally:
        connection.close()


def update_employee(
    emp_id: int,
    name: str,
    age: int,
    salary: float,
    designation: str,
) -> tuple[bool, str]:
    """
    Update the complete employee record.
    """

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT emp_id
                FROM employee
                WHERE emp_id = %s
                """,
                (emp_id,),
            )

            existing_employee = cursor.fetchone()

            if existing_employee is None:
                return False, "Employee not found."

            cursor.execute(
                """
                UPDATE employee
                SET
                    name = %s,
                    age = %s,
                    salary = %s,
                    designation = %s
                WHERE emp_id = %s
                """,
                (
                    name.strip(),
                    age,
                    salary,
                    designation.strip(),
                    emp_id,
                ),
            )

        connection.commit()

        return True, "Employee updated successfully."

    except pymysql.MySQLError:
        connection.rollback()
        raise

    finally:
        connection.close()


def update_employee_designation(
    emp_id: int,
    designation: str,
) -> tuple[bool, str]:
    """
    Update only the designation of an employee.
    """

    cleaned_designation = designation.strip()

    if not cleaned_designation:
        return (
            False,
            "Employee designation cannot be empty.",
        )

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT emp_id
                FROM employee
                WHERE emp_id = %s
                """,
                (emp_id,),
            )

            existing_employee = cursor.fetchone()

            if existing_employee is None:
                return False, "Employee not found."

            cursor.execute(
                """
                UPDATE employee
                SET designation = %s
                WHERE emp_id = %s
                """,
                (
                    cleaned_designation,
                    emp_id,
                ),
            )

        connection.commit()

        return (
            True,
            "Employee designation updated successfully.",
        )

    except pymysql.MySQLError:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_employee(
    emp_id: int,
) -> tuple[bool, str]:
    """
    Delete an employee using employee ID.
    """

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM employee
                WHERE emp_id = %s
                """,
                (emp_id,),
            )

            deleted_rows = cursor.rowcount

        connection.commit()

        if deleted_rows > 0:
            return (
                True,
                "Employee deleted successfully.",
            )

        return False, "Employee not found."

    except pymysql.MySQLError:
        connection.rollback()
        raise

    finally:
        connection.close()