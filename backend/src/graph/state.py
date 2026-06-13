from typing import TypedDict, Optional, List
from langgraph.graph import add_messages

class AgentState(TypedDict):
    session_id: str
    
    raw_prompt: str
    user_context: Optional[str]

    file_context: Optional[str]
    context_summary: Optional[str]
    context_used: bool

    intent: Optional[str]
    selected_technique: Optional[str]
    technique_reason: Optional[str]
    enhancement_plan: Optional[str]

    enhanced_prompt: Optional[str]
    enhancement_version: int

    reviewer_score: Optional[float]
    reviewer_feedback: Optional[str]
    review_passed: bool

    iteration_count: int
    max_iterations: int

    final_prompt: Optional[str]
    final_explanation: Optional[str]

    history: List[dict]

    error: Optional[str]
