from app.db.connection import create_connection
import pymysql
from decimal import Decimal
def add_employee(
    emp_id,
    name,
    age,
    salary,
    designation
):
    """Insert a new employee into TiDB."""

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
                    name,
                    age,
                    salary,
                    designation,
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



def prepare_employee(employee):
    """
    Convert the Decimal salary returned by TiDB to float
    so the employee can be returned as JSON.
    """

    if employee is None:
        return None

    if isinstance(employee.get("salary"), Decimal):
        employee["salary"] = float(employee["salary"])

    return employee


def view_employees():
    """Return all employees from TiDB."""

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


def search_employee(emp_id):
    """Return one employee using employee ID."""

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


def update_employee(
    emp_id,
    name,
    age,
    salary,
    designation
):
    """Update an existing employee."""

    connection = create_connection()

    try:
        with connection.cursor() as cursor:
            # First check whether the employee exists.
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
                    name,
                    age,
                    salary,
                    designation,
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


def delete_employee(emp_id):
    """Delete an employee using employee ID."""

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
            return True, "Employee deleted successfully."

        return False, "Employee not found."

    except pymysql.MySQLError:
        connection.rollback()
        raise

    finally:
        connection.close()
