import asyncio
from app.models.state import VisitState
from app.tools.encounter_tool import get_encounter_data
from app.tools.labs_tool import get_labs
from app.tools.plan_tool import get_care_plan
from app.tools.transcript_tool import get_past_transcripts
from app.logger import log


async def fetch_data_node(state: VisitState) -> dict:
    """
    Node 4: Fetch all patient context in parallel using LangChain tools.

    Mirrors ADK's FunctionTool calls: fetchEncounterDataTool, fetchPatientPlanTool,
    fetchLabsTool from EverBetter's clinicalReadTools.ts.

    Uses asyncio.gather with return_exceptions=True so one tool failing
    doesn't block the others — the graph continues with partial data.
    """
    if state.get("error"):
        return {}

    patient_id = state["patient_id"]
    session_id = state["session_id"]
    log.info("fetch_data_start", session_id=session_id, patient_id=patient_id)

    results = await asyncio.gather(
        get_encounter_data.ainvoke({"patient_id": patient_id}),
        get_labs.ainvoke({"patient_id": patient_id}),
        get_care_plan.ainvoke({"patient_id": patient_id}),
        get_past_transcripts.ainvoke({"patient_id": patient_id}),
        return_exceptions=True,
    )

    encounter, labs, plan, transcripts = results

    log.info(
        "fetch_data_complete",
        session_id=session_id,
        encounter_ok=not isinstance(encounter, Exception),
        labs_ok=not isinstance(labs, Exception),
        plan_ok=not isinstance(plan, Exception),
        transcripts_ok=not isinstance(transcripts, Exception),
    )

    return {
        "encounter_data":   None if isinstance(encounter, Exception) else encounter,
        "labs":             None if isinstance(labs, Exception) else labs,
        "care_plan":        None if isinstance(plan, Exception) else plan,
        "past_transcripts": None if isinstance(transcripts, Exception) else transcripts,
    }
