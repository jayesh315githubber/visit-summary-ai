import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from app.models.state import VisitState
from app.prompts import ENTITY_PROMPT
from app.logger import log
from config import settings


async def extract_entities_node(state: VisitState) -> dict:
    """
    Node 3: Extract medical entities from the transcript using LLM.

    Mirrors AWS Comprehend Medical from EverBetter's audio-session-storage-service.
    In production, Comprehend Medical runs on each TranscriptionChunk in real time.
    Here we run it once on the full transcript text.

    Output shape:
    {
      "diagnoses":   ["Type 2 Diabetes", "Hypertension"],
      "medications": [{"name": "metformin", "dose": "500mg", "frequency": "twice daily"}],
      "symptoms":    ["persistent headaches", "fatigue"],
      "tests":       ["HbA1c", "CMP"],
      "procedures":  [],
      "vitals":      ["BP 142/90"]
    }
    """
    if state.get("error"):
        return {}

    session_id = state["session_id"]
    log.info("extract_entities", session_id=session_id)

    llm = ChatOpenAI(model=settings.openai_model, temperature=0)
    prompt = PromptTemplate.from_template(ENTITY_PROMPT)
    chain = prompt | llm

    try:
        result = await chain.ainvoke({"transcript": state["transcript"]})
        entities = json.loads(result.content)
    except Exception as e:
        log.warning("extract_entities_failed", session_id=session_id, error=str(e))
        entities = {
            "diagnoses": [], "medications": [], "symptoms": [],
            "tests": [], "procedures": [], "vitals": [],
        }

    log.info(
        "extract_entities_result",
        session_id=session_id,
        diagnosis_count=len(entities.get("diagnoses", [])),
        medication_count=len(entities.get("medications", [])),
    )
    return {"entities": entities}
