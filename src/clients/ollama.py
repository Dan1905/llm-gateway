from dataclasses import dataclass

import httpx

from src.config import settings
from src.exceptions.app_exceptions import (
    OllamaResponseError,
    OllamaTimeoutError,
    OllamaUnavailableError,
)

@dataclass(frozen=True)
class ChatResult:
    response:str
    prompt_tokens: int
    completion_tokens: int
    total_duration_ms : float

def is_model_available() -> bool:
    try:
        response = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3.0)
        response.raise_for_status()
        models = response.json()["models"]
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        return False

    if not isinstance(models, list):
        return False

    model_names = {
        model["name"]
        for model in models
        if isinstance(model, dict) and isinstance(model.get("name"), str)
    }
    configured_model = settings.ollama_model
    model_name, separator, tag = configured_model.rpartition(":")
    if not separator or "/" in tag:
        configured_model = f"{configured_model}:latest"

    return configured_model in model_names

async def generate_chat_response(prompt: str)->ChatResult:
    ollama_url = f"{settings.ollama_base_url}/api/chat"
    request_data = {
        "model":settings.ollama_model,
        "messages":[
            {
                "role":"user","content":prompt
            }
        ],
        "stream": False
    }
    try:
        async with httpx.AsyncClient(
            timeout = settings.request_timeout_seconds
        ) as client:
            response = await client.post(
                ollama_url,
                json=request_data
            )
            response.raise_for_status()
    except httpx.TimeoutException as error:
        raise OllamaTimeoutError from error
    except httpx.ConnectError as error:
        raise OllamaUnavailableError from error
    except httpx.HTTPStatusError as error:
        raise OllamaResponseError from error
    except httpx.RequestError as error:
        raise OllamaUnavailableError from error

    try:
        response_data = response.json()
        answer = response_data["message"]["content"]
        prompt_tokens = response_data["prompt_eval_count"]
        completion_tokens = response_data["eval_count"]
        duration_ns = response_data["total_duration"]
        if (
            not isinstance(answer, str)
            or not isinstance(prompt_tokens, int)
            or not isinstance(completion_tokens, int)
            or not isinstance(duration_ns, int)
        ):
            raise OllamaResponseError from None
    except(KeyError, TypeError, ValueError) as error:
        raise OllamaResponseError from error

    return ChatResult(
        response=answer,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        total_duration_ms=duration_ns/1_000_000
    )