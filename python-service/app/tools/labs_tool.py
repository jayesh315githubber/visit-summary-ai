from langchain_core.tools import tool
from app.tools.base import load_mock_data


@tool
async def get_labs(patient_id: str) -> list:
    """Fetch recent lab results for a patient.
    Returns lab name, result value, reference range, and status (normal/abnormal).
    Mirrors EverBetter's fetchLabsTool (GET /api/labs?patientId=)."""
    data = await load_mock_data("labs", patient_id)
    return data or []
