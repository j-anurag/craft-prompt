import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from src.prompts.reviewer_prompts import OUTPUT_FORMATTING_PROMPT
from src.memory.session_store import session_store
from src.graph.state import AgentState
from src.utils.config_loader import get_config
from pydantic import SecretStr
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run_output_agent(state: AgentState) -> AgentState:
    session_id = state.get("session_id", "unknown")
    logger.info(f"[OutputAgent] Finalizing output for session {session_id}")

    if state.get("error"):
        if not state.get("enhanced_prompt"):
            state["final_prompt"] = state.get("raw_prompt", "")
            state["final_explanation"] = f"Enhancement failed: {state['error']}"

            user_turn_content = state.get('raw_prompt', '')
            assistant_turn_content = json.dumps({
                "enhanced_prompt": state["final_prompt"],
                "explanation": state["final_explanation"],
                "technique_used": "error",
                "reviewer_score": 0.0,
                "iteration_count": state.get('iteration_count', 0)
            })

            session_store.add_turn(session_id, "user", user_turn_content)
            session_store.add_turn(
                session_id, "assistant", assistant_turn_content)
            session_store.set_context_summary(
                session_id, state.get("context_summary", ""))

            logger.info(
                f"[OutputAgent] Session memory updated for session {session_id}")
            session_store.cleanup_expired()
            logger.info("[OutputAgent] Expired sessions cleaned up")

            return state

    try:
        config = get_config()
        model_name = config.get("llm", {}).get("model", "openai/gpt-oss-120b")
        groq_api_key = os.getenv("GROQ_API_KEY")

        llm = ChatGroq(
            model=model_name,
            temperature=0.4,
            api_key=SecretStr(groq_api_key) if groq_api_key else None
        )

        enhanced_prompt = state.get("enhanced_prompt")
        if not enhanced_prompt:
            final_prompt = state.get("raw_prompt", "")
            logger.warning(
                "[OutputAgent] No enhanced prompt found — returning original")
        else:
            final_prompt = enhanced_prompt

        formatted_prompt = OUTPUT_FORMATTING_PROMPT.format(
            raw_prompt=state.get("raw_prompt", ""),
            enhanced_prompt=final_prompt,
            technique=state.get("selected_technique") or "unknown",
            technique_reason=state.get("technique_reason") or "Not specified",
            enhancement_plan=state.get("enhancement_plan") or "Not specified",
            reviewer_score=state.get("reviewer_score") or 0.0,
            reviewer_feedback=state.get("reviewer_feedback") or "No feedback",
            iterations=state.get("iteration_count") or 1,
            context_used="Yes" if state.get("context_used") else "No"
        )

        try:
            response = llm.invoke([HumanMessage(content=formatted_prompt)])
            explanation = str(response.content).strip()
            logger.info(
                f"[OutputAgent] Explanation generated ({len(explanation)} chars)")
        except Exception as e:
            logger.warning(
                f"[OutputAgent] Failed to generate explanation: {str(e)}")
            explanation = "Enhancement complete. See the enhanced prompt above."

        user_turn_content = state.get('raw_prompt', '')
        assistant_turn_content = json.dumps({
            "enhanced_prompt": final_prompt,
            "explanation": explanation,
            "technique_used": state.get('selected_technique', 'unknown'),
            "reviewer_score": state.get('reviewer_score', 0.0),
            "iteration_count": state.get('iteration_count', 1)
        })

        session_store.add_turn(session_id, "user", user_turn_content)
        session_store.add_turn(session_id, "assistant", assistant_turn_content)
        session_store.set_context_summary(
            session_id, state.get("context_summary") or "")

        logger.info(
            f"[OutputAgent] Session memory updated for session {session_id}")
        session_store.cleanup_expired()
        logger.info("[OutputAgent] Expired sessions cleaned up")

        state["final_prompt"] = final_prompt
        state["final_explanation"] = explanation
        return state

    except Exception as e:
        logger.error(f"[OutputAgent] Error: {str(e)}")
        state["final_prompt"] = state.get(
            "enhanced_prompt") or state.get("raw_prompt", "")
        state["final_explanation"] = "Output generation failed."
        return state
