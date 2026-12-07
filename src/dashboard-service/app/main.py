import asyncio
import json
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel

from app.clients import (
    collect_snapshot,
    peek_dlq_messages,
    run_ai_convert,
    run_create_order,
    run_spam_stock,
    run_trigger_dlq,
    toggle_tms_container,
    utc_now_iso,
)

STATIC_INDEX = Path(__file__).resolve().parent / "static" / "index.html"

app = FastAPI(title="ABC Retail CEO Monitoring Dashboard", version="1.0.0")


class SpamRequest(BaseModel):
    count: int = 50


class AiConvertRequest(BaseModel):
    format: Literal["json", "xml"] = "json"
    payload: dict[str, Any] | str


@app.get("/health")
def health():
    return {"status": "ok", "service": "dashboard-service", "timestamp": utc_now_iso()}


@app.get("/")
def index():
    return FileResponse(STATIC_INDEX)


@app.get("/api/snapshot")
def snapshot():
    return collect_snapshot()


@app.get("/api/events")
async def sse_events():
    async def _stream():
        while True:
            data = await asyncio.to_thread(collect_snapshot)
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
            await asyncio.sleep(3)

    return StreamingResponse(_stream(), media_type="text/event-stream")


@app.post("/api/scenarios/create-order")
def scenario_create_order():
    return run_create_order()


@app.post("/api/scenarios/spam-stock")
def scenario_spam_stock(payload: SpamRequest):
    return run_spam_stock(payload.count)


@app.post("/api/scenarios/tms-stop")
def scenario_tms_stop():
    return toggle_tms_container("stop")


@app.post("/api/scenarios/tms-start")
def scenario_tms_start():
    return toggle_tms_container("start")


@app.post("/api/scenarios/trigger-dlq")
def scenario_trigger_dlq():
    return run_trigger_dlq()


@app.get("/api/scenarios/dlq-peek")
def scenario_dlq_peek(queue: str = "q.dlq.orders", count: int = 5):
    return {"queue": queue, "messages": peek_dlq_messages(queue, count)}


@app.post("/api/scenarios/ai-convert")
def scenario_ai_convert(payload: AiConvertRequest):
    res = run_ai_convert(payload.format, payload.payload)
    return JSONResponse(status_code=res["status_code"], content=res["result"])
