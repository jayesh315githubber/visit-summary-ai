"""
FastAPI entry point for the Python LangGraph service.
Receives requests from the Node.js backend and runs the LangGraph graph.
"""
from dotenv import load_dotenv
load_dotenv()  # load .env before anything else imports config

import uuid
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models.request import SummaryRequest
from app.models.response import SummaryResponse
from app.models.state import VisitState
from app.graph import graph
from app.logger import log
from config import settings

app = FastAPI(
    title="Visit Summary AI — Python LangGraph Service",
    description="Clinical visit summary using LangGraph + GPT-4o-mini",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001"],  # Node.js backend
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "python-langraph", "version": "1.0.0"}


@app.post("/summarize", response_model=SummaryResponse)
async def summarize(body: SummaryRequest):
    """
    Run the LangGraph visit summary graph.
    Called by the Node.js backend — never directly by the React frontend.
    """
    session_id = body.session_id or str(uuid.uuid4())
    start_time = time.time()

    log.info("summarize_request", session_id=session_id, patient_id=body.patient_id)

    initial_state: VisitState = {
        "patient_id":       body.patient_id,
        "transcript":       body.transcript,
        "user_message":     body.user_message,
        "session_id":       session_id,
        "intent":           "",
        "entities":         None,
        "encounter_data":   None,
        "labs":             None,
        "care_plan":        None,
        "past_transcripts": None,
        "soap_note":        None,
        "missing_sections": [],
        "is_complete":      False,
        "retry_count":      0,
        "error":            None,
    }

    run_config = {
        "run_name": f"visit-summary-{session_id}",
        "tags": ["visit-summary", "production"],
        "metadata": {"session_id": session_id, "version": "1.0.0"},
    }

    try:
        result = await graph.ainvoke(initial_state, config=run_config)
    except Exception as e:
        log.error("graph_error", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))

    duration_ms = int((time.time() - start_time) * 1000)
    log.info(
        "summarize_complete",
        session_id=session_id,
        duration_ms=duration_ms,
        is_complete=result.get("is_complete"),
        retry_count=result.get("retry_count", 0),
    )

    return SummaryResponse(
        session_id=session_id,
        intent=result.get("intent", ""),
        entities=result.get("entities"),
        soap_note=result.get("soap_note") or "",
        is_complete=result.get("is_complete", False),
        retry_count=result.get("retry_count", 0),
        error=result.get("error"),
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=settings.port, reload=True)
