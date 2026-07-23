# RCA Assistant — AI-Powered Root Cause Analysis Coach

An AI chatbot that guides quality/manufacturing engineers through structured
Root Cause Analysis using **5 Whys** or **Fishbone (Ishikawa) 6M analysis**,
then generates a downloadable PDF report with the findings and suggested
corrective actions (CAPA-style).

Built as a portfolio project to demonstrate applied LLM engineering for
industrial engineering / quality use cases — not just a generic chatbot,
but a domain-specific coaching tool.

## Why this project

Most "I built a chatbot" portfolio projects are thin wrappers around an API.
This one instead focuses on the harder, more interesting problem:
**prompt-engineering an LLM to act as a disciplined RCA facilitator** —
pushing back on vague answers, following a real methodology (5 Whys /
Fishbone 6M), and only concluding once a specific, actionable root cause is
reached — then converting the free-form conversation into a structured,
professional report.

## Architecture

```
Streamlit (chat UI)
        │
        ▼
FastAPI backend  ──►  OpenAI API (gpt-4o-mini)
        │                 - system prompt enforces RCA discipline
        │                 - tracks conversation state
        ▼
reportlab PDF generator ──► exports/RCA_Report_<timestamp>.pdf
```

- **backend/rca_engine.py** — system prompts + LLM calls for both RCA methods,
  plus the logic that extracts a structured JSON summary from the conversation
- **backend/main.py** — FastAPI app exposing `/chat` and `/generate-report`
- **backend/report_generator.py** — builds a clean PDF report using reportlab
- **frontend/app.py** — Streamlit chat interface

## Setup

1. Clone the repo and move into it:
   ```bash
   cd rca-assistant
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Set your OpenAI API key:
   ```bash
   cd backend
   cp .env.example .env
   ```
   Then open `backend/.env` and paste in your real API key:
   ```
   OPENAI_API_KEY=sk-...your-real-key...
   ```
   `.env` is already excluded via `.gitignore`, so your key never gets committed to GitHub.

4. Start the backend (from the `backend/` folder):
   ```bash
   cd backend
   uvicorn main:app --reload --port 8000
   ```

5. In a separate terminal, start the frontend (from the `frontend/` folder):
   ```bash
   cd frontend
   streamlit run app.py
   ```

6. Open the Streamlit URL shown in the terminal (usually `http://localhost:8501`).

## Using it

1. Choose **5 Whys** (for a single, fairly linear defect) or **Fishbone**
   (for complex, multi-factor problems).
2. Describe the problem when prompted.
3. Answer the assistant's follow-up questions — it will push back if your
   answer is vague (e.g. "human error") and ask you to be specific.
4. Once the assistant states it has reached the root cause, click
   **Generate PDF report** to get a structured, downloadable summary.

## Example use case

> Problem: "Batch of 500 units failed dimensional inspection on the outer housing."

The assistant walks through why (tooling wear? Setup drift? Measurement
error?) until it lands on a specific, controllable root cause — e.g.
"CNC tool wear was not being monitored against a defined replacement
interval" — and suggests corrective actions like introducing a tool-life
tracking system and updating the control plan.

## Possible extensions (v2 ideas)

- Auto-generate an actual Fishbone diagram image (graphviz/matplotlib) in
  the PDF instead of just a table
- Store past analyses in SQLite so users can revisit them
- Add a "severity/priority" scoring step tied to FMEA-style risk assessment
- Deploy the backend on Render/Railway and the frontend on Streamlit Cloud
  for a live demo link

## Tech stack

- **Backend**: FastAPI, Python
- **LLM**: OpenAI API (`gpt-4o-mini`)
- **Frontend**: Streamlit
- **PDF generation**: reportlab

## Notes for portfolio / interviews

The interesting engineering decisions to highlight:
- Why prompting was chosen over fine-tuning (faster iteration, no training
  cost, easy to adjust methodology rules)
- How the system prompt enforces methodology discipline (rejecting vague
  answers, one question at a time, stopping criteria)
- Separation of concerns: conversational logic (LLM) vs. structured data
  extraction (separate LLM call with strict JSON schema) vs. presentation
  (PDF generation) — a realistic production-style architecture
