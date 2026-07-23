"""FastAPI application entrypoint for the AIVOA Complaint Management System."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import init_db
from .routers import ai, complaints


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="AIVOA — AI-Powered Customer Complaint Management System",
    description=(
        "Pharmaceutical QMS complaint intake powered by a LangGraph agent "
        "and Groq (gemma2-9b-it)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(complaints.router)
app.include_router(ai.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok", "ai_mode": "groq" if settings.ai_enabled else "mock"}
