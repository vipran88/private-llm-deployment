import logging
import time
import uuid

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.config import settings
from app.ollama_client import ollama_client
from app.schemas import ChatRequest, HealthResponse
from app.security import verify_api_key

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(settings.app_name)

app = FastAPI(title=settings.app_name)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start = time.perf_counter()
    logger.info(
        "request_start id=%s method=%s path=%s",
        request_id,
        request.method,
        request.url.path,
    )
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_error id=%s", request_id)
        raise
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "request_end id=%s status=%s duration_ms=%.1f",
        request_id,
        response.status_code,
        duration_ms,
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    reachable = await ollama_client.is_reachable()
    return HealthResponse(
        status="ok" if reachable else "degraded",
        ollama_reachable=reachable,
        model=settings.ollama_model,
    )


@app.post("/v1/chat", dependencies=[Depends(verify_api_key)])
async def chat(req: ChatRequest):
    model = req.model or settings.ollama_model

    if not req.stream:
        chunks = []
        async for piece in ollama_client.stream_chat(
            req.messages, model=model, temperature=req.temperature
        ):
            chunks.append(piece)
        return {"model": model, "content": "".join(chunks)}

    async def event_stream():
        try:
            async for piece in ollama_client.stream_chat(
                req.messages, model=model, temperature=req.temperature
            ):
                yield piece
        except Exception as exc:  # noqa: BLE001
            logger.exception("stream_error")
            yield f"\n[error: {exc}]"

    return StreamingResponse(event_stream(), media_type="text/plain")
