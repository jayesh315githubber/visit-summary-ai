from langchain_core.tools import tool
from app.tools.base import load_mock_data


@tool
async def get_past_transcripts(patient_id: str) -> list:
    """Fetch past session transcripts for a patient.
    Returns last 3 sessions with date and summary notes.
    Mirrors EverBetter's fetchPatientTranscriptsTool (GET /api/session?patientId=)."""
    data = await load_mock_data("past_transcripts", patient_id)
    return data or []
