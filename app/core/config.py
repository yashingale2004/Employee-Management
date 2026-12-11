import os
from dotenv import load_dotenv

load_dotenv()

TIDB_HOST = os.getenv("TIDB_HOST")
TIDB_PORT = int(os.getenv("TIDB_PORT", 4000))
TIDB_USER = os.getenv("TIDB_USER")
TIDB_PASSWORD = os.getenv("TIDB_PASSWORD")
TIDB_DATABASE = os.getenv(
    "TIDB_DATABASE",
    "employee_management"
)

GENAI_API_KEY = os.getenv("GENAI_API_KEY")
GENAI_BASE_URL = os.getenv("GENAI_BASE_URL")
GENAI_MODEL = os.getenv(
    "GENAI_MODEL",
    "amazon.nova-lite-v1:0"
)
GENAI_EMBEDDING_MODEL = os.getenv(
    "GENAI_EMBEDDING_MODEL",
    "text-embedding-3-small",
)
CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH",
    "./chroma_db",
)

CHROMA_COLLECTION_NAME = os.getenv(
    "CHROMA_COLLECTION_NAME",
    "employee_records",
)
required_variables = {
    "TIDB_HOST": TIDB_HOST,
    "TIDB_USER": TIDB_USER,
    "TIDB_PASSWORD": TIDB_PASSWORD,
    "GENAI_API_KEY": GENAI_API_KEY,
    "GENAI_BASE_URL": GENAI_BASE_URL,
}


missing_variables = [
    variable_name
    for variable_name, variable_value
    in required_variables.items()
    if not variable_value
]


if missing_variables:
    raise RuntimeError(
        "Missing required variables in .env: "
        + ", ".join(missing_variables)
    ) 
FRONTEND_URL = os.getenv("FRONTEND_URL")