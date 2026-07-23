# Portfolio Write-Up: RCA Assistant

Use this as your portfolio page copy, GitHub README intro, or LinkedIn post.
Three versions are included below — pick the one that fits where you're
posting it, or mix pieces together.

---

## Short version (LinkedIn post / resume bullet)

**RCA Assistant — AI-powered Root Cause Analysis coach**
Built an AI chatbot that guides quality/manufacturing engineers through
structured Root Cause Analysis (5 Whys and Fishbone/Ishikawa methodology),
then auto-generates a downloadable PDF report with findings and suggested
corrective actions. Designed the system prompt to enforce real RCA
discipline — rejecting vague answers like "human error" and pushing for
specific, actionable causes — rather than just wrapping an LLM API.
**Stack:** Python, FastAPI, OpenAI API, Streamlit, ReportLab.

Resume bullet version:
> Designed and built an AI-powered Root Cause Analysis assistant (FastAPI +
> LLM + Streamlit) that facilitates 5 Whys and Fishbone analyses through
> prompt engineering enforcing methodology discipline, and auto-generates
> structured PDF CAPA reports.

---

## Medium version (portfolio site project card)

### RCA Assistant
*An AI chatbot that thinks like a quality engineer, not a search engine.*

Most AI chatbot demos are thin wrappers that just answer questions. This
project instead solves a harder, more useful problem: coaching someone
*through* a real root cause analysis, the way a Six Sigma black belt would
in a review meeting.

**The problem it solves:** Engineers often stop their RCA at the first
plausible-sounding cause ("operator error," "machine broke") instead of
digging to a controllable root cause. This assistant won't let that happen
— it's prompted to reject vague answers and keep asking "why" (or working
through the 6M Fishbone categories) until it reaches something specific and
actionable.

**How it works:**
- User picks 5 Whys (linear problems) or Fishbone (multi-factor problems)
- The assistant conducts a structured, one-question-at-a-time interview
- Once a root cause is reached, a second LLM call converts the free-form
  conversation into a strict JSON schema
- That JSON is rendered into a clean, professional PDF report — problem
  statement, cause chain or 6M table, root cause, and suggested corrective
  actions (CAPA-style)

**Key engineering decisions:**
- *Prompting over fine-tuning* — faster iteration, zero training cost, and
  the "coaching" behavior is really a set of methodology rules, which
  prompts express well
- *Separated concerns* — conversational logic, structured data extraction,
  and PDF rendering are three distinct components, mirroring how a real
  production system would be architected
- *Strict output schemas* for the summary-extraction step, so the PDF
  generator never has to guess at unstructured text

**Stack:** FastAPI · OpenAI API (gpt-4o-mini) · Streamlit · ReportLab

[GitHub repo] · [Demo video/screenshot]

---

## Long version (case study / blog-style write-up)

### Building an AI Coach for Root Cause Analysis

**Background**
As an Industrial Engineering MSc student with a quality engineering
background (including an internship at KONE), I wanted a portfolio project
that showed applied AI skills *and* real domain expertise — not just
another "I called the OpenAI API" demo.

**The idea**
Root Cause Analysis (5 Whys, Fishbone/Ishikawa) is one of the most common
tools in quality engineering, but it's easy to do badly — teams often stop
at the first convenient-sounding answer instead of digging to a true,
controllable root cause. I wanted to build a tool that acts as a
disciplined facilitator: an AI that won't let the user off the hook with a
vague answer.

**Design challenge #1: Making the LLM "coach" instead of "answer"**
The interesting problem here wasn't API plumbing — it was prompt design.
The system prompt explicitly instructs the model to:
- Ask exactly one question at a time
- Detect vague or unaccountable answers (e.g. "human error") and push back
- Only conclude once a cause is specific and controllable
- Know when to stop (typically 3-6 whys, or after all 6M categories for
  Fishbone)

This turned out to matter a lot in testing — without those constraints,
the model happily accepted the first answer and called it a "root cause,"
which defeats the whole purpose of the exercise.

**Design challenge #2: Turning a conversation into a structured report**
Once the conversation is done, I needed clean, structured data (not more
prose) to generate a professional PDF. Rather than trying to parse the
model's chat responses directly, I added a second, separate LLM call whose
only job is to read the full conversation and output strict JSON matching
a fixed schema (problem statement, cause chain, 6M findings, root cause,
corrective actions). This separation — conversation vs. extraction vs.
presentation — mirrors how a real production system would be built, and
made the PDF generation code much simpler and more reliable.

**Architecture**
```
Streamlit (chat UI)
     │
     ▼
FastAPI backend ──► OpenAI API (gpt-4o-mini)
     │                  - system prompt enforces RCA discipline
     │                  - separate call extracts structured summary
     ▼
ReportLab PDF generator ──► downloadable report
```

**What I'd build next (v2)**
- Auto-generate an actual Fishbone diagram image instead of a table
- Store past analyses in a database so users can revisit them
- Add FMEA-style severity/priority scoring
- Deploy publicly (Render/Railway + Streamlit Cloud) for a live demo link

**Tech stack:** Python, FastAPI, OpenAI API, Streamlit, ReportLab

[GitHub repo] · [Live demo, if deployed]

---

## Tips for using this

- Swap in a real example from your KONE experience or coursework (with any
  sensitive details removed/anonymized) as your demo screenshot — that
  makes the project feel real rather than generic.
- If you deploy it publicly, add the live link at the top of your GitHub
  README — recruiters are far more likely to click a live demo than read code.
- In interviews, lead with the prompting/architecture decisions above
  (methodology enforcement + separated extraction step) — that shows
  engineering judgment, not just "I used an API."
