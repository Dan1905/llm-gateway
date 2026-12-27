import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from src.config import settings

from src.exceptions.app_exceptions import (
    OllamaResponseError,
    OllamaTimeoutError,
    OllamaUnavailableError,
)

logger = logging.getLogger(__name__)

async def ollama_unavailable_handler(
        request: Request,
        exc: OllamaUnavailableError
)->JSONResponse:
    logger.warning("Ollama is unavailable")
    return JSONResponse(
        status_code=503,
        content={
            "detail":f"The model {settings.ollama_model} service is temporarily unavailable"
        }
    )

async def ollama_timeout_handler(
        request: Request,
        exc: OllamaTimeoutError
)-> JSONResponse:
    logger.warning("Ollama Request timed out")
    return JSONResponse(
        status_code=504,
        content={"detail":f"The model {settings.ollama_model} took too long to respond"}
    )

async def ollama_response_handler(
        request:Request,
        exc: OllamaResponseError
)->JSONResponse:
    logger.error("Ollama returned an unsuccessful or invalid response")
    return JSONResponse(
        status_code=502,
        content={"detail": f"The model {settings.ollama_model} service returned an invalid response"}
    )

async def unexpected_error_handler(
        request: Request,
        exc : Exception
)->JSONResponse:
    logger.error(
        "Unhandled error while processing request",
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred"},
    )

def register_exception_handlers(app:FastAPI)->None:
    app.add_exception_handler(
        OllamaUnavailableError,
        ollama_unavailable_handler,
    )
    app.add_exception_handler(
        OllamaTimeoutError,
        ollama_timeout_handler,
    )
    app.add_exception_handler(
        OllamaResponseError,
        ollama_response_handler,
    )
    app.add_exception_handler(Exception, unexpected_error_handler)
