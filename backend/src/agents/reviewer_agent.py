import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from src.prompts.reviewer_prompts import (
    REVIEWER_SCORING_PROMPT,
    REVIEWER_IMPROVEMENT_PROMPT
)
from src.graph.state import AgentState
from src.utils.config_loader import get_config
from pydantic import SecretStr
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run_reviewer_agent(state: AgentState) -> AgentState:
    session_id = state.get("session_id", "unknown")
    iteration_count = state.get("iteration_count", 0)
    logger.info(
        f"[ReviewerAgent] Starting review for iteration {iteration_count} session {session_id}")

    if state.get("error"):
        state["review_passed"] = True
        return state

    if not state.get("enhanced_prompt"):
        state["review_passed"] = True
        return state

    try:
        config = get_config()
        model_name = config.get("llm", {}).get("model", "openai/gpt-oss-120b")
        groq_api_key = os.getenv("GROQ_API_KEY")

        llm = ChatGroq(
            model=model_name,
            temperature=0.1,
            api_key=SecretStr(groq_api_key) if groq_api_key else None
        )

        score_prompt = REVIEWER_SCORING_PROMPT.format(
            raw_prompt=state.get("raw_prompt", ""),
            enhanced_prompt=state.get("enhanced_prompt", ""),
            technique=state.get("selected_technique", "unknown"),
            enhancement_plan=state.get("enhancement_plan", "None"),
            context_used="Yes" if state.get("context_used") else "No"
        )

        score_resp = llm.invoke([HumanMessage(content=score_prompt)])
        score_text = str(score_resp.content).strip()
        if score_text.startswith("```json"):
            score_text = score_text[7:]
        if score_text.endswith("```"):
            score_text = score_text[:-3]
        score_text = score_text.strip()

        try:
            score_data = json.loads(score_text)
            clarity = score_data.get("clarity", 0.5)
            specificity = score_data.get("specificity", 0.5)
            technique_application = score_data.get(
                "technique_application", 0.5)
            completeness = score_data.get("completeness", 0.5)
            actionability = score_data.get("actionability", 0.5)
            context_integration = score_data.get("context_integration", 0.5)
            overall_score = score_data.get("overall_score", 0.5)
            passed = score_data.get("passed", False)
            feedback = score_data.get(
                "feedback", "Could not parse reviewer response. Retrying.")
        except Exception as e:
            logger.warning(
                f"[ReviewerAgent] Failed to parse scoring JSON: {str(e)}")
            clarity = specificity = technique_application = completeness = actionability = context_integration = 0.5
            overall_score = 0.5
            passed = False
            feedback = "Could not parse reviewer response. Retrying."

        logger.info(
            f"[ReviewerAgent] Score: {overall_score:.2f} | Passed: {passed}")
        logger.info(
            f"[ReviewerAgent] clarity={clarity} specificity={specificity} technique={technique_application} completeness={completeness} actionability={actionability} context={context_integration}")

        feedback_text = feedback

        if not passed and iteration_count < state.get("max_iterations", 3):
            improv_prompt = REVIEWER_IMPROVEMENT_PROMPT.format(
                score=overall_score,
                raw_prompt=state.get("raw_prompt", ""),
                enhanced_prompt=state.get("enhanced_prompt", ""),
                technique=state.get("selected_technique", "unknown"),
                clarity=clarity,
                specificity=specificity,
                technique_application=technique_application,
                completeness=completeness,
                actionability=actionability,
                context_integration=context_integration,
                iteration=iteration_count,
                max_iterations=state.get("max_iterations", 3)
            )
            try:
                improv_resp = llm.invoke([HumanMessage(content=improv_prompt)])
                improv_text = str(improv_resp.content).strip()
                if improv_text.startswith("```json"):
                    improv_text = improv_text[7:]
                if improv_text.endswith("```"):
                    improv_text = improv_text[:-3]
                improv_text = improv_text.strip()

                improv_data = json.loads(improv_text)
                priority_fixes = improv_data.get("priority_fixes", [])
                weakest_dimension = improv_data.get(
                    "weakest_dimension", "unknown")
                suggested_adjustment = improv_data.get(
                    "suggested_adjustment", "")

                feedback_text = (
                    f"Priority fixes: {'; '.join(priority_fixes)}\n"
                    f"Weakest dimension: {weakest_dimension}\n"
                    f"Suggested adjustment: {suggested_adjustment}"
                )
                logger.info(
                    "[ReviewerAgent] Improvement feedback generated for next iteration")
            except Exception as e:
                logger.warning(
                    f"[ReviewerAgent] Failed to parse improvement JSON: {str(e)}")
        else:
            if passed:
                logger.info(
                    "[ReviewerAgent] Review PASSED — exiting enhancement loop")
            else:
                logger.info(
                    "[ReviewerAgent] Max iterations reached — forcing exit")

        state["reviewer_score"] = overall_score
        state["reviewer_feedback"] = feedback_text
        state["review_passed"] = passed

        score_meta = f"\n[Review scores] clarity={clarity} specificity={specificity} technique={technique_application} completeness={completeness} actionability={actionability} overall={overall_score}"
        current_plan = state.get("enhancement_plan", "")
        if current_plan:
            state["enhancement_plan"] = current_plan + score_meta
        else:
            state["enhancement_plan"] = score_meta

        return state

    except Exception as e:
        logger.error(f"[ReviewerAgent] Error: {str(e)}")
        state["error"] = str(e)
        state["review_passed"] = True
        return state
