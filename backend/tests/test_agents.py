from src.agents.output_agent import run_output_agent
from src.agents.reviewer_agent import run_reviewer_agent
from src.agents.enhancer_agent import run_enhancer_agent
from src.agents.planner_agent import run_planner_agent
from src.agents.context_agent import run_context_agent
from langchain_core.messages import AIMessage
from unittest.mock import patch
from datetime import datetime
from src.utils.helpers import format_history
from main import app
from fastapi.testclient import TestClient
from llama_index.core import Document
from src.vectorstore.chroma_store import ChromaStore
from src.memory.session_store import session_store
from src.graph.pipeline import build_pipeline, run_pipeline, should_loop_or_exit
from src.graph.state import AgentState


def test_pipeline_builds():
    pipeline = build_pipeline()
    assert pipeline is not None


def test_pipeline_stub_run():
    initial_state = {
        "session_id": "test_pipeline_001",
        "raw_prompt": "Write a blog post about AI",
        "user_context": None,
        "history": []
    }

    result = run_pipeline(initial_state)

    assert result.get("final_prompt") is not None
    assert result.get("error") is None
    assert result.get("iteration_count") == 1
    assert result.get("selected_technique") == "chain_of_thought"


def test_router_loops():
    state = {
        "review_passed": False,
        "iteration_count": 1,
        "max_iterations": 3
    }
    res = should_loop_or_exit(state)
    assert res == "enhancer"


def test_router_exits_on_pass():
    state = {
        "review_passed": True,
        "iteration_count": 1,
        "max_iterations": 3
    }
    res = should_loop_or_exit(state)
    assert res == "output"


def test_router_exits_on_max_iterations():
    state = {
        "review_passed": False,
        "iteration_count": 3,
        "max_iterations": 3
    }
    res = should_loop_or_exit(state)
    assert res == "output"


def test_router_exits_on_error():
    state = {
        "error": "something went wrong"
    }
    res = should_loop_or_exit(state)
    assert res == "output"


client = TestClient(app)


def test_context_agent_no_files():
    state = {
        "session_id": "test_ctx_no_files",
        "raw_prompt": "Hello",
        "user_context": None,
        "history": []
    }

    store = ChromaStore()
    store.delete_session("test_ctx_no_files")

    result = run_context_agent(state)
    assert result.get("context_used") is False
    assert result.get("file_context") == ""
    assert result.get("error") is None


def test_context_agent_with_files():
    sid = session_store.create_session()

    docs = [
        Document(text="Machine learning pipelines involve data prep, training, and deployment.", metadata={
                 "filename": "doc1.txt", "chunk_index": 0}),
        Document(text="Deep learning uses neural networks with multiple layers.", metadata={
                 "filename": "doc2.txt", "chunk_index": 0}),
        Document(text="Pipelines automate ML workflows.", metadata={
                 "filename": "doc3.txt", "chunk_index": 0})
    ]

    store = ChromaStore()
    store.add_documents(docs, sid)

    state = {
        "session_id": sid,
        "raw_prompt": "Explain machine learning pipelines"
    }

    result = run_context_agent(state)

    assert result.get("context_used") is True
    assert len(result.get("file_context", "")) > 0
    assert len(result.get("context_summary", "")) > 0
    assert result.get("error") is None

    store.delete_session(sid)


def test_upload_endpoint():
    content = b"# Test\nThis is about neural networks and deep learning."
    response = client.post(
        "/api/v1/upload",
        data={"session_id": "new"},
        files=[("files", ("test.md", content, "text/markdown"))]
    )

    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert len(data["files_uploaded"]) == 1
    assert data["files_uploaded"][0]["filename"] == "test.md"


@patch("src.agents.planner_agent.ChatGroq")
def test_planner_agent_basic(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "technical_coding", "confidence": 0.9, "reasoning": "coding task"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "chain_of_thought", "primary_reason": "complex logic", "enhancement_plan": "Step by step plan."}\n```')
    ]
    state = {
        "session_id": "test_planner_001",
        "raw_prompt": "Write a Python function to sort a list of dicts by key",
        "user_context": None,
        "context_summary": "",
        "context_used": False,
        "history": [],
        "error": None,
        "iteration_count": 0,
        "enhancement_version": 1,
        "review_passed": False,
        "max_iterations": 3
    }
    result = run_planner_agent(state)
    assert result.get("intent") is not None
    assert result.get("intent") != "stub_intent"
    assert result.get("selected_technique") in [
        "role_prompting", "few_shot", "chain_of_thought",
        "prompt_chaining", "constraints_formatting"
    ]
    assert result.get("enhancement_plan") is not None
    assert result.get("error") is None
    print(f"\nIntent: {result['intent']}")
    print(f"Technique: {result['selected_technique']}")
    print(f"Reason: {result['technique_reason']}")


@patch("src.agents.planner_agent.ChatGroq")
def test_planner_agent_creative(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "creative_writing", "confidence": 0.9, "reasoning": "story"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "role_prompting", "primary_reason": "story", "enhancement_plan": "Plan."}\n```')
    ]
    state = {
        "session_id": "test_planner_002",
        "raw_prompt": "Write a short fantasy story about a dragon who learns to code",
        "user_context": None,
        "context_summary": "",
        "context_used": False,
        "history": [],
        "error": None,
        "iteration_count": 0,
        "enhancement_version": 1,
        "review_passed": False,
        "max_iterations": 3
    }
    result = run_planner_agent(state)
    assert result.get("intent") == "creative_writing"
    assert result.get("selected_technique") in [
        "role_prompting", "few_shot", "constraints_formatting"
    ]


@patch("src.agents.planner_agent.ChatGroq")
def test_planner_agent_with_context(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "technical_coding", "confidence": 0.9, "reasoning": "FastAPI"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "chain_of_thought", "primary_reason": "complex logic", "enhancement_plan": "Plan."}\n```')
    ]
    state = {
        "session_id": "test_planner_003",
        "raw_prompt": "Explain how to use FastAPI dependency injection",
        "user_context": None,
        "context_summary": "The document covers FastAPI best practices, dependency injection, and async route handlers.",
        "context_used": True,
        "history": [],
        "error": None,
        "iteration_count": 0,
        "enhancement_version": 1,
        "review_passed": False,
        "max_iterations": 3
    }
    result = run_planner_agent(state)
    assert result.get("intent") in ["technical_coding", "research_explanation"]
    assert result.get("error") is None


def test_planner_agent_skips_on_error():
    state = {
        "session_id": "test_planner_error",
        "error": "upstream failure"
    }
    result = run_planner_agent(state)
    assert result.get("intent") is None
    assert result.get("error") == "upstream failure"


def test_format_history():
    assert format_history([]) == "None"

    history = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there"}
    ]
    res = format_history(history)
    assert "User: Hello" in res
    assert "Assistant: Hi there" in res


@patch("src.agents.enhancer_agent.ChatGroq")
def test_enhancer_all_techniques(mock_llm_class):
    mock_llm = mock_llm_class.return_value

    def mock_invoke(messages):
        content = f"Here is the enhanced prompt applying {messages[0].content[-50:]}. It goes step by step and considers everything requested in detail to exceed the fifty character limit."
        return AIMessage(content=content)
    mock_llm.invoke.side_effect = mock_invoke

    base_state = {
        "session_id": "test_enhancer_001",
        "raw_prompt": "Explain how neural networks learn",
        "user_context": None,
        "context_summary": "",
        "context_used": False,
        "history": [],
        "error": None,
        "iteration_count": 0,
        "enhancement_version": 1,
        "review_passed": False,
        "max_iterations": 3,
        "reviewer_feedback": None,
        "intent": "research_explanation",
        "enhancement_plan": "Explain step by step with clear structure"
    }

    techniques = ["role_prompting", "few_shot", "chain_of_thought",
                  "prompt_chaining", "constraints_formatting"]
    for technique in techniques:
        state = base_state.copy()
        state["selected_technique"] = technique

        result = run_enhancer_agent(state)

        assert result.get("enhanced_prompt") is not None
        assert len(result["enhanced_prompt"]) > 50
        assert result["enhanced_prompt"] != result["raw_prompt"]
        assert result["error"] is None
        assert result["iteration_count"] == 1
        print(f"--- {technique} ---\n{result['enhanced_prompt'][:200]}\n")


def test_enhancer_skips_on_error():
    state = {
        "error": "planner failed",
        "iteration_count": 0
    }
    result = run_enhancer_agent(state)
    assert result.get("enhanced_prompt") is None
    assert result.get("error") == "planner failed"


@patch("src.agents.enhancer_agent.ChatGroq")
def test_enhancer_uses_context(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.return_value = AIMessage(
        content="Here is a detailed guide on Kubernetes resource limits with proper formatting and structure to exceed 50 characters.")

    state = {
        "context_summary": "The document covers Kubernetes pod scheduling, node affinity rules, and resource limits.",
        "context_used": True,
        "raw_prompt": "How do I configure resource limits in Kubernetes?",
        "selected_technique": "chain_of_thought",
        "intent": "technical_coding",
        "enhancement_plan": "Break down into reasoning steps",
        "iteration_count": 0
    }
    result = run_enhancer_agent(state)

    enhanced = result.get("enhanced_prompt", "")
    assert "Kubernetes" in enhanced or "resource" in enhanced.lower()
    assert result.get("error") is None


@patch("src.agents.enhancer_agent.ChatGroq")
def test_enhancer_uses_reviewer_feedback(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.return_value = AIMessage(
        content="Summary of article with constraints and specific output format requirements to exceed the fifty char boundary.")

    state = {
        "reviewer_feedback": "The prompt lacks specific output format requirements",
        "selected_technique": "constraints_formatting",
        "raw_prompt": "Summarise this article",
        "intent": "research_explanation",
        "enhancement_plan": "Add output constraints",
        "iteration_count": 1,
        "enhancement_version": 2
    }
    result = run_enhancer_agent(state)
    assert result.get("enhanced_prompt") is not None
    assert result.get("iteration_count") == 2
    assert result.get("enhancement_version") == 3
    assert result.get("error") is None


@patch("src.agents.enhancer_agent.ChatGroq")
@patch("src.agents.planner_agent.ChatGroq")
@patch("src.agents.context_agent.ChatGroq")
def test_full_pipeline_with_real_agents(mock_ctx, mock_planner, mock_enhancer):
    mock_ctx.return_value.invoke.return_value = AIMessage(
        content="Mock context summary")
    mock_planner.return_value.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "business_writing", "confidence": 0.9, "reasoning": "LinkedIn post"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "role_prompting", "primary_reason": "Post", "enhancement_plan": "Plan"}\n```')
    ]
    mock_enhancer.return_value.invoke.return_value = AIMessage(
        content="Enhanced LinkedIn post prompt that is more than fifty characters long.")

    result = run_pipeline({
        "session_id": "test_full_001",
        "raw_prompt": "Write a LinkedIn post announcing my new AI project",
        "user_context": "The project is a prompt enhancement tool using LangGraph",
        "history": []
    })

    assert result.get("error") is None
    assert result.get("enhanced_prompt") is not None
    assert result.get("selected_technique") is not None
    assert result.get("intent") is not None
    print(f"\nIntent: {result['intent']}")
    print(f"Technique: {result['selected_technique']}")
    print(f"Enhanced Prompt: {result['enhanced_prompt'][:100]}")


@patch("src.agents.reviewer_agent.ChatGroq")
def test_reviewer_passes_good_prompt(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.return_value = AIMessage(
        content='```json\n{"clarity": 0.9, "specificity": 0.9, "technique_application": 0.9, "completeness": 0.9, "actionability": 0.9, "context_integration": 1.0, "overall_score": 0.92, "passed": true, "feedback": "Excellent prompt."}\n```')

    state = {
        "session_id": "test_reviewer_001",
        "raw_prompt": "Explain machine learning",
        "enhanced_prompt": "You are a senior machine learning engineer...",
        "selected_technique": "role_prompting",
        "enhancement_plan": "Apply expert persona with CoT structure",
        "context_used": False,
        "iteration_count": 1,
        "max_iterations": 3,
        "error": None,
        "review_passed": False,
        "reviewer_feedback": None,
        "reviewer_score": None
    }
    result = run_reviewer_agent(state)
    assert result.get("reviewer_score") is not None
    assert result["reviewer_score"] >= 0.0
    assert isinstance(result["reviewer_score"], float)
    assert result["reviewer_feedback"] is not None
    assert result["error"] is None
    print(f"Score: {result['reviewer_score']}")
    print(f"Passed: {result['review_passed']}")
    print(f"Feedback: {result['reviewer_feedback']}")


@patch("src.agents.reviewer_agent.ChatGroq")
def test_reviewer_fails_poor_prompt(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.side_effect = [
        AIMessage(content='```json\n{"clarity": 0.5, "specificity": 0.3, "technique_application": 0.2, "completeness": 0.5, "actionability": 0.4, "context_integration": 1.0, "overall_score": 0.45, "passed": false, "feedback": "Too short."}\n```'),
        AIMessage(
            content='```json\n{"priority_fixes": ["Make it longer"], "weakest_dimension": "specificity", "suggested_adjustment": "Add more details"}\n```')
    ]

    state = {
        "enhanced_prompt": "tell me about ml",
        "iteration_count": 1,
        "max_iterations": 3
    }
    result = run_reviewer_agent(state)
    assert result.get("reviewer_score") < 0.75
    assert result.get("review_passed") is False
    assert result.get("reviewer_feedback") is not None
    assert len(result["reviewer_feedback"]) > 20
    print(f"Score: {result['reviewer_score']}")
    print(f"Feedback: {result['reviewer_feedback']}")


def test_reviewer_skips_on_error():
    state = {
        "error": "enhancer crashed"
    }
    result = run_reviewer_agent(state)
    assert result.get("review_passed") is True
    assert result.get("error") == "enhancer crashed"


def test_reviewer_skips_on_empty_prompt():
    state = {
        "enhanced_prompt": None
    }
    result = run_reviewer_agent(state)
    assert result.get("review_passed") is True


@patch("src.agents.reviewer_agent.ChatGroq")
@patch("src.agents.enhancer_agent.ChatGroq")
@patch("src.agents.planner_agent.ChatGroq")
@patch("src.agents.context_agent.ChatGroq")
def test_full_pipeline_loop(mock_ctx, mock_planner, mock_enhancer, mock_reviewer):
    mock_ctx.return_value.invoke.return_value = AIMessage(content="Mock")
    mock_planner.return_value.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "general", "confidence": 0.9, "reasoning": "help"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "chain_of_thought", "primary_reason": "default", "enhancement_plan": "Plan"}\n```')
    ]
    mock_enhancer.return_value.invoke.side_effect = [
        AIMessage(content="Enhanced prompt 1 that exceeds fifty characters long."),
        AIMessage(content="Enhanced prompt 2 that exceeds fifty characters long.")
    ]
    mock_reviewer.return_value.invoke.side_effect = [
        AIMessage(
            content='```json\n{"overall_score": 0.5, "passed": false, "feedback": "Needs work"}\n```'),
        AIMessage(
            content='```json\n{"priority_fixes": ["Fix"], "weakest_dimension": "specificity", "suggested_adjustment": "Add"}\n```'),
        AIMessage(
            content='```json\n{"overall_score": 0.6, "passed": false, "feedback": "Still needs work"}\n```'),
        AIMessage(
            content='```json\n{"priority_fixes": ["Fix"], "weakest_dimension": "specificity", "suggested_adjustment": "Add"}\n```')
    ]

    result = run_pipeline({
        "session_id": "test_loop_001",
        "raw_prompt": "help me",
        "user_context": None,
        "history": [],
        "max_iterations": 2
    })

    assert result.get("final_prompt") is not None
    assert result.get("iteration_count") <= 2
    assert result.get("reviewer_score") is not None
    print(f"Iterations used: {result['iteration_count']}")
    print(f"Final score: {result['reviewer_score']}")
    print(f"Technique: {result['selected_technique']}")


def test_router_logs_correctly():
    # error set
    state = AgentState(error="some error")
    assert should_loop_or_exit(state) == "output"

    # review_passed=True
    state = AgentState(review_passed=True)
    assert should_loop_or_exit(state) == "output"

    # iteration_count >= max_iterations
    state = AgentState(iteration_count=3, max_iterations=3)
    assert should_loop_or_exit(state) == "output"

    # loop back
    state = AgentState(review_passed=False,
                       iteration_count=1, max_iterations=3)
    assert should_loop_or_exit(state) == "enhancer"


@patch("src.agents.output_agent.ChatGroq")
def test_output_agent_full(mock_llm_class):
    mock_llm = mock_llm_class.return_value
    mock_llm.invoke.return_value = AIMessage(
        content="Here is a detailed explanation that exceeds the fifty character limit for testing purposes and covers everything.")

    state = {
        "session_id": "test_output_001",
        "raw_prompt": "Write a SQL query to find duplicate emails",
        "enhanced_prompt": "You are a senior database engineer with 10 years of SQL expertise. Write a SQL query to identify duplicate email addresses in a users table. Think step by step:\n1. Identify the column to check for duplicates\n2. Use GROUP BY with HAVING COUNT > 1\n3. Return both the email and occurrence count\n4. Order results by frequency descending\nProvide the query with inline comments explaining each clause.",
        "selected_technique": "role_prompting",
        "technique_reason": "Technical SQL task benefits from expert persona",
        "enhancement_plan": "Apply database expert persona with CoT structure",
        "reviewer_score": 0.88,
        "reviewer_feedback": "Strong enhancement with clear structure",
        "iteration_count": 1,
        "context_used": False,
        "context_summary": "",
        "history": [],
        "error": None,
        "review_passed": True,
        "max_iterations": 3,
        "intent": "technical_coding",
        "enhancement_version": 2
    }

    result = run_output_agent(state)
    assert result.get("final_prompt") is not None
    assert result["final_prompt"] == state["enhanced_prompt"]
    assert result.get("final_explanation") is not None
    assert len(result["final_explanation"]) > 50
    assert result.get("error") is None
    print(f"Explanation:\n{result['final_explanation']}")


def test_output_agent_error_fallback():
    state = {
        "error": "enhancer crashed mid-run",
        "enhanced_prompt": None,
        "raw_prompt": "Original raw prompt"
    }
    result = run_output_agent(state)
    assert result.get("final_prompt") == "Original raw prompt"
    assert "failed" in result.get("final_explanation", "").lower()


@patch("src.agents.output_agent.ChatGroq")
@patch("src.agents.reviewer_agent.ChatGroq")
@patch("src.agents.enhancer_agent.ChatGroq")
@patch("src.agents.planner_agent.ChatGroq")
@patch("src.agents.context_agent.ChatGroq")
def test_session_memory_persists(mock_ctx, mock_planner, mock_enhancer, mock_reviewer, mock_output):
    mock_ctx.return_value.invoke.return_value = AIMessage(content="Mock")
    mock_planner.return_value.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "general", "confidence": 0.9, "reasoning": "help"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "chain_of_thought", "primary_reason": "default", "enhancement_plan": "Plan"}\n```')
    ]
    mock_enhancer.return_value.invoke.return_value = AIMessage(
        content="Enhanced prompt")
    mock_reviewer.return_value.invoke.return_value = AIMessage(
        content='```json\n{"overall_score": 0.9, "passed": true, "feedback": "Good"}\n```')
    mock_output.return_value.invoke.return_value = AIMessage(
        content="Explanation")

    run_pipeline({
        "session_id": "test_memory_001",
        "raw_prompt": "Hello",
        "user_context": None,
        "history": []
    })

    session = session_store.get_full_session("test_memory_001")
    assert session is not None
    assert len(session["history"]) >= 2
    assert session["history"][0]["role"] == "user"
    assert session["history"][1]["role"] == "assistant"


@patch("src.agents.output_agent.ChatGroq")
@patch("src.agents.reviewer_agent.ChatGroq")
@patch("src.agents.enhancer_agent.ChatGroq")
@patch("src.agents.planner_agent.ChatGroq")
@patch("src.agents.context_agent.ChatGroq")
def test_session_carries_history(mock_ctx, mock_planner, mock_enhancer, mock_reviewer, mock_output):
    mock_ctx.return_value.invoke.return_value = AIMessage(content="Mock")
    mock_planner.return_value.invoke.side_effect = [
        AIMessage(
            content='```json\n{"intent": "general", "confidence": 0.9, "reasoning": "help"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "chain_of_thought", "primary_reason": "default", "enhancement_plan": "Plan"}\n```'),
        AIMessage(
            content='```json\n{"intent": "general", "confidence": 0.9, "reasoning": "help"}\n```'),
        AIMessage(
            content='```json\n{"primary_technique": "chain_of_thought", "primary_reason": "default", "enhancement_plan": "Plan"}\n```')
    ]
    mock_enhancer.return_value.invoke.return_value = AIMessage(
        content="Enhanced prompt")
    mock_reviewer.return_value.invoke.return_value = AIMessage(
        content='```json\n{"overall_score": 0.9, "passed": true, "feedback": "Good"}\n```')
    mock_output.return_value.invoke.return_value = AIMessage(
        content="Explanation")

    sid = "test_memory_002"
    run_pipeline({
        "session_id": sid,
        "raw_prompt": "Explain REST APIs",
        "user_context": None,
        "history": []
    })
    run_pipeline({
        "session_id": sid,
        "raw_prompt": "Now explain GraphQL",
        "user_context": None,
        "history": []
    })

    session = session_store.get_full_session(sid)
    assert len(session["history"]) >= 4


@patch("src.api.routes.run_pipeline")
def test_enhance_endpoint(mock_run_pipeline):
    mock_run_pipeline.return_value = {
        "final_prompt": "Enhanced python decorator prompt",
        "selected_technique": "few_shot",
        "technique_reason": "Provide examples",
        "reviewer_score": 0.85,
        "iteration_count": 1,
        "context_used": False,
        "error": None
    }
    response = client.post(
        "/api/v1/enhance",
        json={
            "session_id": "new",
            "raw_prompt": "Help me write a Python decorator",
            "user_context": "I am a junior Python developer"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "original_prompt" in data
    assert "enhanced_prompt" in data
    assert "technique_used" in data
    assert "technique_reason" in data
    assert "reviewer_score" in data
    assert "iterations" in data
    assert "context_used" in data
    assert data["enhanced_prompt"] != "Help me write a Python decorator"
    print(data)

    # Run test_session_endpoint as part of this flow
    sid = data["session_id"]
    # Need to mock session store slightly for the GET endpoint since we mocked pipeline
    session_store.sessions[sid] = {
        "session_id": sid,
        "created_at": datetime.utcnow(),
        "last_active": datetime.utcnow(),
        "history": [{"role": "user", "content": "Help me write a Python decorator"}, {"role": "assistant", "content": "Enhanced python decorator prompt"}],
        "files": [],
        "context_summary": ""
    }

    get_resp = client.get(f"/api/v1/session/{sid}")
    assert get_resp.status_code == 200
    get_data = get_resp.json()
    assert "turns" in get_data
    assert "files" in get_data
    assert len(get_data["turns"]) >= 2
