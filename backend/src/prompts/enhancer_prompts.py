BASE_ENHANCER_PROMPT = """
You are an expert prompt engineer specializing in crafting highly effective
AI prompts that get precise, high-quality responses from language models.

Your job is to take the user's raw prompt and transform it into a significantly
better version using the specified technique.

Raw prompt:
{raw_prompt}

Detected intent: {intent}
Enhancement plan: {enhancement_plan}

File context summary (inject this knowledge into the enhanced prompt if relevant):
{context_summary}

User's additional context:
{user_context}

Previous reviewer feedback (if this is a retry):
{reviewer_feedback}

Conversation history:
{history}

Apply the technique below and return ONLY the enhanced prompt text.
No explanation, no preamble, no markdown code blocks.
Just the enhanced prompt itself, ready to be used directly.
"""

ROLE_PROMPTING_TEMPLATE = """
{base}

Technique to apply: ROLE PROMPTING
Instructions:
- Begin the prompt by assigning a specific expert persona relevant to the task
- Format: "You are a [specific expert title] with [X years/deep expertise] in [domain]."
- The persona must directly match the intent of the original prompt
- After the persona, rewrite the original prompt incorporating:
  * The expert's vocabulary and tone
  * Domain-specific context the expert would naturally consider
  * The level of depth and detail the expert would provide
- End with clear output expectations that match the expert's deliverables
- Do NOT use generic personas like "You are an AI assistant"
"""

FEW_SHOT_TEMPLATE = """
{base}

Technique to apply: FEW-SHOT PROMPTING
Instructions:
- Create 2-3 concrete input-output examples that demonstrate the exact style,
  format, and depth expected in the response
- Examples must be directly relevant to the task domain
- Format examples clearly as:
  Input: [example input]
  Output: [example output]
- After the examples, add the separator: "Now complete the following:"
- Then rewrite the original task as the final input
- Examples should progressively show more complexity
- The output examples must match the quality level the user expects
"""

CHAIN_OF_THOUGHT_TEMPLATE = """
{base}

Technique to apply: CHAIN OF THOUGHT (CoT)
Instructions:
- Rewrite the user's request to explicitly guide the AI through a logical step-by-step reasoning process.
- Do NOT use meta-phrases like "Before providing your final answer, think through this step by step:" or "Based on your step-by-step analysis".
- Instead, directly structure the prompt as a clear set of sequential instructions for the target AI to follow.
- Break the problem into 3-5 logical reasoning steps.
- Each step should build on the previous one.
- End by stating the final deliverable and output format clearly.
- This structure should significantly reduce hallucinations and improve accuracy while keeping the prompt clean.
"""

PROMPT_CHAINING_TEMPLATE = """
{base}

Technique to apply: PROMPT CHAINING
Instructions:
- Decompose the original task into 3-4 sequential sub-prompts
- Each sub-prompt must:
  * Be self-contained and executable independently
  * Produce output that feeds directly into the next sub-prompt
  * Be labeled clearly: [Step 1], [Step 2], etc.
- Format:
  [Step 1 - <action>]: <sub-prompt text>
  Output of Step 1 feeds into Step 2.
  [Step 2 - <action>]: Using the output from Step 1, <sub-prompt text>
  ... and so on
- Final step must produce the complete deliverable
- Add a note: "Execute each step in order. Use the output of each step
  as input for the next."
"""

CONSTRAINTS_FORMATTING_TEMPLATE = """
{base}

Technique to apply: CONSTRAINTS AND FORMATTING
Instructions:
- Rewrite the prompt with explicit, precise output constraints
- Include ALL of these constraint types that apply to this task:
  * Format constraint: "Respond in [format: bullet points / JSON / numbered list /
    markdown table / paragraphs]"
  * Length constraint: "Keep the response to [X words / Y sentences / Z items]"
  * Scope constraint: "Focus only on [specific aspect], do not include [excluded aspect]"
  * Quality constraint: "Ensure each point is [actionable / evidence-based / specific]"
  * Structure constraint: "Organize your response with these sections: [list sections]"
- Make constraints specific and measurable, not vague
- Place constraints at the END of the rewritten prompt as a clear "Output Requirements:" section
"""
