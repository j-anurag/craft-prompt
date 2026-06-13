import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from src.prompts.planner_prompts import (
    INTENT_DETECTION_PROMPT,
    TECHNIQUE_SELECTION_PROMPT
)
from src.graph.state import AgentState
from src.utils.config_loader import get_config
from src.utils.logger import get_logger
from src.utils.helpers import format_history

logger = get_logger(__name__)

def run_planner_agent(state: AgentState) -> AgentState:
    session_id = state.get('session_id', 'unknown')
    logger.info(f"[PlannerAgent] Starting for session {session_id}")
    
    if state.get("error"):
        logger.info(f"[PlannerAgent] Skipping due to existing error in session {session_id}")
        return state

    try:
        config = get_config()
        model_name = config.get("llm", {}).get("model", "openai/gpt-oss-120b")
        groq_api_key = os.getenv("GROQ_API_KEY")
        
        llm = ChatGroq(
            model=model_name,
            temperature=0.1,
            api_key=groq_api_key
        )
        
        raw_prompt = state.get("raw_prompt", "")
        context_summary = state.get("context_summary", "")
        if not context_summary:
            context_summary = "None"
            
        history = format_history(state.get("history", []))
        
        intent_prompt = INTENT_DETECTION_PROMPT.format(
            raw_prompt=raw_prompt,
            context_summary=context_summary,
            history=history
        )
        
        intent_resp = llm.invoke([HumanMessage(content=intent_prompt)])
        intent_text = intent_resp.content.strip()
        if intent_text.startswith("```json"):
            intent_text = intent_text[7:]
        if intent_text.endswith("```"):
            intent_text = intent_text[:-3]
        intent_text = intent_text.strip()
            
        try:
            intent_data = json.loads(intent_text)
            intent = intent_data.get("intent", "other")
            confidence = intent_data.get("confidence", 0.5)
            reasoning = intent_data.get("reasoning", "")
        except Exception as e:
            logger.warning(f"[PlannerAgent] Failed to parse intent JSON: {str(e)}")
            intent = "other"
            confidence = 0.5
            reasoning = "Could not parse intent"
            
        logger.info(f"[PlannerAgent] Detected intent: {intent} (confidence: {confidence})")
        
        context_available = "Yes" if state.get("context_used") else "No"
        
        tech_prompt = TECHNIQUE_SELECTION_PROMPT.format(
            raw_prompt=raw_prompt,
            intent=intent,
            confidence=confidence,
            context_available=context_available,
            context_summary=context_summary
        )
        
        tech_resp = llm.invoke([HumanMessage(content=tech_prompt)])
        tech_text = tech_resp.content.strip()
        if tech_text.startswith("```json"):
            tech_text = tech_text[7:]
        if tech_text.endswith("```"):
            tech_text = tech_text[:-3]
        tech_text = tech_text.strip()
        
        try:
            tech_data = json.loads(tech_text)
            primary_technique = tech_data.get("primary_technique", "chain_of_thought")
            primary_reason = tech_data.get("primary_reason", "Default fallback technique")
            secondary_technique = tech_data.get("secondary_technique")
            secondary_reason = tech_data.get("secondary_reason")
            enhancement_plan = tech_data.get("enhancement_plan", "Enhance the prompt with step-by-step reasoning.")
        except Exception as e:
            logger.warning(f"[PlannerAgent] Failed to parse technique JSON: {str(e)}")
            primary_technique = "chain_of_thought"
            primary_reason = "Default fallback technique"
            secondary_technique = None
            secondary_reason = None
            enhancement_plan = "Enhance the prompt with step-by-step reasoning."
            
        logger.info(f"[PlannerAgent] Selected technique: {primary_technique}")
        
        state["intent"] = intent
        state["selected_technique"] = primary_technique
        state["technique_reason"] = primary_reason
        
        if secondary_technique and str(secondary_technique).lower() != "null":
            enhancement_plan += f"\nSecondary technique: {secondary_technique} — {secondary_reason}"
        
        state["enhancement_plan"] = enhancement_plan
        return state
        
    except Exception as e:
        logger.error(f"[PlannerAgent] Error: {str(e)}")
        state["error"] = str(e)
        return state
