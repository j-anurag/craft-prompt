from src.graph.pipeline import run_pipeline
result = run_pipeline({
    "session_id": "smoke_test_001",
    "raw_prompt": "Explain transformer architecture in simple terms",
    "user_context": None,
    "history": []
})
print("\n--- SMOKE TEST OUTPUT ---")
print("Intent:", result.get("intent"))
print("Technique:", result.get("selected_technique"))
print("Plan:", result.get("enhancement_plan"))
print("Error:", result.get("error"))
