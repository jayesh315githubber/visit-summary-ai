import asyncio
import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from openai import RateLimitError, APITimeoutError
from app.models.state import VisitState
from app.prompts import SUMMARY_PROMPT, RETRY_FEEDBACK_TEMPLATE
from app.logger import log
from config import settings


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((RateLimitError, APITimeoutError)),
)
async def _call_llm(chain, inputs: dict) -> str:
    return (await chain.ainvoke(inputs)).content


async def generate_summary_node(state: VisitState) -> dict:
    """
    Node 5: Generate a structured 5-section SOAP note using GPT-4o-mini.

    Mirrors ClinicalSummaryAgent from EverBetter's clinicalSummaryAgent.ts.
    Uses the same 5-section output format as BASE_INSTRUCTION.
    Injects retry feedback if previous attempt was incomplete.
    """
    if state.get("error"):
        return {}

    session_id = state["session_id"]
    retry_count = state.get("retry_count", 0)
    log.info("generate_summary", session_id=session_id, retry_count=retry_count)

    # Build retry feedback if this is a retry
    retry_feedback = ""
    if retry_count > 0 and state.get("missing_sections"):
        retry_feedback = RETRY_FEEDBACK_TEMPLATE.format(
            missing_sections=", ".join(state["missing_sections"])
        )

    llm = ChatOpenAI(model=settings.openai_model, temperature=0.2)
    prompt = PromptTemplate.from_template(SUMMARY_PROMPT)
    chain = prompt | llm

    try:
        soap_note = await asyncio.wait_for(
            _call_llm(chain, {
                "transcript":      state["transcript"],
                "entities":        json.dumps(state.get("entities") or {}, indent=2),
                "encounter_data":  json.dumps(state.get("encounter_data") or {}, indent=2),
                "care_plan":       json.dumps(state.get("care_plan") or {}, indent=2),
                "labs":            json.dumps(state.get("labs") or [], indent=2),
                "past_transcripts": json.dumps(state.get("past_transcripts") or [], indent=2),
                "retry_feedback":  retry_feedback,
            }),
            timeout=60.0,
        )
    except asyncio.TimeoutError:
        log.error("generate_summary_timeout", session_id=session_id)
        return {"soap_note": None, "error": "Summary generation timed out"}
    except Exception as e:
        log.error("generate_summary_error", session_id=session_id, error=str(e))
        return {"soap_note": None, "error": str(e)}

    log.info("generate_summary_complete", session_id=session_id)
    return {"soap_note": soap_note}
