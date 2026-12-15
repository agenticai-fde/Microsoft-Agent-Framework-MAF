from contextlib import asynccontextmanager
from pathlib import Path
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.orchestrator import run_ticket_workflow


class TicketRequest(BaseModel):
    request: str = Field(min_length=5, description="Describe the ticket or issue")
    ticket_context: str = Field(
        default="",
        description="Optional ticket/customer/service data supplied by your system",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    missing = [
        key for key in ("FOUNDRY_PROJECT_ENDPOINT", "FOUNDRY_MODEL")
        if not os.getenv(key)
    ]
    if missing:
        raise RuntimeError(f"Missing environment variables: {', '.join(missing)}")
    yield


app = FastAPI(
    title="Microsoft Agent Framework - Multi-Agent IT Ticket System",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/tickets/analyze")
async def analyze_ticket(payload: TicketRequest):
    try:
        return await run_ticket_workflow(
            user_request=payload.request,
            ticket_context=payload.ticket_context,
        )
    except Exception as exc:
        # In production, log the full exception securely and return a trace ID.
        raise HTTPException(status_code=502, detail=f"Agent workflow failed: {exc}") from exc
