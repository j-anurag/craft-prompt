import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from src.vectorstore.chroma_store import ChromaStore
from src.utils.config_loader import get_config
from src.utils.logger import get_logger
from src.utils.helpers import truncate_text
from src.prompts.planner_prompts import CONTEXT_SUMMARY_PROMPT
from src.graph.state import AgentState
from pydantic import SecretStr

logger = get_logger(__name__)


def run_context_agent(state: AgentState) -> AgentState:
    session_id = state.get("session_id", "unknown")
    logger.info(f"[ContextAgent] Starting for session {session_id}")

    try:
        config = get_config()
        chroma_store = ChromaStore()

        if not chroma_store.has_session_data(session_id):
            logger.info("[ContextAgent] No file context found for session")
            state["file_context"] = ""
            state["context_summary"] = ""
            state["context_used"] = False
            return state

        query_text = state.get("raw_prompt", "")
        if not query_text:
            query_text = "Summarize the context"

        chunks = chroma_store.query(
            query_text=query_text,
            session_id=session_id,
            n_results=5
        )

        if not chunks:
            logger.info("[ContextAgent] No file context found for session")
            state["file_context"] = ""
            state["context_summary"] = ""
            state["context_used"] = False
            return state

        file_context = "\n---\n".join(chunks)
        logger.info(
            f"[ContextAgent] Retrieved {len(chunks)} chunks from vector store")
        config = get_config()
        model_name = config.get("llm", {}).get("model", "openai/gpt-oss-120b")
        groq_api_key = os.getenv("GROQ_API_KEY")

        llm = ChatGroq(
            model=model_name,
            temperature=0.3,
            api_key=SecretStr(groq_api_key) if groq_api_key else None
        )

        truncated_chunks = truncate_text(file_context, max_chars=3000)
        formatted_prompt = CONTEXT_SUMMARY_PROMPT.format(
            chunks=truncated_chunks,
            raw_prompt=state.get("raw_prompt", "")
        )

        response = llm.invoke([HumanMessage(content=formatted_prompt)])
        summary = response.content

        logger.info(
            f"[ContextAgent] Context summary generated ({len(summary)} chars)")

        state["file_context"] = file_context
        state["context_summary"] = summary
        state["context_used"] = True
        return state

    except Exception as e:
        logger.error(f"[ContextAgent] Error: {str(e)}")
        state["error"] = str(e)
        return state
