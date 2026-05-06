from langchain_core.tools import tool
from app.tools.base import load_mock_data


@tool
async def get_care_plan(patient_id: str) -> dict:
    """Fetch the active care plan for a patient.
    Returns current goals and interventions.
    Mirrors EverBetter's fetchPatientPlanTool (GET /api/patient-health-records)."""
    data = await load_mock_data("care_plan", patient_id)
    return data or {"error": "No care plan found", "goals": []}
