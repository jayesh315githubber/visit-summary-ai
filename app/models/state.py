from typing import Optional
from typing_extensions import TypedDict


class VisitState(TypedDict):
    """
    Shared state passed through every node of the LangGraph StateGraph.

    Mirrors the ADK session state + stateDelta pattern from EverBetter's
    agentRunner.ts — each node reads what it needs and writes its outputs back.
    """

    # ── Input ─────────────────────────────────────────────────────────────────
    patient_id: str          # e.g. "patient_001"
    transcript: str          # raw conversation text (simulates AWS Transcribe output)
    user_message: str        # e.g. "Generate a pre-visit clinical summary"
    session_id: str          # unique run identifier

    # ── After route_intent node ────────────────────────────────────────────────
    # Mirrors ClinicalOrchestrator.detectIntent() result
    intent: str              # "pre_visit_summary" | "lab_review" | "transcript_search" | "general"

    # ── After extract_entities node ────────────────────────────────────────────
    # Mirrors AWS Comprehend Medical output stored in TranscriptionChunk.medData
    entities: Optional[dict]
    # Shape:
    # {
    #   "diagnoses":   ["Type 2 Diabetes", "Hypertension"],
    #   "medications": [{"name": "metformin", "dose": "500mg", "frequency": "twice daily"}],
    #   "symptoms":    ["persistent headaches", "fatigue"],
    #   "tests":       ["HbA1c", "comprehensive metabolic panel"],
    #   "procedures":  [],
    #   "vitals":      ["BP 142/90"]
    # }

    # ── After fetch_data node ─────────────────────────────────────────────────
    # Mirrors ADK FunctionTool results injected into Gemini context
    encounter_data: Optional[dict]
    labs: Optional[list]
    care_plan: Optional[dict]
    past_transcripts: Optional[list]

    # ── After generate_summary node ───────────────────────────────────────────
    # Mirrors ClinicalSummaryAgent output
    soap_note: Optional[str]

    # ── After validate_output node ────────────────────────────────────────────
    missing_sections: list[str]
    is_complete: bool
    retry_count: int

    # ── Error handling ────────────────────────────────────────────────────────
    error: Optional[str]
