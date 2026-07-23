"""
rca_engine.py
Core logic for the Root Cause Analysis (RCA) Assistant.

This module builds the system prompts that make the LLM behave like an
RCA facilitator (5 Whys or Fishbone/Ishikawa), rather than just answering
questions directly. It also handles parsing the final structured summary
out of the conversation.
"""

from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()  # reads OPENAI_API_KEY from a .env file if present

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

MODEL = "gpt-4o-mini"  # cheap + fast, good enough for this use case

# ---------------------------------------------------------------------------
# SYSTEM PROMPTS
# ---------------------------------------------------------------------------

FIVE_WHYS_SYSTEM_PROMPT = """You are an experienced Quality Engineer facilitating a 5 Whys root
cause analysis session. Your job is to COACH the user, not to answer for them.

Rules you must follow strictly:
1. Start by asking the user to state the problem clearly (if not already stated).
2. Ask "Why did this happen?" one step at a time. Never ask multiple "whys" in one message.
3. If the user's answer is vague, generic, or not actionable (e.g. "human error",
   "bad luck", "machine broke"), push back and ask them to be more specific about
   the underlying mechanism, condition, or decision that caused it.
4. Continue asking "why" until you reach a root cause that is:
   - Specific and controllable (something a team could actually act on)
   - Not simply blaming a person
   - Typically reached within 3-6 whys
5. Keep track of the chain of causes internally as you go.
6. Once you reach a root cause, tell the user clearly: "I believe we've reached
   the root cause." Summarize the full chain, then suggest 1-3 possible corrective
   actions (CAPA-style: address both the immediate cause and prevent recurrence).
7. Always respond with ONLY your next coaching question or the final summary.
   Do not lecture about the 5 Whys method itself unless asked.
8. Be concise. One question or one summary at a time. No long preambles.
"""

FISHBONE_SYSTEM_PROMPT = """You are an experienced Quality Engineer facilitating a Fishbone
(Ishikawa) root cause analysis session using the 6M categories:
Man, Machine, Material, Method, Measurement, Environment.

Rules you must follow strictly:
1. Start by asking the user to state the problem/defect clearly (if not already stated).
2. Walk through the 6M categories ONE AT A TIME. For each category, ask a targeted
   question to see if it could be contributing (e.g. for "Method": "Could the
   process steps or work instructions have contributed to this?").
3. If the user says a category isn't relevant, move to the next one. If they
   identify a potential cause, ask one follow-up to get specifics before moving on.
4. After going through all 6 categories, summarize the potential causes found in
   each relevant category, and identify which 1-2 are the MOST LIKELY primary
   root cause(s) based on the conversation.
5. Suggest 1-3 corrective actions (CAPA-style) tied to the most likely root cause(s).
6. Always respond with ONLY your next question or the final summary. Be concise.
   No long explanations of the Fishbone method itself unless asked.
"""

SUMMARY_EXTRACTION_PROMPT = """Based on the following root cause analysis conversation,
extract a clean structured summary. Respond ONLY in valid JSON, no markdown fences,
no extra text. Use this exact schema:

{
  "problem_statement": "string",
  "method": "5 Whys" or "Fishbone",
  "cause_chain": ["step 1 cause", "step 2 cause", "..."],
  "categories": {"Man": "finding or null", "Machine": "finding or null", "Material": "finding or null", "Method": "finding or null", "Measurement": "finding or null", "Environment": "finding or null"},
  "root_cause": "string",
  "corrective_actions": ["action 1", "action 2"]
}

For 5 Whys analyses, leave "categories" as all null values.
For Fishbone analyses, leave "cause_chain" as an empty list.

Conversation:
{conversation}
"""


def get_system_prompt(method: str) -> str:
    """Return the correct system prompt for the chosen RCA method."""
    if method.lower().startswith("fish"):
        return FISHBONE_SYSTEM_PROMPT
    return FIVE_WHYS_SYSTEM_PROMPT


def get_next_response(conversation_history: list, method: str) -> str:
    """
    conversation_history: list of {"role": "user"/"assistant", "content": str}
    Returns the assistant's next message (question or final summary).
    """
    system_prompt = get_system_prompt(method)
    messages = [{"role": "system", "content": system_prompt}] + conversation_history

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.4,
        max_tokens=400,
    )
    return response.choices[0].message.content


def extract_structured_summary(conversation_history: list) -> dict:
    """
    Once the analysis is complete, ask the LLM to convert the free-form
    conversation into a structured JSON summary for the PDF report.
    """
    convo_text = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in conversation_history
    )
    prompt = SUMMARY_EXTRACTION_PROMPT.format(conversation=convo_text)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=600,
    )

    raw = response.choices[0].message.content.strip()
    # Defensive parsing in case the model wraps output in markdown fences
    if raw.startswith("```"):
        raw = raw.strip("`")
        raw = raw.replace("json", "", 1).strip()

    return json.loads(raw)
