<div align="center">

# 🧭 ResolveAI

### AGENTIC CUSTOMER SUPPORT INTELLIGENCE

**From customer message to intelligent resolution — powered by specialized AI agents.**

<br/>

<p>
  <img src="https://img.shields.io/badge/BUILT_WITH-PYTHON-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/ORCHESTRATION-LANGGRAPH-176B59?style=flat-square" alt="LangGraph"/>
  <img src="https://img.shields.io/badge/FRAMEWORK-LANGCHAIN-1C3C3C?style=flat-square&logo=langchain&logoColor=white" alt="LangChain"/>
  <img src="https://img.shields.io/badge/LLM-GOOGLE_GEMINI-4285F4?style=flat-square&logo=googlegemini&logoColor=white" alt="Google Gemini"/>
  <img src="https://img.shields.io/badge/INTERFACE-STREAMLIT-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit"/>
</p>

<br/>

<table>
<tr>
<td align="center"><strong>🤖 Multi-Agent AI</strong></td>
<td align="center"><strong>🧠 Intelligent Triage</strong></td>
<td align="center"><strong>📋 Resolution Planning</strong></td>
<td align="center"><strong>👤 Human Approval</strong></td>
</tr>
</table>

<br/>

<a href="https://resolveai-agentic-customer-support-by-saad.streamlit.app/">🚀 Open Live Demo</a>
&nbsp; • &nbsp;
<a href="https://github.com/saadimughal007/Resolveai-agentic-customer-support">View Repository</a>
&nbsp; • &nbsp;
<a href="#-features">Explore Features</a>
&nbsp; • &nbsp;
<a href="#-getting-started">Get Started</a>

</div>

---

## ✨ Overview

ResolveAI is an agentic customer-support application built with **LangGraph, LangChain, Google Gemini, and Streamlit**. It demonstrates how a customer issue can be processed through a coordinated workflow of specialized AI agents rather than a single prompt.

ResolveAI analyzes a customer message, classifies intent and urgency, routes the case to an appropriate specialist, creates a resolution plan, drafts response options, and reviews their quality before presenting them for human approval.

> **Demo safety:** ResolveAI does not connect to live customer accounts, orders, billing, CRM, or messaging systems. It does not send external messages, issue refunds, or make account changes. Approval decisions are recorded locally.

## 🚀 Live Demo

Want to try ResolveAI instead of just reading about it? **[Open the interactive Streamlit app](https://resolveai-agentic-customer-support-by-saad.streamlit.app/)** and explore the customer-support workflow in your browser.

## ✨ Features

<table>
<tr>
<td width="50%" valign="top">

### 🧠 Intelligent Triage
- Customer intent classification
- Urgency and sentiment signals
- Structured triage results

</td>
<td width="50%" valign="top">

### 🤖 Multi-Agent Orchestration
- Supervisor-based routing
- Knowledge, investigation, and human-handoff paths
- Shared workflow state

</td>
</tr>
<tr>
<td valign="top">

### 📋 Resolution Planner
- Clear resolution objective
- Ordered action steps
- Verification checks
- Escalation conditions

</td>
<td valign="top">

### 🔍 Quality Review
- Grounding and clarity checks
- Response quality score
- Specific revision feedback
- One conditional refinement pass

</td>
</tr>
<tr>
<td valign="top">

### 👤 Human-in-the-Loop
- Review generated response drafts
- Approve or reject locally
- Record approval status

</td>
<td valign="top">

### 🗂️ Persistent Case History
- SQLite case storage
- View saved support cases
- Regenerate plan or response content

</td>
</tr>
</table>

## 🧩 Agent Workflow

```mermaid
flowchart TD
    A([Customer Message]) --> B[Triage Agent]
    B --> C[Supervisor Router]
    C --> D[Resolution Planner]
    D --> E{Choose Specialist}
    E -->|FAQ / Policy| F[Knowledge Specialist]
    E -->|Account / Technical Checks| G[Investigation Specialist]
    E -->|Risk / Human Request| H[Human Handoff Specialist]
    F --> I[Quality Reviewer]
    G --> I
    H --> I
    I --> J{Needs Refinement?}
    J -->|Yes - one pass| K[Refinement Agent]
    K --> L[Response Drafts]
    J -->|No| L
    L --> M[Human Approval]
    M --> N[(SQLite Case History)]
```

### Workflow principles

- Agents use structured outputs for predictable handoffs.
- The supervisor selects a specialist route based on triage.
- The planner prepares practical steps and checks.
- The quality reviewer evaluates the response before finalization.
- Refinement is limited to one conditional pass.
- Human approval is a local review state, not an external action.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| User interface | Streamlit |
| Agent orchestration | LangGraph |
| LLM framework | LangChain |
| Model provider | Google Gemini |
| Data validation | Pydantic |
| Case persistence | SQLite |
| Environment configuration | python-dotenv |

## 🚀 Getting Started

### 1. Clone the repository

```powershell
git clone https://github.com/saadimughal007/Resolveai-agentic-customer-support.git
cd Resolveai-agentic-customer-support
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Google Gemini

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and add your Gemini API key:

```env
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Keep `.env` private. Never commit API keys or other secrets.

### 5. Launch ResolveAI

```powershell
streamlit run app.py
```

Streamlit will show a local URL in the terminal, usually:

```text
http://localhost:8501
```

## 💻 How to Use

1. Enter a customer ID and the customer's message.
2. Run the AI support workflow.
3. Review the triage result and selected specialist.
4. Inspect the resolution plan and response drafts.
5. Regenerate the plan or response content if needed.
6. Approve or reject the draft; the decision is saved locally.
7. Revisit saved cases through case history.

## 📁 Project Structure

```text
resolveai-agentic-customer-support/
├── app.py                  # Streamlit application
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variable template
├── README.md
├── src/
│   ├── __init__.py
│   ├── agents.py           # LangGraph agents and workflow
│   ├── database.py         # SQLite persistence
│   └── schemas.py          # Pydantic output schemas
└── tests/
    └── test_phase5.py      # Phase 5 workflow tests
```

## 🧪 Testing

Run the tests from the repository root:

```powershell
python -m unittest discover -s tests -v
```

## 🖼️ Screenshots

Add screenshots from your running app to `docs/screenshots/`, then uncomment and update the image section below.

Suggested screenshots:

- `docs/screenshots/dashboard.png` — main dashboard and new case form
- `docs/screenshots/agent-workflow.png` — triage, resolution plan, and agent results
- `docs/screenshots/approval-history.png` — response review and saved case history

<!--
<p align="center">
  <img src="docs/screenshots/dashboard.png" width="92%" alt="ResolveAI dashboard"/>
</p>
-->

## 🔐 Safety & Current Limitations

- No live CRM, order, payment, or customer-account integration.
- No external email, SMS, or chat messages are sent.
- No refunds or account actions are performed.
- Human approval is stored in the local database only.
- AI-generated content should be reviewed before use in a real support environment.

## 🗺️ Roadmap

- [ ] Add real app screenshots and a short demo GIF
- [ ] Connect configurable support policies and knowledge sources
- [ ] Add richer evaluation metrics for agent decisions
- [ ] Add optional integrations with explicit approval and access controls

## 👨‍💻 Author

**Saadi Mughal**  
AI Automation & Agentic AI Developer

- GitHub: [@saadimughal007](https://github.com/saadimughal007)
- Project: [ResolveAI Agentic Customer Support](https://github.com/saadimughal007/Resolveai-agentic-customer-support)

---

<div align="center">

**ResolveAI · Agentic Customer Support · Phase 5**

Built to explore practical multi-agent support workflows with structured reasoning, quality review, and human oversight.

</div>
