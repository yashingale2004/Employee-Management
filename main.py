from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import FRONTEND_URL
from app.db.init_db import (
    create_database,
    create_table,
)
from app.routers.chatbot_routes import (
    router as chatbot_router,
)
from app.routers.employee_routes import (
    router as employee_router,
)
from app.routers.health_routes import (
    router as health_router,
)
from app.services.rag_service import (
    sync_employees_to_vector_database,
)


from dotenv import load_dotenv
import os

load_dotenv()

FRONTEND_URL = os.getenv("FRONTEND_URL")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Run database and RAG setup during startup.
    """

    try:
        create_database()
        create_table()

        print("TiDB database setup completed.")

        employee_count = (
            sync_employees_to_vector_database()
        )

        print("RAG initialization completed.")
        print(
            "Employees synchronized:",
            employee_count,
        )

    except Exception as error:
        print(
            "Application startup error:",
            type(error).__name__,
            str(error),
        )

        raise

    yield

    print("Employee Management API stopped.")


app = FastAPI(
    title="Employee Management System API",
    description=(
        "Employee CRUD API with TiDB, ChromaDB, "
        "RAG, and LLM tool calling"
    ),
    version="4.0.0",
    lifespan=lifespan,
)


allowed_origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",

]

if FRONTEND_URL:
    allowed_origins.append(
        FRONTEND_URL.rstrip("/")
    )

if FRONTEND_URL:
    deployed_frontend_url = (
        FRONTEND_URL.rstrip("/")
    )

    if deployed_frontend_url not in allowed_origins:
        allowed_origins.append(
            deployed_frontend_url
        )


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(employee_router)
app.include_router(chatbot_router)
app.include_router(health_router)


@app.get(
    "/",
    include_in_schema=False,
)
def root():
    """
    Return backend endpoint information.
    """

    return {
        "message": (
            "Employee Management API is running."
        ),
        "documentation": "/docs",
        "employees_api": "/api/employees",
        "chatbot_api": "/api/chat",
        "health_check": "/api/health",
        "features": [
            "Employee CRUD",
            "RAG employee search",
            "LLM tool calling",
        ],
    }