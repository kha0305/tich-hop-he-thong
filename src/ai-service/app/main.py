import os
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.mapper import FIELD_MAP, map_pos_payload


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def error_response(status_code: int, error_code: str, message: str, trace_id: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error_code": error_code,
            "message": message,
            "timestamp": utc_now_iso(),
            "trace_id": trace_id,
        },
    )


class PosMappingRequest(BaseModel):
    format: Literal["json", "xml"] = "json"
    payload: dict[str, Any] | str


app = FastAPI(title="ABC Retail AI Data Mapping Service", version="1.0.0")


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    return error_response(400, "VALIDATION_ERROR", "Dữ liệu đầu vào không hợp lệ.", trace_id)


@app.get("/health")
def health():
    mode = "gemini" if os.environ.get("GEMINI_API_KEY", "").strip() else "fallback"
    return {"status": "ok", "service": "ai-service", "mode": mode, "timestamp": utc_now_iso()}


@app.get("/api/v1/ai/mapping")
def get_mapping_rules():
    return {
        "canonical_schema": {"sku": "string", "quantity": "integer >= 1", "unitPrice": "integer >= 0"},
        "field_map": FIELD_MAP,
    }


@app.post("/api/v1/ai/map-pos")
def map_pos(payload: PosMappingRequest, request: Request):
    trace_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    try:
        return map_pos_payload(payload.format, payload.payload)
    except Exception as exc:
        return error_response(422, "AI_MAPPING_UNPARSEABLE", str(exc), trace_id)
