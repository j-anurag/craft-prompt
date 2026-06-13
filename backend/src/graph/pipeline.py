from langgraph.graph import StateGraph, END
from src.graph.state import AgentState
from src.agents.context_agent import run_context_agent
from src.agents.planner_agent import run_planner_agent
from src.agents.enhancer_agent import run_enhancer_agent
from src.agents.reviewer_agent import run_reviewer_agent
from src.agents.output_agent import run_output_agent
from src.utils.logger import get_logger
from src.utils.config_loader import get_config
from src.memory.session_store import session_store

logger = get_logger(__name__)


def should_loop_or_exit(state: AgentState) -> str:
    logger = get_logger(__name__)

    # Always exit on error
    if state.get("error"):
        logger.warning("[Router] Error detected — forcing exit to output")
        return "output"

    # Exit if review passed
    if state.get("review_passed"):
        logger.info(
            f"[Router] Review passed (score={state.get('reviewer_score', 0):.2f}) — routing to output")
        return "output"

    # Exit if max iterations reached
    current = state.get("iteration_count", 0)
    max_iter = state.get("max_iterations", 3)
    if current >= max_iter:
        logger.warning(
            f"[Router] Max iterations ({max_iter}) reached — forcing exit to output")
        return "output"

    # Loop back to enhancer
    logger.info(
        f"[Router] Review failed (score={state.get('reviewer_score', 0):.2f}) — looping back to enhancer (iteration {current}/{max_iter})")
    return "enhancer"


def build_pipeline():
    graph = StateGraph(AgentState)

    graph.add_node("context", run_context_agent)
    graph.add_node("planner", run_planner_agent)
    graph.add_node("enhancer", run_enhancer_agent)
    graph.add_node("reviewer", run_reviewer_agent)
    graph.add_node("output", run_output_agent)

    graph.set_entry_point("context")
    graph.add_edge("context", "planner")
    graph.add_edge("planner", "enhancer")
    graph.add_edge("enhancer", "reviewer")

    graph.add_conditional_edges(
        "reviewer",
        should_loop_or_exit,
        {
            "enhancer": "enhancer",
            "output": "output"
        }
    )

    graph.add_edge("output", END)

    return graph.compile()


pipeline = build_pipeline()


def run_pipeline(initial_state: dict) -> AgentState:
    config = get_config()

    if "iteration_count" not in initial_state:
        initial_state["iteration_count"] = 0
    if "max_iterations" not in initial_state:
        initial_state["max_iterations"] = config.get(
            "agents", {}).get("max_review_iterations", 3)
    if "enhancement_version" not in initial_state:
        initial_state["enhancement_version"] = 1
    if "review_passed" not in initial_state:
        initial_state["review_passed"] = False
    if "context_used" not in initial_state:
        initial_state["context_used"] = False
    if "error" not in initial_state:
        initial_state["error"] = None
    if "history" not in initial_state:
        session_id = initial_state.get("session_id")
        history_text = session_store.get_history_text(
            session_id) if session_id else ""
        initial_state["history"] = [
            {"role": "system", "content": history_text}] if history_text else []

    session_id = initial_state.get("session_id", "unknown")
    logger.info(f"Starting pipeline run for session {session_id}")

    try:
        final_state = pipeline.invoke(initial_state)
        logger.info(f"Completed pipeline run for session {session_id}")
        return final_state
    except Exception as e:
        logger.error(f"Pipeline error for session {session_id}: {str(e)}")
        initial_state["error"] = str(e)
        return initial_state
