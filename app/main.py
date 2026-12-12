import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .schemas import ProtectRequest, ProtectResponse
from .anonymizer import protect_text
from .llm_gateway import generate_response
from .response_validator import inspect_response

app = FastAPI(
    title="PrivacyGuard API",
    description="A research prototype for reducing sensitive-data exposure in LLM prompts.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "groq_configured": bool(settings.groq_api_key)}

@app.post("/protect", response_model=ProtectResponse)
def protect(request: ProtectRequest):
    started = time.perf_counter()
    if len(request.prompt) > settings.max_prompt_chars:
        raise HTTPException(status_code=413, detail="Prompt exceeds configured size limit.")

    protected, entities, mapping = protect_text(request.prompt, request.protection)
    answer = None
    warnings = []
    used = False

    if request.call_llm:
        try:
            answer = generate_response(protected)
            used = True
            warnings = inspect_response(answer)
            # Restoration is deliberately opt-in and disabled by default.
            if request.restore_placeholders:
                for token, original in mapping.items():
                    answer = answer.replace(token, original)
        except Exception as exc:
            # Avoid returning provider internals, request contents or credentials.
            raise HTTPException(status_code=502, detail=f"LLM request failed: {type(exc).__name__}. Check configuration and provider availability.")

    elapsed = (time.perf_counter() - started) * 1000
    return ProtectResponse(
        protected_prompt=protected,
        detected_entities=entities,
        entity_count=len(entities),
        llm_response=answer,
        response_warnings=warnings,
        latency_ms=round(elapsed, 2),
        llm_used=used,
        note="Research Prototype Use-Only: detection is imperfect; do not submit real confidential or regulated data."
    )
