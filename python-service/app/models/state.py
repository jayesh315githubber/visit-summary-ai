from typing import Optional
from typing_extensions import TypedDict


class VisitState(TypedDict):
    """
    Shared state for the LangGraph StateGraph.
    Every node reads from and writes to this — mirrors ADK's session state pattern.
    """
    # Input
    patient_id: str
    transcript: str
    user_message: str
    session_id: str

    # After route_intent — mirrors ClinicalOrchestrator.detectIntent()
    intent: str  # "pre_visit_summary" | "lab_review" | "transcript_search" | "general"

    # After extract_entities — mirrors AWS Comprehend Medical output
    entities: Optional[dict]

    # After fetch_data — mirrors ADK FunctionTool results
    encounter_data: Optional[dict]
    labs: Optional[list]
    care_plan: Optional[dict]
    past_transcripts: Optional[list]

    # After generate_summary — mirrors ClinicalSummaryAgent output
    soap_note: Optional[str]

    # After validate_output
    missing_sections: list[str]
    is_complete: bool
    retry_count: int

    # Error
    error: Optional[str]
