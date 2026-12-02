"""ResolveAI Phase 5 - refreshed Streamlit interface.

This file replaces the project's root app.py. It keeps the existing
LangGraph workflow and SQLite persistence functions unchanged.
"""

import os
import html
import streamlit as st
from dotenv import load_dotenv

from src.agents import (
    analyze_customer_query,
    regenerate_agent_content,
    regenerate_resolution_plan,
)
from src.database import (
    init_db,
    save_case,
    recent_cases,
    update_agent_content,
    update_preferred_response,
    update_resolution_plan,
    set_case_approval,
    get_case,
)

load_dotenv(override=True)
# Streamlit Cloud stores credentials in st.secrets. The existing agent backend
# reads environment variables, so bridge secrets into the environment at startup.
try:
    if not (os.getenv("GOOGLE_API_KEY", "").strip() or os.getenv("GEMINI_API_KEY", "").strip()):
        cloud_key = str(st.secrets.get("GOOGLE_API_KEY", "") or st.secrets.get("GEMINI_API_KEY", "")).strip()
        if cloud_key:
            os.environ["GOOGLE_API_KEY"] = cloud_key
    cloud_model = str(st.secrets.get("GEMINI_MODEL", "")).strip()
    if cloud_model:
        os.environ["GEMINI_MODEL"] = cloud_model
except Exception:
    # A secrets.toml file is optional for local .env development.
    pass

st.set_page_config(
    page_title="ResolveAI | Agentic Support",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

# ---------- Visual system: warm ivory, charcoal, emerald and coral ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root {
      --page: #f5f3ed;
      --surface: #fffefa;
      --surface-alt: #f0eee6;
      --ink: #202923;
      --muted: #6c756e;
      --line: #e2e2d8;
      --green: #176b4b;
      --green-dark: #104d38;
      --green-soft: #e5f1e9;
      --coral: #e27d62;
      --coral-soft: #fff0e9;
      --gold: #c69a42;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: var(--page); color: var(--ink); }
    .block-container { max-width: 1500px; padding-top: 1.25rem; padding-bottom: 3rem; }
    [data-testid="stHeader"] { background: transparent; }
    h1,h2,h3,h4 { font-family: 'Manrope', sans-serif !important; color: var(--ink) !important; letter-spacing: -0.5px; }
    p, li, label { color: #38443c; }
    [data-testid="stSidebar"] { background: #202923; border-right: 0; }
    [data-testid="stSidebar"] * { color: #f4f4ed; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #c2cdc4; }
    [data-testid="stSidebar"] hr { border-color: #3b4840 !important; }
    .brand-lockup { display:flex; align-items:center; gap:11px; padding: 8px 0 16px; }
    .brand-mark { width:38px; height:38px; border-radius:12px; display:flex; align-items:center; justify-content:center; background:#d9f0df; color:#155d40; font-family:Manrope,sans-serif; font-weight:800; font-size:20px; }
    .brand-name { font-family:Manrope,sans-serif; font-size:20px; font-weight:800; line-height:1.1; color:#fffefa; }
    .brand-sub { font-size:11px; color:#aebbb1; margin-top:4px; letter-spacing:.4px; }
    .eyebrow { font-size:10px; font-weight:800; letter-spacing:1.5px; text-transform:uppercase; color:var(--green); margin-bottom:8px; }
    .hero { background:linear-gradient(115deg,#20352a 0%,#294b38 58%,#176b4b 100%); border-radius:24px; padding:28px 32px; margin-bottom:22px; color:#fffefa; position:relative; overflow:hidden; }
    .hero:after { content:''; position:absolute; width:240px; height:240px; right:-70px; top:-100px; border-radius:50%; border:1px solid #ffffff24; box-shadow:0 0 0 28px #ffffff08,0 0 0 56px #ffffff05; }
    .hero .hero-eyebrow { font-size:10px; letter-spacing:1.6px; font-weight:800; color:#bce4c7; text-transform:uppercase; }
    .hero h1 { color:#fffefa !important; font-size:38px; margin:7px 0 8px; letter-spacing:-1.4px; }
    .hero p { color:#d9e8dc; max-width:760px; font-size:14px; line-height:1.7; margin:0; }
    .hero-pills { display:flex; flex-wrap:wrap; gap:8px; margin-top:17px; }
    .hero-pill { display:inline-block; border:1px solid #ffffff35; background:#ffffff12; color:#f3fff5; border-radius:30px; padding:6px 11px; font-size:11px; font-weight:600; }
    .section-head { display:flex; justify-content:space-between; align-items:flex-end; gap:14px; margin:22px 0 12px; }
    .section-title { font-family:Manrope,sans-serif; font-size:21px; font-weight:800; color:var(--ink); letter-spacing:-.6px; }
    .section-note { font-size:12px; color:var(--muted); margin-top:4px; }
    .surface-card { background:var(--surface); border:1px solid var(--line); border-radius:18px; padding:18px 20px; box-shadow:0 6px 22px #29382d07; }
    .soft-card { background:var(--surface-alt); border:1px solid var(--line); border-radius:15px; padding:15px 17px; }
    .metric-card { background:var(--surface); border:1px solid var(--line); border-radius:15px; padding:15px 16px; min-height:91px; }
    .metric-label { color:var(--muted); font-size:10px; font-weight:800; letter-spacing:1px; text-transform:uppercase; margin-bottom:7px; }
    .metric-value { color:var(--ink); font-family:Manrope,sans-serif; font-size:19px; font-weight:800; overflow-wrap:anywhere; }
    .status-chip { display:inline-block; border-radius:30px; padding:5px 10px; font-size:10px; font-weight:800; letter-spacing:.5px; text-transform:uppercase; background:var(--green-soft); color:var(--green-dark); }
    .status-pending { background:#fff4d9; color:#765a19; }
    .status-rejected { background:var(--coral-soft); color:#9c4a32; }
    .response-card { background:#fffefa; border:1px solid #cddfd2; border-left:4px solid var(--green); border-radius:16px; padding:20px 22px; margin:10px 0 16px; box-shadow:0 6px 24px #183d2708; }
    .response-label { color:var(--green); font-size:10px; font-weight:800; letter-spacing:1.3px; margin-bottom:11px; text-transform:uppercase; }
    .response-text { color:#26352b; font-size:14px; line-height:1.85; white-space:pre-wrap; overflow-wrap:anywhere; }
    .plan-step { display:flex; gap:12px; align-items:flex-start; background:var(--surface); border:1px solid var(--line); border-radius:13px; padding:13px 15px; margin:8px 0; }
    .step-index { flex:0 0 27px; height:27px; border-radius:9px; background:var(--green-soft); color:var(--green); display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:800; }
    .step-text { padding-top:3px; color:#344138; font-size:13px; line-height:1.6; }
    .small-muted { color:var(--muted); font-size:12px; line-height:1.6; }
    [data-testid="stTabs"] { margin-top:18px; }
    [data-testid="stTabs"] button { color:#69736b !important; font-weight:700; font-size:13px; }
    [data-testid="stTabs"] button[aria-selected="true"] { color:var(--green) !important; border-bottom-color:var(--green) !important; }
    [data-testid="stTabs"] [data-baseweb="tab-list"] { gap:12px; border-bottom:1px solid var(--line); }
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"]>div, .stNumberInput input { background:#fffefa !important; border:1px solid #d9ddd4 !important; border-radius:11px !important; color:#202923 !important; }
    .stTextInput input:focus, .stTextArea textarea:focus { border-color:var(--green) !important; box-shadow:0 0 0 1px var(--green) !important; }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder { color:#9aa39a !important; }
    .stButton button, .stFormSubmitButton button { border-radius:11px !important; min-height:42px; font-weight:700 !important; border:1px solid #d9ddd4 !important; background:#fffefa !important; color:#2c3a30 !important; transition:all .15s ease; }
    .stButton button:hover, .stFormSubmitButton button:hover { border-color:var(--green) !important; color:var(--green) !important; background:#f4faf5 !important; }
    .stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] { background:var(--green) !important; color:#fffefa !important; border:1px solid var(--green) !important; box-shadow:0 5px 14px #176b4b22; }
    .stButton button[kind="primary"]:hover, .stFormSubmitButton button[kind="primary"]:hover { background:var(--green-dark) !important; color:white !important; }
    [data-testid="stExpander"] { background:var(--surface); border:1px solid var(--line); border-radius:13px; }
    [data-testid="stAlert"] { border-radius:13px; }
    [data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:13px 15px; }
    [data-testid="stMetric"] label { color:var(--muted) !important; }
    [data-testid="stMetric"] [data-testid="stMetricValue"] { color:var(--ink) !important; }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:13px; overflow:hidden; }
    hr { border-color:var(--line) !important; }
    footer { visibility:hidden; }
    @media (max-width: 760px) { .hero { padding:23px 21px; border-radius:18px; } .hero h1 { font-size:31px; } .block-container { padding-left:1rem; padding-right:1rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Helpers ----------
def esc(value, default="Not provided"):
    if value is None or str(value).strip() == "":
        return default
    return html.escape(str(value))


def configured_api_key():
    key = os.getenv("GOOGLE_API_KEY", "").strip() or os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        return key
    try:
        return str(st.secrets.get("GOOGLE_API_KEY", "") or st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        # Local .env setup is valid; Streamlit Cloud secrets are optional.
        return ""


def friendly_error(exc):
    message = str(exc)
    lower = message.lower()
    if any(x in lower for x in ("api key", "unauthorized", "401", "403")):
        return f"Gemini API key issue. Check GOOGLE_API_KEY or GEMINI_API_KEY in Streamlit secrets/.env. Details: {message}"
    if any(x in lower for x in ("quota", "429", "rate limit")):
        return f"Gemini quota/rate limit reached. Check API quota and try again later. Details: {message}"
    if "timeout" in lower or "timed out" in lower:
        return f"AI request timed out. Check connection and try again. Details: {message}"
    return f"Workflow error: {message}"


def metric_card(label, value):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{esc(label)}</div>'
        f'<div class="metric-value">{esc(value, "—")}</div></div>',
        unsafe_allow_html=True,
    )


def render_steps(values):
    if not values:
        st.caption("The planner did not return ordered steps.")
        return
    for index, value in enumerate(values, start=1):
        st.markdown(
            f'<div class="plan-step"><div class="step-index">{index:02d}</div>'
            f'<div class="step-text">{esc(value)}</div></div>',
            unsafe_allow_html=True,
        )


def render_bullets(values, empty="Nothing listed."):
    if not values:
        st.caption(empty)
        return
    for value in values:
        st.markdown(f"- {esc(value)}")


def response_card(text, label="AI DRAFT · REVIEW BEFORE SENDING"):
    st.markdown(
        f'<div class="response-card"><div class="response-label">{esc(label)}</div>'
        f'<div class="response-text">{esc(text, "No response available.")}</div></div>',
        unsafe_allow_html=True,
    )


def reset_active_case():
    keys = [
        "latest_result", "latest_case_id", "latest_customer_id", "latest_query",
        "approval_status", "preferred_response",
    ]
    for key in keys:
        st.session_state.pop(key, None)


def load_case_into_session(saved):
    saved_content = saved.get("agent_content", {}) or {}
    saved_route = saved.get("route", "investigation")
    route_reasons = {
        "knowledge": "Knowledge Agent selected for general policy or FAQ guidance.",
        "investigation": "Investigation Agent selected because authorized checks are needed.",
        "human": "Human Handoff Agent selected because a person or human review is required.",
    }
    st.session_state["latest_result"] = {
        "triage": saved.get("triage", {}) or {},
        "route": saved_route,
        "route_reason": route_reasons.get(saved_route, "Saved case route."),
        "plan": saved.get("plan", {}) or {},
        "agent_content": saved_content,
        "decision_trace": saved_content.get("decision_trace", []),
    }
    st.session_state["latest_case_id"] = saved["id"]
    st.session_state["latest_customer_id"] = saved["customer_id"]
    st.session_state["latest_query"] = saved["query"]
    st.session_state["approval_status"] = saved.get("approval_status", "pending")
    st.session_state["preferred_response"] = saved.get("preferred_response") or ""


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        "<div class='brand-lockup'><div class='brand-mark'>R</div><div>"
        "<div class='brand-name'>ResolveAI</div><div class='brand-sub'>AGENTIC SUPPORT WORKSPACE</div>"
        "</div></div>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown("#### Workspace")
    st.caption("Phase 5 · Multi-agent support workflow")

    api_key = configured_api_key()
    if api_key and api_key not in {"your_gemini_api_key_here", "your_google_api_key_here"}:
        st.success("Gemini configuration detected")
    else:
        st.warning("Gemini API key not detected")

    st.markdown("#### Agent flow")
    st.markdown("1. Triage & intent\n2. Supervisor routing\n3. Resolution plan\n4. Specialist response\n5. Quality review\n6. Conditional refinement")
    st.caption("Human approval is recorded locally. No external messages, refunds, or account changes are executed.")
    st.divider()
    if st.button("＋ New case / reset workspace", use_container_width=True):
        reset_active_case()
        st.rerun()


# ---------- Main header ----------
st.markdown(
    """
    <div class="hero">
      <div class="hero-eyebrow">Customer experience intelligence · Phase 5</div>
      <h1>ResolveAI</h1>
      <p>Turn customer issues into structured resolution plans and quality-reviewed responses. Keep the operator in control before any real-world action.</p>
      <div class="hero-pills"><span class="hero-pill">LangGraph orchestration</span><span class="hero-pill">Quality review loop</span><span class="hero-pill">Human approval gate</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="eyebrow">01 / Start a support case</div>', unsafe_allow_html=True)
st.markdown('<div class="section-title">What does the customer need help with?</div>', unsafe_allow_html=True)
st.markdown('<div class="section-note">Provide the customer message. The agent team will classify, plan, draft and review it.</div>', unsafe_allow_html=True)

with st.form("support_case_form", clear_on_submit=False):
    with st.container(border=True):
        c1, c2 = st.columns([1, 2], gap="large")
        with c1:
            customer_id = st.text_input("Customer reference", placeholder="e.g. CUST-1042", max_chars=80)
        with c2:
            st.info("Demo mode: no live order, billing, CRM or messaging connection. Any real record must be checked by an authorized operator.")
        query = st.text_area(
            "Customer message",
            height=115,
            max_chars=5000,
            placeholder="Example: My laptop arrived damaged. I would like to know the replacement process.",
        )
        submitted = st.form_submit_button("Run support workflow  →", type="primary", use_container_width=True)

if submitted:
    customer_id = customer_id.strip()
    query = query.strip()
    if not customer_id:
        st.error("Please enter a customer reference.")
    elif not query:
        st.error("Please enter the customer's message.")
    else:
        try:
            with st.spinner("ResolveAI is triaging, planning, drafting and quality-checking…"):
                result = analyze_customer_query(customer_id, query)
                if not isinstance(result, dict) or "triage" not in result or "route" not in result:
                    raise ValueError("Agent workflow returned an incomplete result. Check src/agents.py and schemas.")
                case_id = save_case(
                    customer_id,
                    query,
                    result["triage"],
                    result["route"],
                    result.get("agent_content"),
                    result.get("plan"),
                )
            st.session_state["latest_result"] = result
            st.session_state["latest_case_id"] = case_id
            st.session_state["latest_customer_id"] = customer_id
            st.session_state["latest_query"] = query
            st.session_state["approval_status"] = "pending"
            st.session_state["preferred_response"] = ""
            st.success(f"Case #{case_id} completed and saved to history.")
        except Exception as exc:
            st.error(friendly_error(exc))


# ---------- Active case workspace ----------
result = st.session_state.get("latest_result")
if result:
    case_id = st.session_state.get("latest_case_id", "—")
    triage = result.get("triage", {}) or {}
    content = result.get("agent_content", {}) or {}
    plan = result.get("plan", {}) or {}
    approval_status = st.session_state.get("approval_status", "pending")

    st.markdown('<div class="section-head"><div><div class="eyebrow">02 / Active case</div><div class="section-title">Case overview</div></div><span class="status-chip">Case #{}</span></div>'.format(esc(case_id)), unsafe_allow_html=True)

    metric_cols = st.columns(5, gap="small")
    metric_data = [
        ("Intent", triage.get("intent", "—")),
        ("Urgency", str(triage.get("urgency", "—")).title()),
        ("Assigned route", str(result.get("route", "—")).title()),
        ("Quality score", f'{content.get("quality_score", "—")}/10'),
        ("Review status", approval_status.title()),
    ]
    for col, (label, value) in zip(metric_cols, metric_data):
        with col:
            metric_card(label, value)

    plan_tab, response_tab, approval_tab, history_tab = st.tabs([
        "▦  Resolution plan",
        "✎  Response studio",
        "✓  Human approval",
        "▤  Case history",
    ])

    # Resolution plan tab
    with plan_tab:
        summary_col, route_col = st.columns([1.2, 1], gap="large")
        with summary_col:
            st.markdown("#### Customer issue")
            st.markdown(f'<div class="surface-card">{esc(triage.get("summary"), "No summary returned.")}</div>', unsafe_allow_html=True)
        with route_col:
            st.markdown("#### Supervisor decision")
            st.markdown(f'<div class="surface-card">{esc(result.get("route_reason"), "No routing rationale returned.")}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-head"><div><div class="eyebrow">Planner output</div><div class="section-title">Resolution objective</div></div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="surface-card">{esc(plan.get("objective"), "Planner objective not available.")}</div>', unsafe_allow_html=True)
        st.markdown("#### Recommended operator steps")
        render_steps(plan.get("steps", []))

        checks_col, escalation_col = st.columns(2, gap="large")
        with checks_col:
            st.markdown("#### Required checks")
            render_bullets(plan.get("required_checks", []), "No required checks listed.")
        with escalation_col:
            st.markdown("#### Escalation trigger")
            st.markdown(f'<div class="soft-card">{esc(plan.get("escalation_trigger"), "Not specified")}</div>', unsafe_allow_html=True)

        st.info("Human approval is required before any real-world action. This application does not execute external actions.")

        with st.expander("Planner approach / suggested reply strategy"):
            st.write(plan.get("customer_reply_approach", "Not provided."))
        with st.expander("Triage details and agent decision trace"):
            st.json(triage)
            render_bullets(content.get("decision_trace", result.get("decision_trace", [])), "No decision trace returned.")
        with st.expander("Quality reviewer findings and refinement"):
            st.metric("Quality score", f'{content.get("quality_score", "—")}/10')
            render_bullets(content.get("quality_review", []), "No reviewer findings returned.")
            render_bullets(content.get("quality_improvements", []), "No improvement instructions returned.")
            st.caption(f"Refinement applied: {'Yes' if content.get('refined') else 'No'} · Revision count: {content.get('revision_count', 0)}")

        st.markdown("#### Update a specific part")
        regen1, regen2, regen3 = st.columns(3, gap="medium")
        with regen1:
            if st.button("Regenerate plan", key=f"plan_{case_id}", use_container_width=True):
                try:
                    with st.spinner("Building a revised plan…"):
                        fresh_plan = regenerate_resolution_plan(st.session_state["latest_customer_id"], st.session_state["latest_query"], triage, result["route"])
                    result["plan"] = fresh_plan
                    st.session_state["latest_result"] = result
                    update_resolution_plan(int(case_id), fresh_plan)
                    st.session_state["approval_status"] = "pending"
                    set_case_approval(int(case_id), "pending")
                    st.rerun()
                except Exception as exc:
                    st.error(friendly_error(exc))
        with regen2:
            if st.button("Regenerate response", key=f"response_{case_id}", use_container_width=True):
                try:
                    with st.spinner("Regenerating response and review…"):
                        fresh_content = regenerate_agent_content(st.session_state["latest_customer_id"], st.session_state["latest_query"], triage, result["route"], plan)
                    result["agent_content"] = fresh_content
                    st.session_state["latest_result"] = result
                    update_agent_content(int(case_id), fresh_content, plan=plan)
                    st.session_state["approval_status"] = "pending"
                    st.session_state["preferred_response"] = ""
                    set_case_approval(int(case_id), "pending")
                    st.rerun()
                except Exception as exc:
                    st.error(friendly_error(exc))
        with regen3:
            if st.button("Rerun entire case", key=f"full_{case_id}", type="primary", use_container_width=True):
                try:
                    with st.spinner("Rerunning all agents…"):
                        fresh_result = analyze_customer_query(st.session_state["latest_customer_id"], st.session_state["latest_query"])
                        new_id = save_case(st.session_state["latest_customer_id"], st.session_state["latest_query"], fresh_result["triage"], fresh_result["route"], fresh_result.get("agent_content"), fresh_result.get("plan"))
                    st.session_state["latest_result"] = fresh_result
                    st.session_state["latest_case_id"] = new_id
                    st.session_state["approval_status"] = "pending"
                    st.session_state["preferred_response"] = ""
                    st.rerun()
                except Exception as exc:
                    st.error(friendly_error(exc))

    # Response studio tab
    with response_tab:
        variations = content.get("response_variations", []) or []
        st.markdown('<div class="eyebrow">Customer-facing draft</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Response studio</div>', unsafe_allow_html=True)
        st.caption("Choose a draft, edit it, then save your preferred version before approval.")
        if variations:
            options = [f'{i + 1} · {v.get("label", "Draft")}' for i, v in enumerate(variations)]
            selected_label = st.radio("Draft options", options, horizontal=True, key=f"draft_choice_{case_id}")
            selected_index = options.index(selected_label)
            selected_text = variations[selected_index].get("text", "")
            editor_key = f"response_editor_{case_id}_{selected_index}"
            if editor_key not in st.session_state:
                saved_preferred = st.session_state.get("preferred_response", "")
                st.session_state[editor_key] = (saved_preferred if selected_index == 0 and saved_preferred else selected_text)
            edited_response = st.text_area("Edit customer response", key=editor_key, height=180, max_chars=6000)
            response_card(edited_response)
            save_col, regen_col = st.columns(2, gap="large")
            with save_col:
                if st.button("Save preferred response", key=f"save_preferred_{case_id}", type="primary", use_container_width=True):
                    try:
                        update_preferred_response(int(case_id), edited_response)
                        st.session_state["preferred_response"] = edited_response
                        st.success("Preferred response saved to this case.")
                    except Exception as exc:
                        st.error(friendly_error(exc))
            with regen_col:
                if st.button("Generate new drafts + review", key=f"regen_drafts_{case_id}", use_container_width=True):
                    try:
                        with st.spinner("Creating new drafts and running quality review…"):
                            fresh_content = regenerate_agent_content(st.session_state["latest_customer_id"], st.session_state["latest_query"], triage, result["route"], plan)
                        result["agent_content"] = fresh_content
                        st.session_state["latest_result"] = result
                        update_agent_content(int(case_id), fresh_content, plan=plan)
                        st.session_state["approval_status"] = "pending"
                        st.session_state["preferred_response"] = ""
                        st.session_state.pop(editor_key, None)
                        set_case_approval(int(case_id), "pending")
                        st.rerun()
                    except Exception as exc:
                        st.error(friendly_error(exc))
        else:
            st.warning("No response drafts were returned. Try regenerating the response or review src/agents.py.")

        st.markdown("#### Supporting details")
        details1, details2 = st.columns(2, gap="large")
        with details1:
            st.markdown("##### Operator actions")
            render_bullets(content.get("recommended_actions", []), "No operator actions listed.")
            st.markdown("##### Missing information")
            render_bullets(content.get("missing_information", []), "No missing information listed.")
        with details2:
            st.markdown("##### Internal handoff")
            st.markdown(f'<div class="soft-card">{esc(content.get("handoff_summary"), "No handoff summary returned.")}</div>', unsafe_allow_html=True)
            if content.get("confidence_note"):
                st.caption(content.get("confidence_note"))

    # Human approval tab
    with approval_tab:
        st.markdown('<div class="eyebrow">Human-in-the-loop control</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Review before external action</div>', unsafe_allow_html=True)
        st.warning("Approval only records your decision in the local case database. It does not send a message, issue a refund, or change an account.")
        variations = content.get("response_variations", []) or []
        approval_text = st.session_state.get("preferred_response", "")
        if variations:
            draft_options = [f'{i + 1} · {v.get("label", "Draft")}' for i, v in enumerate(variations)]
            chosen_label = st.session_state.get(f"draft_choice_{case_id}", draft_options[0])
            chosen_index = draft_options.index(chosen_label) if chosen_label in draft_options else 0
            live_editor_key = f"response_editor_{case_id}_{chosen_index}"
            if live_editor_key in st.session_state:
                approval_text = st.session_state[live_editor_key]
            elif not approval_text:
                approval_text = variations[chosen_index].get("text", "")
        response_card(approval_text, "Response pending operator approval")
        if approval_text:
            approve_col, reject_col = st.columns(2, gap="large")
            with approve_col:
                if st.button("Approve response", key=f"approve_{case_id}", type="primary", use_container_width=True):
                    try:
                        set_case_approval(int(case_id), "approved", approval_text)
                        update_preferred_response(int(case_id), approval_text)
                        st.session_state["preferred_response"] = approval_text
                        st.session_state["approval_status"] = "approved"
                        st.success("Approved locally. No external action was performed.")
                        st.rerun()
                    except Exception as exc:
                        st.error(friendly_error(exc))
            with reject_col:
                if st.button("Request changes", key=f"reject_{case_id}", use_container_width=True):
                    try:
                        set_case_approval(int(case_id), "rejected")
                        st.session_state["approval_status"] = "rejected"
                        st.warning("Marked as needing changes. No external action was performed.")
                        st.rerun()
                    except Exception as exc:
                        st.error(friendly_error(exc))
        else:
            st.info("Generate a response first, then review it here.")
        st.caption("The human approval gate is a safety control in this demo. External execution is intentionally not connected.")

    # Case history tab
    with history_tab:
        st.markdown('<div class="eyebrow">SQLite case records</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Recent support cases</div>', unsafe_allow_html=True)
        try:
            cases = recent_cases()
            if cases:
                st.dataframe(cases, use_container_width=True, hide_index=True)
                case_options = {
                    f"Case #{row['id']} · {row['customer_id']} · {str(row['query'])[:58]}": int(row["id"])
                    for row in cases
                }
                selected_case = st.selectbox("Choose a saved case", list(case_options.keys()), key="history_case_select")
                if st.button("Open selected case", key="load_saved_case", use_container_width=True):
                    saved = get_case(case_options[selected_case])
                    if saved:
                        load_case_into_session(saved)
                        st.rerun()
            else:
                st.markdown('<div class="surface-card">No saved cases yet. Run a support workflow to create your first case.</div>', unsafe_allow_html=True)
        except Exception as exc:
            st.error(friendly_error(exc))

else:
    st.markdown('<div class="section-head"><div><div class="eyebrow">Workspace guide</div><div class="section-title">Your support workflow, in one place</div></div></div>', unsafe_allow_html=True)
    guide1, guide2, guide3 = st.columns(3, gap="medium")
    with guide1:
        st.markdown('<div class="surface-card"><div class="eyebrow">01 / Understand</div><h4>Triage & route</h4><p class="small-muted">Classify customer intent, urgency and the right specialist route.</p></div>', unsafe_allow_html=True)
    with guide2:
        st.markdown('<div class="surface-card"><div class="eyebrow">02 / Resolve</div><h4>Plan & draft</h4><p class="small-muted">Create an operator plan and generate three response options.</p></div>', unsafe_allow_html=True)
    with guide3:
        st.markdown('<div class="surface-card"><div class="eyebrow">03 / Safeguard</div><h4>Review & approve</h4><p class="small-muted">Quality review can refine once; a human reviews before external action.</p></div>', unsafe_allow_html=True)

st.markdown('<div style="text-align:center;color:#7d877e;font-size:11px;padding:30px 0 10px">ResolveAI · Agentic Customer Support · Phase 5</div>', unsafe_allow_html=True)
