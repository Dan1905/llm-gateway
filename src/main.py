import logging
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

from src.clients.ollama import is_model_available, generate_chat_response
from src.schemas import ChatRequest, ChatResponse
from src.config import settings
from src.exceptions.exception_handlers import register_exception_handlers

from src.logging_config import configure_logging

configure_logging()

logger = logging.getLogger(__name__)

app = FastAPI()
register_exception_handlers(app)


@app.middleware("http")
async def log_http_requests(
    request: Request,
    call_next: RequestResponseEndpoint,
) -> Response:
    request_id = str(uuid4())
    started_at = perf_counter()
    response: Response | None = None

    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        logger.info(
            "HTTP request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code if response else 500,
                "duration_ms": round((perf_counter() - started_at) * 1000, 2),
            },
        )


@app.get("/health")
def health_checker():
    return {"status": "ok"}


@app.get("/ready")
async def is_backend_ready():
    if not is_model_available():
        raise HTTPException(
            status_code=503,
            detail=f"Configured Ollama model '{settings.ollama_model}' is unavailable",
        )

    return {"status": "ready", "backend": "ollama"}


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    result = await generate_chat_response(request.prompt)
    return ChatResponse(
        response= result.response, 
        model= settings.ollama_model,
        prompt_tokens=result.prompt_tokens,
        completion_tokens=result.completion_tokens,
        total_tokens=result.prompt_tokens + result.completion_tokens,
        total_duration_ms=result.total_duration_ms
    )
