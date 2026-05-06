import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from app.models.state import VisitState
from app.prompts import INTENT_PROMPT
from app.logger import log
from config import settings


async def route_intent_node(state: VisitState) -> dict:
    """
    Node 2: Classify the user's query into a clinical intent using LLM.

    Mirrors ClinicalOrchestrator.detectIntent() from EverBetter, but uses
    LLM-based routing instead of keyword matching — handles ambiguous phrasing.
    """
    if state.get("error"):
        return {}

    session_id = state["session_id"]
    log.info("route_intent", session_id=session_id)

    llm = ChatOpenAI(model=settings.openai_model, temperature=0)
    prompt = PromptTemplate.from_template(INTENT_PROMPT)

    chain = prompt | llm

    try:
        result = await chain.ainvoke({
            "user_message": state["user_message"],
            "transcript_preview": state["transcript"][:300],
        })
        data = json.loads(result.content)
        intent = data.get("intent", "general")
    except Exception as e:
        log.warning("route_intent_failed", session_id=session_id, error=str(e))
        intent = "pre_visit_summary"  # safe default

    log.info("route_intent_result", session_id=session_id, intent=intent)
    return {"intent": intent}
