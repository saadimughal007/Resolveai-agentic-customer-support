# ResolveAI — Phase 5

Agentic customer-support workflow built with Streamlit, LangGraph, Gemini structured outputs, Pydantic and SQLite.

## Phase 5 improvements
- Fixes stale preferred response: regeneration clears the old preferred draft unless a new one is explicitly supplied.
- Adds `logs/resolveai.log`; customer message contents and API keys are not logged.
- Adds Gemini timeout and retry configuration.
- Shows safe actionable UI errors while keeping technical details in logs.
- Treats customer text as untrusted data in agent prompts to reduce prompt-injection risk.
- Validates customer ID and message length in the workflow service.
- Adds automated tests for DB updates, approval status, review limit and human routing.

## Setup (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Add your Gemini key to `.env`. Never commit `.env`.

## Run
```powershell
streamlit run app.py
```

## Test (no Gemini API calls)
```powershell
python -m unittest discover -s tests -v
```

## Environment
- `GOOGLE_API_KEY` or `GEMINI_API_KEY`
- `GEMINI_MODEL` (default `gemini-2.5-flash`)
- `GEMINI_TIMEOUT_SECONDS` (default `45`)
- `GEMINI_MAX_RETRIES` (default `2`)
- `LOG_LEVEL` (default `INFO`)

## Workflow
```mermaid
flowchart TD
    A[Customer message] --> B[Triage]
    B --> C[Supervisor routing]
    C --> D[Resolution planner]
    D --> E[Specialist draft]
    E --> F[Quality review]
    F -->|Revision needed and count 0| G[One refinement]
    G --> F
    F --> H[Finalize]
    H --> I[Local human approval]
```

## Safety
Local demo only. No live order, billing, CRM or messaging connection. Approval is stored locally; the app does not send messages, issue refunds or change accounts. Authorized staff must verify facts and perform real-world actions.

## Submission checklist
1. Run unit tests.
2. Test a normal support inquiry and an explicit human request.
3. Test plan and response regeneration, draft selection, approval and rejection.
4. Verify log file is created and contains no API key.
5. Capture screenshots and record a short demo.
