from app.models.state import VisitState
from app.logger import log

REQUIRED_SECTIONS = [
    "1. PATIENT SNAPSHOT",
    "2. RECENT ENCOUNTERS",
    "3. ACTIVE CARE PLAN",
    "4. RECENT LABS",
    "5. CLINICAL CONCERNS",
]


async def validate_output_node(state: VisitState) -> dict:
    """
    Node 6: Check that all 5 SOAP sections are present in the generated note.

    If complete → graph ends.
    If missing sections → increments retry_count, records missing sections,
    and conditional edge routes back to generate_summary (max 3 retries).

    Mirrors EverBetter's implicit output validation — the production ClinicalSummaryAgent
    prompt enforces this, but we add explicit validation + retry for robustness.
    """
    if state.get("error"):
        return {"is_complete": False}

    session_id = state["session_id"]
    soap_note = state.get("soap_note") or ""

    missing = [s for s in REQUIRED_SECTIONS if s not in soap_note]
    is_complete = len(missing) == 0

    log.info(
        "validate_output",
        session_id=session_id,
        is_complete=is_complete,
        missing_sections=missing,
        retry_count=state.get("retry_count", 0),
    )

    return {
        "is_complete":      is_complete,
        "missing_sections": missing,
        "retry_count":      state.get("retry_count", 0) + (0 if is_complete else 1),
    }
