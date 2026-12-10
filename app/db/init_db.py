from app.db.connection import *

def create_database():

    conn = create_server_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                CREATE DATABASE IF NOT EXISTS
                `{TIDB_DATABASE}`
                """
            )

        conn.commit()

    finally:
        conn.close()


def create_table():

    conn = create_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS employee(
                    emp_id BIGINT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    age INT NOT NULL,
                    salary DECIMAL(12,2) NOT NULL,
                    designation VARCHAR(100) NOT NULL
                )
                """
            )

        conn.commit()

    finally:
        conn.close()