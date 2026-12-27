from fastapi import FastAPI, HTTPException

from src.clients.ollama import is_available,generate_chat_response
from src.schemas import ChatRequest, ChatResponse
from src.config import settings
from src.exceptions.exception_handlers import register_exception_handlers
app = FastAPI()
register_exception_handlers(app)


@app.get("/health")
def health_checker():
    return {"status": "ok"}


@app.get("/ready")
def is_backend_ready():
    if not is_available():
        raise HTTPException(status_code=503, detail="Ollama backend is unavailable")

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
