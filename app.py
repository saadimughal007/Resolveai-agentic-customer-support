import os
import html
import logging
from pathlib import Path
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
_LOG_DIR = Path(__file__).resolve().parent / "logs"
_LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.FileHandler(_LOG_DIR / "resolveai.log", encoding="utf-8"),
              logging.StreamHandler()],
    force=True,
)
logger = logging.getLogger(__name__)
st.set_page_config(
    page_title="ResolveAI | Phase 5",
    page_icon="",
    layout="wide",
)
init_db()

# Dark slate UI with teal and cyan accents
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg:#0b1220;
  --surface:#111c2e;
  --surface2:#16243a;
  --line:#26364e;
  --text:#e8eef7;
  --muted:#9aacc2;
  --teal:#39d6c5;
  --cyan:#62b8ff;
  --green:#69e0a5;
  --amber:#f4c66a;
  --red:#ff7b86;
}

html, body, [class*="css"] {
  font-family:Inter,system-ui,sans-serif;
}

.stApp {
  background:radial-gradient(
    ellipse at 15% 0%,
    #142b3c 0%,
    #0b1220 42%,
    #0b1220 100%
  );
  color:var(--text);
}

.block-container {
  max-width:1440px;
  padding-top:1.25rem;
  padding-bottom:3rem;
}

[data-testid="stHeader"] {
  background:transparent;
}

[data-testid="stSidebar"] {
  background:#0e1929;
  border-right:1px solid var(--line);
}

[data-testid="stSidebar"] * {
  color:var(--text);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
  color:var(--muted);
}

h1,h2,h3,h4 {
  color:var(--text)!important;
  letter-spacing:-.45px;
}

p,li,label,.stCaption {
  color:#c2d0e1;
}

.hero {
  padding:30px 34px;
  border:1px solid #2a5060;
  border-radius:22px;
  background:linear-gradient(
    115deg,
    #102a3b 0%,
    #12364a 48%,
    #18334e 100%
  );
  margin:0 0 22px;
  box-shadow:0 18px 50px #00000020;
}

.hero h1 {
  color:#f3fbff!important;
  font-size:38px;
  margin:6px 0 8px;
  letter-spacing:-1.5px;
}

.hero p {
  color:#b7d2df;
  font-size:15px;
  max-width:800px;
  line-height:1.65;
  margin-bottom:15px;
}

.hero-label,.kicker {
  color:var(--teal);
  font-size:11px;
  font-weight:800;
  letter-spacing:1.45px;
  text-transform:uppercase;
  margin-bottom:7px;
}

.pill {
  display:inline-block;
  border:1px solid #4c7f8b;
  background:#163c4a;
  color:#bceee8;
  border-radius:30px;
  padding:6px 11px;
  margin:4px 5px 0 0;
  font-size:11px;
  font-weight:600;
}

.panel,.metric,.response,.step-card {
  background:linear-gradient(145deg,#142238,#111c2e);
  border:1px solid var(--line);
  border-radius:16px;
  padding:17px 19px;
  box-shadow:0 8px 24px #00000012;
}

.metric {
  min-height:95px;
  padding:15px 17px;
}

.metric-label {
  font-size:10px;
  color:#8fa6bf;
  font-weight:800;
  letter-spacing:1px;
  margin-bottom:9px;
  text-transform:uppercase;
}

.metric-value {
  font-size:19px;
  font-weight:800;
  overflow-wrap:anywhere;
  color:#edf7ff;
}

.response {
  border-color:#2b5966;
  background:linear-gradient(145deg,#112c3b,#102233);
  margin:8px 0 14px;
}

.response-head {
  font-size:10px;
  font-weight:800;
  color:var(--teal);
  letter-spacing:1.2px;
  margin-bottom:10px;
}

.response-body {
  font-size:14px;
  line-height:1.8;
  white-space:pre-wrap;
  color:#e0edf6;
}

.step-card {
  padding:13px 15px;
  margin:8px 0;
  background:#12243a;
  border-color:#29435e;
}

.step-num {
  display:inline-flex;
  align-items:center;
  justify-content:center;
  width:27px;
  height:27px;
  border-radius:9px;
  background:#174b55;
  color:#6ce4d5;
  font-weight:800;
  font-size:12px;
  margin-right:9px;
}

div[data-testid="stMetric"] {
  background:#142238;
  border:1px solid var(--line);
  border-radius:14px;
  padding:13px 15px;
}

div[data-testid="stMetric"] label {
  color:#8fa6bf!important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  color:#eff8ff!important;
}

[data-testid="stExpander"] {
  background:#111c2e;
  border:1px solid #26364e;
  border-radius:13px;
}

[data-testid="stExpander"] summary {
  color:#dce9f5!important;
}

[data-testid="stTabs"] button {
  color:#9eb4cb!important;
  font-weight:700;
}

[data-testid="stTabs"] button[aria-selected="true"] {
  color:var(--teal)!important;
  border-bottom-color:var(--teal)!important;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"]>div,
.stNumberInput input {
  background:#0e1929!important;
  border:1px solid #30445d!important;
  border-radius:10px!important;
  color:#e8eef7!important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
  border-color:#39d6c5!important;
  box-shadow:0 0 0 1px #39d6c5!important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
  color:#6e829a!important;
}

.stButton button,
.stFormSubmitButton button {
  border-radius:11px!important;
  font-weight:700!important;
  min-height:42px;
  border:1px solid #30445d!important;
  background:#182940!important;
  color:#dceaf7!important;
  transition:all .15s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
  border-color:#39d6c5!important;
  color:#70e5d8!important;
  background:#1a3547!important;
}

.stButton button[kind="primary"],
.stFormSubmitButton button[kind="primary"] {
  background:linear-gradient(100deg,#167f83,#1c9b9d)!important;
  color:#f3ffff!important;
  border:0!important;
  box-shadow:0 7px 20px #0d85852c;
}

.stButton button[kind="primary"]:hover,
.stFormSubmitButton button[kind="primary"]:hover {
  filter:brightness(1.08);
  color:white!important;
}

[data-testid="stAlert"] {
  background:#14263a;
  border:1px solid #30445d;
  border-radius:12px;
  color:#dceaf7;
}

[data-testid="stDataFrame"] {
  border:1px solid var(--line);
  border-radius:12px;
  overflow:hidden;
}

hr {
  border-color:#26364e!important;
}

small,.stCaption {
  color:var(--muted)!important;
}

footer {
  visibility:hidden;
}
</style>
""", unsafe_allow_html=True)


def esc(value, default=""):
    if value is None or str(value).strip() == "":
        return default
    return html.escape(str(value))


def bullet_list(values, empty="No items listed."):
    if not values:
        st.caption(empty)
        return

    for value in values:
        st.markdown(f"- {esc(value)}")


def show_metric(label, value):
    st.markdown(
        f'<div class="metric">'
        f'<div class="metric-label">{esc(label)}</div>'
        f'<div class="metric-value">{esc(value)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def show_steps(values):
    if not values:
        st.caption("No ordered steps returned by the planner.")
        return

    for i, value in enumerate(values, 1):
        st.markdown(
            f'<div class="step-card">'
            f'<span class="step-num">{i:02d}</span>'
            f'{esc(value)}'
            f'</div>',
            unsafe_allow_html=True,
        )


def friendly_error(exc):
    """Safe user-facing message; full technical details are logged."""
    logger.exception("Streamlit workflow action failed")
    message = str(exc).lower()
    if any(x in message for x in ["api key", "unauthorized", "401", "403"]):
        return "Gemini authentication failed. Check GOOGLE_API_KEY or GEMINI_API_KEY in your .env file."
    if any(x in message for x in ["quota", "429", "rate limit"]):
        return "Gemini quota or rate limit reached. Wait, check your quota, then try again."
    if any(x in message for x in ["timeout", "timed out"]):
        return "The AI request timed out. Check your connection and try again."
    if any(x in message for x in ["connection", "network", "dns"]):
        return "Could not connect to Gemini. Check your internet connection and try again."
    return "ResolveAI could not complete this action. Check logs/resolveai.log for technical details."


# Sidebar
with st.sidebar:
    st.markdown("##  ResolveAI")
    st.caption("Agentic Customer Support  Phase 5")

    st.markdown(
        "<div class='kicker'>System status</div>",
        unsafe_allow_html=True,
    )

    api_key = (
        os.getenv("GOOGLE_API_KEY", "").strip()
        or os.getenv("GEMINI_API_KEY", "").strip()
    )

    if api_key and api_key not in {
        "your_gemini_api_key_here",
        "your_google_api_key_here",
    }:
        st.success("Gemini key detected")
    else:
        st.warning("Gemini API key missing")

    st.markdown(
        "<div class='kicker'>Agent pipeline</div>",
        unsafe_allow_html=True,
    )

    st.markdown("""
    1. Triage
    2. Supervisor routing
    3. Resolution planner
    4. Specialist
    5. Quality reviewer
    6. Conditional refinement
    7. Human approval
    """)

    st.caption(
        "No external messages, refunds, or account changes "
        "are executed by this demo."
    )

    if st.button("Clear current workspace", use_container_width=True):
        for key in [
            "latest_result",
            "latest_case_id",
            "latest_customer_id",
            "latest_query",
            "approval_status",
        ]:
            st.session_state.pop(key, None)

        st.rerun()


# Hero
st.markdown("""
<div class="hero">
 <div class="hero-label">CUSTOMER EXPERIENCE INTELLIGENCE</div>
 <h1>ResolveAI</h1>
 <p>
 Turn customer issues into structured resolution plans,
 specialist responses, quality-reviewed drafts and a safe
 human approval workflow.
 </p>
 <span class="pill">LangGraph agents</span>
 <span class="pill">AI resolution planner</span>
 <span class="pill">Quality review</span>
 <span class="pill">Human approval gate</span>
</div>
""", unsafe_allow_html=True)


# New case form
st.markdown(
    '<div class="kicker">01 / Create a case</div>',
    unsafe_allow_html=True,
)

st.subheader("What does the customer need help with?")
st.caption(
    "Enter the customer's message. ResolveAI will analyze it, "
    "plan the next steps, draft a reply and review the result."
)

with st.form("support_case_form", clear_on_submit=False):
    c1, c2 = st.columns([1, 2], gap="large")

    with c1:
        customer_id = st.text_input(
            "Customer ID",
            placeholder="e.g. CUST-1042",
        )

    with c2:
        st.info(
            "Demo mode: no live order, billing, CRM or messaging "
            "connection. Real records must be checked by an "
            "authorized operator."
        )

    query = st.text_area(
        "Customer message",
        height=125,
        placeholder=(
            "My order is delayed and I have already contacted "
            "support. Can you help?"
        ),
    )

    submitted = st.form_submit_button(
        " Run AI support workflow",
        type="primary",
        use_container_width=True,
    )


if submitted:
    customer_id = customer_id.strip()
    query = query.strip()

    if not customer_id:
        st.error("Please enter a customer ID.")

    elif len(customer_id) > 80:
        st.error("Customer ID must be 80 characters or fewer.")

    elif not query:
        st.error("Please enter the customer's message.")

    elif len(query) > 5000:
        st.error("Message must be 5,000 characters or fewer.")

    else:
        try:
            with st.spinner(
                "AI team is triaging  planning  drafting  reviewing"
            ):
                result = analyze_customer_query(customer_id, query)

                if (
                    not isinstance(result, dict)
                    or "triage" not in result
                    or "route" not in result
                ):
                    raise ValueError(
                        "The agent workflow returned an incomplete result. "
                        "Check src/agents.py and its structured output schema."
                    )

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

            st.success("Workflow completed and case saved.")

        except Exception as exc:
            st.error(friendly_error(exc))


# Results
result = st.session_state.get("latest_result")

if result:
    case_id = st.session_state.get("latest_case_id", "")
    triage = result.get("triage", {}) or {}
    content = result.get("agent_content", {}) or {}
    plan = result.get("plan", {}) or {}

    approval_status = st.session_state.get(
        "approval_status",
        "pending",
    )

    st.markdown(
        '<div class="kicker">02 / Case intelligence</div>',
        unsafe_allow_html=True,
    )

    st.subheader(f"Case #{case_id}")

    metrics = st.columns(5, gap="small")

    metric_values = [
        ("Intent", triage.get("intent", "")),
        ("Urgency", str(triage.get("urgency", "")).title()),
        ("Route", str(result.get("route", "")).title()),
        ("Quality", f'{content.get("quality_score", "")}/10'),
        ("Approval", approval_status.title()),
    ]

    for col, (label, value) in zip(metrics, metric_values):
        with col:
            show_metric(label, value)

    overview_tab, response_tab, approval_tab, history_tab = st.tabs([
        " Plan & reasoning",
        " Response studio",
        " Approval",
        " Case history",
    ])

    # Plan and reasoning tab
    with overview_tab:
        left, right = st.columns([1.15, 1], gap="large")

        with left:
            st.markdown("### Issue summary")
            st.markdown(
                f'<div class="panel">'
                f'{esc(triage.get("summary"), "No summary returned.")}'
                f'</div>',
                unsafe_allow_html=True,
            )

        with right:
            st.markdown("### Supervisor routing")
            st.markdown(
                f'<div class="panel">'
                f'{esc(result.get("route_reason"), "No routing rationale returned.")}'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="kicker">Resolution planner</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"**Objective:** {esc(plan.get('objective'), 'Not provided')}"
        )

        st.markdown("**Ordered resolution steps**")
        show_steps(plan.get("steps", []))

        p1, p2 = st.columns(2, gap="large")

        with p1:
            st.markdown("### Required checks")
            bullet_list(
                plan.get("required_checks", []),
                "No required checks listed.",
            )

        with p2:
            st.markdown("### Escalation trigger")
            st.markdown(
                f'<div class="panel">'
                f'{esc(plan.get("escalation_trigger"), "Not specified")}'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.info(
            "Human approval is required before any real-world action. "
            "This app does not execute external actions."
        )

        with st.expander("Planner strategy / suggested customer reply approach"):
            st.write(
                plan.get(
                    "customer_reply_approach",
                    "Not provided.",
                )
            )

        st.markdown("### Regenerate a specific part")

        r1, r2, r3 = st.columns(3, gap="medium")

        with r1:
            if st.button(
                " Plan only",
                use_container_width=True,
                key=f"plan_{case_id}",
            ):
                try:
                    with st.spinner("Building a revised resolution plan"):
                        fresh_plan = regenerate_resolution_plan(
                            st.session_state["latest_customer_id"],
                            st.session_state["latest_query"],
                            triage,
                            result["route"],
                        )

                    result["plan"] = fresh_plan
                    st.session_state["latest_result"] = result

                    update_resolution_plan(
                        int(case_id),
                        fresh_plan,
                    )

                    st.session_state["approval_status"] = "pending"
                    set_case_approval(int(case_id), "pending")

                    st.rerun()

                except Exception as exc:
                    st.error(friendly_error(exc))

        with r2:
            if st.button(
                " Response only",
                use_container_width=True,
                key=f"regen_response_{case_id}",
            ):
                try:
                    with st.spinner(
                        "Regenerating response and quality review"
                    ):
                        fresh_content = regenerate_agent_content(
                            st.session_state["latest_customer_id"],
                            st.session_state["latest_query"],
                            triage,
                            result["route"],
                            plan,
                        )

                    result["agent_content"] = fresh_content
                    st.session_state["latest_result"] = result

                    update_agent_content(
                        int(case_id),
                        fresh_content,
                        plan=plan,
                    )

                    st.session_state["approval_status"] = "pending"
                    set_case_approval(int(case_id), "pending")

                    st.rerun()

                except Exception as exc:
                    st.error(friendly_error(exc))

        with r3:
            if st.button(
                " Entire case",
                type="primary",
                use_container_width=True,
                key=f"full_{case_id}",
            ):
                try:
                    with st.spinner("Rerunning all support agents"):
                        fresh_result = analyze_customer_query(
                            st.session_state["latest_customer_id"],
                            st.session_state["latest_query"],
                        )

                        new_id = save_case(
                            st.session_state["latest_customer_id"],
                            st.session_state["latest_query"],
                            fresh_result["triage"],
                            fresh_result["route"],
                            fresh_result.get("agent_content"),
                            fresh_result.get("plan"),
                        )

                    st.session_state["latest_result"] = fresh_result
                    st.session_state["latest_case_id"] = new_id
                    st.session_state["approval_status"] = "pending"

                    st.rerun()

                except Exception as exc:
                    st.error(friendly_error(exc))

        with st.expander("Triage details"):
            st.json(triage)

        with st.expander("Agent decision trace", expanded=True):
            bullet_list(
                content.get(
                    "decision_trace",
                    result.get("decision_trace", []),
                ),
                "No decision trace returned.",
            )

        with st.expander("Quality reviewer findings"):
            st.write(
                f"**Quality score:** "
                f"{content.get('quality_score', '')}/10"
            )

            bullet_list(
                content.get("quality_review", []),
                "No reviewer findings returned.",
            )

            bullet_list(
                content.get("quality_improvements", []),
                "No improvement instructions returned.",
            )

            st.caption(
                f"Refinement applied: "
                f"{'Yes' if content.get('refined') else 'No'}"
                f"  Revision count: "
                f"{content.get('revision_count', 0)}"
            )

    # Response studio tab
    with response_tab:
        st.markdown(
            '<div class="kicker">Customer-facing draft</div>',
            unsafe_allow_html=True,
        )

        st.subheader(
            content.get(
                "content_title",
                "Recommended support response",
            )
        )

        st.markdown(
            f'<div class="response">'
            f'<div class="response-head">'
            f'AI RESPONSE  REVIEW BEFORE SENDING'
            f'</div>'
            f'<div class="response-body">'
            f'{esc(content.get("customer_facing_answer"), "No response returned.")}'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        actions_col, missing_col = st.columns(2, gap="large")

        with actions_col:
            st.markdown("### Operator actions")
            bullet_list(
                content.get("recommended_actions", []),
                "No operator actions listed.",
            )

        with missing_col:
            st.markdown("### Missing information")
            bullet_list(
                content.get("missing_information", []),
                "No additional information listed.",
            )

        st.markdown("### Internal handoff")

        st.markdown(
            f'<div class="panel">'
            f'{esc(content.get("handoff_summary"), "No handoff summary returned.")}'
            f'</div>',
            unsafe_allow_html=True,
        )

        if content.get("confidence_note"):
            st.caption(content.get("confidence_note"))

        variations = content.get("response_variations", []) or []

        if variations:
            st.markdown(
                '<div class="kicker">Response options</div>',
                unsafe_allow_html=True,
            )

            labels = [
                f'{i+1}. {v.get("label", "Draft")}'
                for i, v in enumerate(variations)
            ]

            selected_label = st.radio(
                "Select a draft",
                labels,
                horizontal=True,
                key=f"draft_{case_id}",
            )

            selected_index = labels.index(selected_label)
            selected_text = variations[selected_index].get("text", "")

            edited_response = st.text_area(
                "Edit this response before approval",
                value=selected_text,
                height=160,
                key=f"edit_{case_id}_{selected_index}",
            )

            save_col, regen_col = st.columns(2, gap="large")

            with save_col:
                if st.button(
                    "Save preferred draft",
                    use_container_width=True,
                    key=f"save_{case_id}",
                ):
                    try:
                        update_preferred_response(
                            int(case_id),
                            edited_response,
                        )
                        st.success("Preferred draft saved to this case.")

                    except Exception as exc:
                        st.error(friendly_error(exc))

            with regen_col:
                if st.button(
                    "Regenerate drafts + review",
                    use_container_width=True,
                    key=f"regen_{case_id}",
                ):
                    try:
                        with st.spinner(
                            "Creating new drafts and running quality review"
                        ):
                            fresh_content = regenerate_agent_content(
                                st.session_state["latest_customer_id"],
                                st.session_state["latest_query"],
                                triage,
                                result["route"],
                                plan,
                            )

                        result["agent_content"] = fresh_content
                        st.session_state["latest_result"] = result

                        update_agent_content(
                            int(case_id),
                            fresh_content,
                            plan=plan,
                        )

                        st.session_state["approval_status"] = "pending"
                        set_case_approval(int(case_id), "pending")

                        st.rerun()

                    except Exception as exc:
                        st.error(friendly_error(exc))

        else:
            st.warning(
                "The agent returned no response variations. "
                "Try regenerating the response or check src/agents.py."
            )

    # Approval tab
    with approval_tab:
        st.markdown(
            '<div class="kicker">Human-in-the-loop safeguard</div>',
            unsafe_allow_html=True,
        )

        st.subheader("Review decision")

        st.markdown(
            "Approving here records a local review status only. "
            "It does **not** send the response to the customer."
        )

        if variations:
            current_edit_key = f"edit_{case_id}_{selected_index}"

            approval_text = st.session_state.get(
                current_edit_key,
                selected_text,
            )

            st.markdown(
                f'<div class="response">'
                f'<div class="response-head">DRAFT TO BE APPROVED</div>'
                f'<div class="response-body">'
                f'{esc(approval_text, "Select or edit a draft in Response studio first.")}'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            approve_col, reject_col = st.columns(2, gap="large")

            with approve_col:
                if st.button(
                    " Approve response",
                    type="primary",
                    use_container_width=True,
                    key=f"approve_{case_id}",
                ):
                    try:
                        set_case_approval(
                            int(case_id),
                            "approved",
                            approval_text,
                        )

                        update_preferred_response(
                            int(case_id),
                            approval_text,
                        )

                        st.session_state["approval_status"] = "approved"

                        st.success(
                            "Approved locally. No external message was sent."
                        )

                        st.rerun()

                    except Exception as exc:
                        st.error(friendly_error(exc))

            with reject_col:
                if st.button(
                    " Needs changes",
                    use_container_width=True,
                    key=f"reject_{case_id}",
                ):
                    try:
                        set_case_approval(
                            int(case_id),
                            "rejected",
                        )

                        st.session_state["approval_status"] = "rejected"

                        st.warning(
                            "Marked as needing changes. "
                            "No external action was performed."
                        )

                        st.rerun()

                    except Exception as exc:
                        st.error(friendly_error(exc))

        else:
            st.warning("No draft is available to approve yet.")

        st.caption(
            "Approval is stored in the local SQLite case database. "
            "External sending, refunds and account changes remain "
            "outside this demo."
        )

    # Case history tab
    with history_tab:
        st.markdown(
            '<div class="kicker">Saved cases</div>',
            unsafe_allow_html=True,
        )

        st.subheader("Recent support cases")

        try:
            cases = recent_cases()

            if cases:
                st.dataframe(
                    cases,
                    use_container_width=True,
                    hide_index=True,
                )

                case_options = {
                    (
                        f"Case #{row['id']}  {row['customer_id']}  "
                        f"{str(row['query'])[:65]}"
                    ): int(row["id"])
                    for row in cases
                }

                selected_case_label = st.selectbox(
                    "Select a case to reopen",
                    list(case_options.keys()),
                    key="history_case_select",
                )

                if st.button(
                    "Load selected case",
                    use_container_width=True,
                    key="load_saved_case",
                ):
                    saved = get_case(
                        case_options[selected_case_label]
                    )

                    if saved:
                        saved_triage = saved.get("triage", {}) or {}
                        saved_route = saved.get(
                            "route",
                            "investigation",
                        )

                        route_reasons = {
                            "knowledge": (
                                "Knowledge Agent selected for "
                                "general policy or FAQ guidance."
                            ),
                            "investigation": (
                                "Investigation Agent selected because "
                                "authorized checks are needed."
                            ),
                            "human": (
                                "Human Handoff Agent selected because "
                                "a person or human review is required."
                            ),
                        }

                        st.session_state["latest_result"] = {
                            "triage": saved_triage,
                            "route": saved_route,
                            "route_reason": route_reasons.get(
                                saved_route,
                                "Saved route",
                            ),
                            "plan": saved.get("plan", {}) or {},
                            "agent_content": (
                                saved.get("agent_content", {}) or {}
                            ),
                            "decision_trace": (
                                saved.get("agent_content", {}) or {}
                            ).get("decision_trace", []),
                        }

                        st.session_state["latest_case_id"] = saved["id"]
                        st.session_state["latest_customer_id"] = (
                            saved["customer_id"]
                        )
                        st.session_state["latest_query"] = saved["query"]
                        st.session_state["approval_status"] = (
                            saved.get("approval_status", "pending")
                        )

                        st.rerun()

            else:
                st.caption("No saved cases yet.")

        except Exception as exc:
            st.error(friendly_error(exc))


st.markdown(
    '<div style="text-align:center;color:#71869e;'
    'font-size:11px;padding:24px 0">'
    'ResolveAI  Agentic Customer Support  Phase 5'
    '</div>',
    unsafe_allow_html=True,
)
