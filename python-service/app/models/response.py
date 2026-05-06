from pydantic import BaseModel
from typing import Optional


class SOAPNote(BaseModel):
    patient_snapshot: str = ""
    recent_encounters: str = ""
    active_care_plan: str = ""
    recent_labs: str = ""
    clinical_concerns: str = ""


class MedicalEntities(BaseModel):
    diagnoses: list[str] = []
    medications: list[dict] = []
    symptoms: list[str] = []
    tests: list[str] = []
    procedures: list[str] = []
    vitals: list[str] = []


class SummaryResponse(BaseModel):
    session_id: str
    intent: str
    entities: Optional[dict]
    soap_note: str
    is_complete: bool
    retry_count: int
    error: Optional[str] = None
