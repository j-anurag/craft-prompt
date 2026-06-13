import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from src.prompts.enhancer_prompts import (
    BASE_ENHANCER_PROMPT,
    ROLE_PROMPTING_TEMPLATE,
    FEW_SHOT_TEMPLATE,
    CHAIN_OF_THOUGHT_TEMPLATE,
    PROMPT_CHAINING_TEMPLATE,
    CONSTRAINTS_FORMATTING_TEMPLATE
)
from src.graph.state import AgentState
from src.utils.config_loader import get_config
from pydantic import SecretStr
from src.utils.logger import get_logger
from src.utils.helpers import format_history

logger = get_logger(__name__)


def run_enhancer_agent(state: AgentState) -> AgentState:
    session_id = state.get("session_id", "unknown")
    iteration_count = state.get("iteration_count", 0)
    logger.info(
        f"[EnhancerAgent] Starting iteration {iteration_count + 1} for session {session_id}")

    if state.get("error"):
        logger.info(
            f"[EnhancerAgent] Skipping due to existing error in session {session_id}")
        return state

    try:
        config = get_config()
        model_name = config.get("llm", {}).get("model", "openai/gpt-oss-120b")
        groq_api_key = os.getenv("GROQ_API_KEY")

        llm = ChatGroq(
            model=model_name,
            temperature=0.7,
            api_key=SecretStr(groq_api_key) if groq_api_key else None
        )

        TECHNIQUE_MAP = {
            "role_prompting": ROLE_PROMPTING_TEMPLATE,
            "few_shot": FEW_SHOT_TEMPLATE,
            "chain_of_thought": CHAIN_OF_THOUGHT_TEMPLATE,
            "prompt_chaining": PROMPT_CHAINING_TEMPLATE,
            "constraints_formatting": CONSTRAINTS_FORMATTING_TEMPLATE
        }

        selected_technique = state.get(
            "selected_technique", "chain_of_thought")
        template = TECHNIQUE_MAP.get(
            selected_technique, CHAIN_OF_THOUGHT_TEMPLATE)

        logger.info(
            f"[EnhancerAgent] Applying technique: {selected_technique}")

        base_prompt = BASE_ENHANCER_PROMPT.format(
            raw_prompt=state.get("raw_prompt", ""),
            intent=state.get("intent", "general"),
            enhancement_plan=state.get(
                "enhancement_plan", "Improve the prompt"),
            context_summary=state.get(
                "context_summary", "No file context available") or "No file context available",
            user_context=state.get(
                "user_context", "None provided") or "None provided",
            reviewer_feedback=state.get(
                "reviewer_feedback", "No previous feedback") or "No previous feedback",
            history=format_history(state.get("history", []))
        )

        final_instruction = template.format(base=base_prompt)

        response = llm.invoke([HumanMessage(content=final_instruction)])
        enhanced_prompt = str(response.content).strip()

        if len(enhanced_prompt) < 20:
            raise ValueError(
                "Enhancer returned an empty or too-short response")

        logger.info(
            f"[EnhancerAgent] Enhanced prompt generated ({len(enhanced_prompt)} chars)")

        state["enhanced_prompt"] = enhanced_prompt
        state["iteration_count"] = iteration_count + 1
        state["enhancement_version"] = state.get("enhancement_version", 1) + 1
        return state

    except Exception as e:
        logger.error(f"[EnhancerAgent] Error: {str(e)}")
        state["error"] = str(e)
        return state
