from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.init_db import *

from app.routers.employee_routes import router as employee_router
from app.routers.chatbot_routes import router as chatbot_router
from app.routers.health_routes import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_database()
    create_table()

    yield


app = FastAPI(
    title="Employee Management API",
    lifespan=lifespan
)


# ---------------------------------------------------
# CORS configuration
# ---------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------
# Register routers
# ---------------------------------------------------

app.include_router(employee_router)
app.include_router(chatbot_router)
app.include_router(health_router)


@app.get("/")
def root():
    return {
        "message": "API Running"
    }