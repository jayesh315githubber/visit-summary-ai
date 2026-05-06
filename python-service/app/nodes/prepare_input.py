import uuid
from app.models.state import VisitState
from app.logger import log
from config import settings


async def prepare_input_node(state: VisitState) -> dict:
    """
    Node 1: Validate and clean the transcript input.
    Mirrors ADK's initial message processing in agentRunner.ts.
    """
    transcript = state.get("transcript", "").strip()
    session_id = state.get("session_id") or str(uuid.uuid4())

    log.info("prepare_input", session_id=session_id, patient_id=state["patient_id"])

    if not transcript:
        return {"error": "Transcript cannot be empty", "session_id": session_id}

    if len(transcript) > settings.max_transcript_chars:
        return {
            "error": f"Transcript too long (max {settings.max_transcript_chars} chars)",
            "session_id": session_id,
        }

    # Normalize whitespace
    transcript = "\n".join(line.strip() for line in transcript.splitlines() if line.strip())

    return {"transcript": transcript, "session_id": session_id}
