import re
from pydantic import BaseModel, field_validator
from config import settings


class SummaryRequest(BaseModel):
    patient_id: str
    transcript: str
    user_message: str = "Generate a pre-visit clinical summary"
    session_id: str = ""

    @field_validator("patient_id")
    @classmethod
    def patient_id_safe(cls, v: str) -> str:
        if not re.match(r"^[a-zA-Z0-9_-]+$", v):
            raise ValueError("patient_id must be alphanumeric")
        return v

    @field_validator("transcript")
    @classmethod
    def transcript_valid(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Transcript cannot be empty")
        if len(v) > settings.max_transcript_chars:
            raise ValueError(f"Transcript too long (max {settings.max_transcript_chars} chars)")
        return v
