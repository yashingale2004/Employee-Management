from decimal import Decimal

import chromadb

from app.core.config import (
    CHROMA_COLLECTION_NAME,
    CHROMA_DB_PATH,
)
from app.services.embedding_service import (
    create_embedding,
    create_embeddings,
)
from app.services.employee_service import view_employees


# ---------------------------------------------------
# ChromaDB setup
# ---------------------------------------------------

chroma_client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH,
)

employee_collection = chroma_client.get_or_create_collection(
    name=CHROMA_COLLECTION_NAME,
    metadata={
        "description": (
            "Vector representations of employee records"
        )
    },
)


# ---------------------------------------------------
# Employee conversion functions
# ---------------------------------------------------

def normalize_salary(salary) -> float:
    """
    Convert Decimal salary values into float.
    """

    if isinstance(salary, Decimal):
        return float(salary)

    return float(salary)


def employee_to_text(employee: dict) -> str:
    """
    Convert one employee record into searchable text.

    This text is sent to the embedding model.
    """

    return (
        f"Employee ID: {employee['emp_id']}. "
        f"Name: {employee['name']}. "
        f"Age: {employee['age']}. "
        f"Salary: {normalize_salary(employee['salary'])}. "
        f"Designation: {employee['designation']}."
    )


def employee_to_metadata(employee: dict) -> dict:
    """
    Convert an employee record into ChromaDB metadata.
    """

    return {
        "emp_id": int(employee["emp_id"]),
        "name": str(employee["name"]),
        "age": int(employee["age"]),
        "salary": normalize_salary(employee["salary"]),
        "designation": str(employee["designation"]),
    }


# ---------------------------------------------------
# ChromaDB synchronization
# ---------------------------------------------------

def sync_employees_to_vector_database() -> int:
    """
    Synchronize TiDB employee records with ChromaDB.

    Existing employees are updated using upsert.
    Employees removed from TiDB are removed from ChromaDB.
    """

    employees = view_employees()

    if not employees:
        existing_records = employee_collection.get()
        existing_ids = existing_records.get("ids", [])

        if existing_ids:
            employee_collection.delete(
                ids=existing_ids,
            )

        return 0

    employee_ids = [
        str(employee["emp_id"])
        for employee in employees
    ]

    employee_documents = [
        employee_to_text(employee)
        for employee in employees
    ]

    employee_metadata = [
        employee_to_metadata(employee)
        for employee in employees
    ]

    embeddings = create_embeddings(
        employee_documents,
    )

    if len(embeddings) != len(employee_documents):
        raise RuntimeError(
            "The embedding count does not match "
            "the employee count."
        )

    employee_collection.upsert(
        ids=employee_ids,
        documents=employee_documents,
        metadatas=employee_metadata,
        embeddings=embeddings,
    )

    # Remove records from ChromaDB if the corresponding
    # employee was deleted from TiDB.
    existing_records = employee_collection.get()

    existing_ids = set(
        existing_records.get("ids", [])
    )

    current_ids = set(employee_ids)

    deleted_ids = list(
        existing_ids - current_ids
    )

    if deleted_ids:
        employee_collection.delete(
            ids=deleted_ids,
        )

    return len(employees)


# ---------------------------------------------------
# Employee retrieval
# ---------------------------------------------------

def retrieve_relevant_employees(
    question: str,
    number_of_results: int = 3,
) -> list[dict]:
    """
    Retrieve employee records that are semantically
    relevant to the user's question.
    """

    cleaned_question  = question.strip()

    if not cleaned_question:
        return []

    # Synchronize TiDB records with ChromaDB.
    total_employees = employee_collection.count()

    if total_employees == 0:
        return []

    question_embedding = create_embedding(
        cleaned_question
    )

    result_count = min(
        number_of_results,
        total_employees,
    )

    results = employee_collection.query(
        query_embeddings=[question_embedding],
        n_results=result_count,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    documents = results.get(
        "documents",
        [[]],
    )[0]

    metadatas = results.get(
        "metadatas",
        [[]],
    )[0]

    distances = results.get(
        "distances",
        [[]],
    )[0]

    retrieved_employees = []

    for index, document in enumerate(documents):
        metadata = metadatas[index]

        distance = None

        if index < len(distances):
            distance = float(distances[index])

        retrieved_employees.append(
            {
                "emp_id": metadata["emp_id"],
                "name": metadata["name"],
                "age": metadata["age"],
                "salary": metadata["salary"],
                "designation": metadata["designation"],
                "document": document,
                "distance": distance,
            }
        )

    return retrieved_employees