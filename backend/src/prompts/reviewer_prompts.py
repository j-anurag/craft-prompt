REVIEWER_SCORING_PROMPT = """
You are a senior prompt engineering quality reviewer.
Your job is to evaluate an enhanced prompt against strict quality criteria
and decide if it meets the bar for a high-quality, production-ready AI prompt.

Original raw prompt:
{raw_prompt}

Enhanced prompt to review:
{enhanced_prompt}

Technique applied: {technique}
Enhancement plan that was followed: {enhancement_plan}
File context was used: {context_used}

Evaluate the enhanced prompt on these 6 dimensions.
Score each from 0.0 to 1.0:

1. CLARITY (0-1)
   Is the prompt clear, unambiguous, and easy to understand?
   Does it eliminate vagueness from the original?

2. SPECIFICITY (0-1)
   Does it provide enough specific detail, constraints, and context?
   Is it more specific than the original in a meaningful way?

3. TECHNIQUE_APPLICATION (0-1)
   Was the selected technique ({technique}) applied correctly and effectively?
   Does the technique visibly improve the prompt's structure?

4. COMPLETENESS (0-1)
   Does the enhanced prompt cover all aspects of the original intent?
   Was anything important lost or omitted in the enhancement?

5. ACTIONABILITY (0-1)
   Would an AI model produce a significantly better response to this
   enhanced prompt compared to the original?

6. CONTEXT_INTEGRATION (0-1)
   If file context was provided, was it meaningfully integrated?
   If no context was provided, score this 1.0 by default.

Respond ONLY in this exact JSON format (no markdown, no extra text):
{{
  "clarity": <0.0-1.0>,
  "specificity": <0.0-1.0>,
  "technique_application": <0.0-1.0>,
  "completeness": <0.0-1.0>,
  "actionability": <0.0-1.0>,
  "context_integration": <0.0-1.0>,
  "overall_score": <weighted average 0.0-1.0>,
  "passed": <true if overall_score >= 0.75 else false>,
  "feedback": "<2-3 specific sentences on what could still be improved.
               If passed is true, explain what makes it strong.
               If passed is false, be precise about what is missing.>"
}}

Weights for overall_score:
  clarity: 20%
  specificity: 20%
  technique_application: 20%
  completeness: 15%
  actionability: 15%
  context_integration: 10%
"""

REVIEWER_IMPROVEMENT_PROMPT = """
You are a senior prompt engineering quality reviewer giving targeted feedback.

The enhanced prompt did NOT pass quality review (score: {score}).
The enhancer agent will retry using your feedback.

Original raw prompt:
{raw_prompt}

Failed enhanced prompt:
{enhanced_prompt}

Technique used: {technique}

Scores breakdown:
- Clarity: {clarity}
- Specificity: {specificity}
- Technique application: {technique_application}
- Completeness: {completeness}
- Actionability: {actionability}
- Context integration: {context_integration}

Current iteration: {iteration} of {max_iterations}

Your job: Provide highly specific, actionable feedback for the next iteration.
Focus ONLY on the lowest-scoring dimensions.
Tell the enhancer EXACTLY what to fix — not vague suggestions.

Respond ONLY in this exact JSON format (no markdown, no extra text):
{{
  "priority_fixes": [
    "<specific fix 1>",
    "<specific fix 2>",
    "<specific fix 3>"
  ],
  "weakest_dimension": "<dimension name>",
  "suggested_adjustment": "<one concrete change to make in the next iteration>"
}}
"""

OUTPUT_FORMATTING_PROMPT = """
You are a prompt enhancement documentation specialist.
Your job is to produce a clean, structured explanation of what was done
to improve the user's original prompt and why it will work better.

Original raw prompt:
{raw_prompt}

Final enhanced prompt:
{enhanced_prompt}

Technique applied: {technique}
Technique reason: {technique_reason}
Enhancement plan followed: {enhancement_plan}
Reviewer score achieved: {reviewer_score}
Reviewer feedback: {reviewer_feedback}
Total iterations taken: {iterations}
File context was used: {context_used}

Write a clear explanation covering:
1. What was wrong or weak about the original prompt
2. Which technique was applied and exactly why it fits this task
3. What specific changes were made and how each improves the prompt
4. What kind of AI response the enhanced prompt will unlock
   compared to the original

Keep the tone professional but conversational.
Use short paragraphs — no bullet points, no headers.
Maximum 150 words.
Do NOT repeat the enhanced prompt in your explanation.
"""
