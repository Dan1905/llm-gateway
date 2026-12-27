from pydantic import BaseModel,Field, field_validator

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1)
    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Prompt cannot be empty or only whitespace.")
        return value.strip()
class ChatResponse(BaseModel):
    response: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    total_duration_ms: float



