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

FRONTEND_URL = os.getenv("FRONTEND_URL")