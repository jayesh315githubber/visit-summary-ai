from langchain_core.tools import tool
from app.tools.base import load_mock_data


@tool
async def get_encounter_data(patient_id: str) -> dict:
    """Fetch full encounter history for a patient.
    Returns last 3 encounters with date, type, diagnoses, and key findings.
    Mirrors EverBetter's fetchEncounterDataTool (GET /api/encounters/:id)."""
    data = await load_mock_data("encounters", patient_id)
    return data or {"error": "No encounter data found", "encounters": []}
