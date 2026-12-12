from pydantic import BaseModel, Field
from typing import Literal

class ProtectRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=12000)
    protection: Literal["redact", "replace"] = "replace"
    call_llm: bool = True
    restore_placeholders: bool = False

class ProtectResponse(BaseModel):
    protected_prompt: str
    detected_entities: list[dict]
    entity_count: int
    llm_response: str | None = None
    response_warnings: list[str] = []
    latency_ms: float
    llm_used: bool
    note: str
