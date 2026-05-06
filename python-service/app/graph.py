from langgraph.graph import StateGraph, START, END
from app.models.state import VisitState
from app.nodes.prepare_input import prepare_input_node
from app.nodes.route_intent import route_intent_node
from app.nodes.extract_entities import extract_entities_node
from app.nodes.fetch_data import fetch_data_node
from app.nodes.generate_summary import generate_summary_node
from app.nodes.validate_output import validate_output_node
from config import settings


# ── Conditional edge functions ─────────────────────────────────────────────────

def route_after_intent(state: VisitState) -> str:
    """Route to fetch_data for clinical summaries, skip to generate for general queries."""
    if state.get("error"):
        return "generate_summary"
    if state.get("intent") in ("pre_visit_summary", "lab_review", "transcript_search"):
        return "extract_entities"
    return "generate_summary"


def should_retry(state: VisitState) -> str:
    """Retry generate_summary if sections are missing (max retries from config)."""
    if state.get("error"):
        return "complete"
    if state.get("is_complete"):
        return "complete"
    if state.get("retry_count", 0) >= settings.max_retries:
        return "complete"
    return "retry"


# ── Graph assembly ─────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    builder = StateGraph(VisitState)

    builder.add_node("prepare_input",     prepare_input_node)
    builder.add_node("route_intent",      route_intent_node)
    builder.add_node("extract_entities",  extract_entities_node)
    builder.add_node("fetch_data",        fetch_data_node)
    builder.add_node("generate_summary",  generate_summary_node)
    builder.add_node("validate_output",   validate_output_node)

    builder.add_edge(START,                "prepare_input")
    builder.add_edge("prepare_input",      "route_intent")

    builder.add_conditional_edges(
        "route_intent",
        route_after_intent,
        {
            "extract_entities": "extract_entities",
            "generate_summary": "generate_summary",
        },
    )

    builder.add_edge("extract_entities",   "fetch_data")
    builder.add_edge("fetch_data",         "generate_summary")
    builder.add_edge("generate_summary",   "validate_output")

    builder.add_conditional_edges(
        "validate_output",
        should_retry,
        {"complete": END, "retry": "generate_summary"},
    )

    return builder.compile()


# Singleton compiled graph
graph = build_graph()
