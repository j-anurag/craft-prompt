CONTEXT_SUMMARY_PROMPT = """
You are a context analysis assistant.
You have been given raw text chunks extracted from documents uploaded by the user.
Your job is to produce a clean, concise summary of the key information
that would help enhance an AI prompt.

Focus on:
- Main topics, concepts, or domain covered
- Key facts, definitions, or data points
- Any specific terminology, tone, or style present
- Constraints or requirements mentioned

Uploaded document chunks:
{chunks}

User's raw prompt (for relevance filtering):
{raw_prompt}

Respond with a focused summary in 3-5 sentences.
Only include information that is directly relevant to the prompt.
Do not add any preamble or explanation — just the summary.
"""

INTENT_DETECTION_PROMPT = """
You are an expert prompt analyst.
Your job is to analyse the user's raw prompt and detect its core intent.

Raw prompt:
{raw_prompt}

File context summary (if any):
{context_summary}

Conversation history (if any):
{history}

Classify the intent into ONE of these categories:
- creative_writing     : stories, poems, scripts, creative content
- technical_coding     : code generation, debugging, architecture, scripts
- data_analysis        : data processing, analysis, visualisation, reports
- research_explanation : explanations, summaries, research, learning
- instruction_task     : step-by-step guides, how-tos, procedures
- business_writing     : emails, proposals, reports, professional docs
- question_answering   : direct factual questions, lookups
- other                : anything that doesn't fit above

Respond ONLY in this exact JSON format (no markdown, no extra text):
{{
  "intent": "<category>",
  "confidence": <0.0 to 1.0>,
  "reasoning": "<one sentence explaining why>"
}}
"""

TECHNIQUE_SELECTION_PROMPT = """
You are an expert prompt engineer.
Given the user's prompt intent and context, select the BEST prompt engineering
technique to apply when enhancing this prompt.

User's raw prompt:
{raw_prompt}

Detected intent: {intent}
Intent confidence: {confidence}

File context available: {context_available}
Context summary: {context_summary}

Available techniques and when to use them:

1. role_prompting
   Best for: creative writing, business writing, technical tasks requiring expertise
   Effect: Assigns a specific expert persona to the AI
   Example trigger: user wants professional tone, domain expertise, or character voice

2. few_shot
   Best for: tasks where output format or style must be very specific
   Effect: Provides input-output examples to anchor style and format
   Example trigger: user wants structured output, specific formatting, or pattern matching

3. chain_of_thought
   Best for: technical coding, data analysis, research, complex reasoning
   Effect: Instructs step-by-step thinking before final answer
   Example trigger: multi-step problems, logical reasoning, debugging

4. prompt_chaining
   Best for: complex multi-part tasks that need sequential processing
   Effect: Breaks task into ordered sub-prompts
   Example trigger: long research tasks, multi-stage workflows, dependent steps

5. constraints_formatting
   Best for: question answering, instruction tasks, any prompt needing tight output control
   Effect: Adds explicit output format and length constraints
   Example trigger: user wants bullet points, JSON, word limits, specific structure

Select ONE primary technique and ONE optional secondary technique.

Respond ONLY in this exact JSON format (no markdown, no extra text):
{{
  "primary_technique": "<technique_name>",
  "primary_reason": "<one sentence why this fits best>",
  "secondary_technique": "<technique_name or null>",
  "secondary_reason": "<one sentence or null>",
  "enhancement_plan": "<3-4 sentence plan describing exactly how to enhance this prompt using the selected technique(s)>"
}}
"""
