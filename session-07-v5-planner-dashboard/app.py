
from datetime import date

import pandas as pd
import streamlit as st

from planner import create_plan
from storage import append_record, load_records

from chat_widget import render_bottom_ai_chat

st.set_page_config(page_title="MindBalance AI v5", page_icon="🧠", layout="wide")


st.markdown("""
<style>
:root {
    --puffball: #CCBDC9;
    --crocus-petal: #BD97C6;
    --jubilee: #805C98;
    --aubergine: #382842;
    --surface: #F8F3F9;
}

.stApp {
    background:
        radial-gradient(circle at 12% 0%, rgba(204, 189, 201, 0.34), transparent 30%),
        linear-gradient(180deg, #FCF9FC 0%, #F8F3F9 100%);
    color: var(--aubergine);
}

.block-container {
    max-width: 1180px;
    padding-top: 1.4rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: var(--aubergine);
}

.stButton > button,
.stFormSubmitButton > button {
    background: var(--jubilee);
    color: white;
    border: 1px solid var(--jubilee);
    border-radius: 10px;
    font-weight: 650;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #6F4D87;
    color: white;
    border-color: #6F4D87;
}

[data-baseweb="tab-list"] {
    gap: 0.45rem;
    background: rgba(204, 189, 201, 0.28);
    border-radius: 14px;
    padding: 0.35rem;
}

[data-baseweb="tab"] {
    border-radius: 10px;
    color: var(--aubergine);
    font-weight: 600;
}

[aria-selected="true"][data-baseweb="tab"] {
    background: var(--jubilee);
    color: white;
}

[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.76);
    border: 1px solid rgba(189, 151, 198, 0.42);
    padding: 1rem;
    border-radius: 14px;
}

.mb-bottom-chat-header {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin: 0.4rem 0 0.8rem 0;
    padding: 0.9rem 1rem;
    border-radius: 16px;
    background: linear-gradient(
        135deg,
        rgba(204, 189, 201, 0.55),
        rgba(189, 151, 198, 0.35)
    );
    border: 1px solid rgba(128, 92, 152, 0.22);
}

.mb-bottom-chat-icon {
    width: 42px;
    height: 42px;
    border-radius: 13px;
    display: grid;
    place-items: center;
    background: var(--jubilee);
    color: white;
    font-size: 1.15rem;
}

.mb-bottom-chat-title {
    color: var(--aubergine);
    font-size: 1.05rem;
    font-weight: 750;
}

.mb-bottom-chat-caption {
    color: #6E5A75;
    font-size: 0.83rem;
    margin-top: 0.15rem;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: rgba(189, 151, 198, 0.35);
    border-radius: 14px;
}

[data-testid="stChatMessage"] {
    background: rgba(204, 189, 201, 0.18);
    border: 1px solid rgba(189, 151, 198, 0.18);
    border-radius: 12px;
    padding: 0.3rem;
}

[data-testid="stChatInput"] {
    border-color: var(--crocus-petal);
}
</style>
""", unsafe_allow_html=True)

st.title("🧠 MindBalance AI — Planner and Dashboard")
st.warning("General wellness and study support only. Not a diagnosis tool.")

planner_tab, dashboard_tab = st.tabs(["Study Planner", "Progress Dashboard"])

with planner_tab:
    with st.form("planner_form"):
        c1, c2 = st.columns(2)
        wake_time = c1.text_input("Wake-up time", "6:30 AM")
        commitments = c2.text_input("School/fixed commitments", "School 8 AM–3 PM")
        study_hours = c1.number_input("Study hours", 0.5, 10.0, 3.0, 0.5)
        sleep_hours = c2.number_input("Sleep target", 5.0, 12.0, 8.0, 0.5)
        subjects = st.text_input("Subjects", "Mathematics, Biology, English")
        difficult = st.text_input("Difficult subjects", "Mathematics")
        deadlines = st.text_area("Deadlines", "Biology assignment due Friday")
        c3, c4, c5 = st.columns(3)
        break_minutes = c3.selectbox("Break duration", [5, 10, 15])
        movement_minutes = c4.selectbox("Movement time", [10, 20, 30, 45])
        plan_type = c5.selectbox("Plan type", ["One day", "Weekday", "One week"])
        submitted = st.form_submit_button("Create plan")

    if submitted:
        details = {
            "wake_time": wake_time,
            "commitments": commitments,
            "study_hours": study_hours,
            "subjects": subjects,
            "difficult_subjects": difficult,
            "deadlines": deadlines,
            "break_minutes": break_minutes,
            "sleep_hours": sleep_hours,
            "movement_minutes": movement_minutes,
            "plan_type": plan_type,
        }
        try:
            plan = create_plan(details)
            st.markdown(plan)
            append_record("study_plans", {
                "date": date.today().isoformat(),
                "details": details,
                "plan": plan,
            })
            st.success("Plan saved.")
        except RuntimeError as exc:
            st.error(str(exc))

with dashboard_tab:
    st.subheader("Progress dashboard")
    logs = load_records("mood_logs")
    plans = load_records("study_plans")
    journals = load_records("journal_entries")

    c1, c2, c3 = st.columns(3)
    c1.metric("Mood check-ins", len(logs))
    c2.metric("Journal entries", len(journals))
    c3.metric("Saved plans", len(plans))

    if logs:
        df = pd.DataFrame(logs)
        for column in ["stress", "energy", "sleep", "study"]:
            if column in df.columns:
                df[column] = pd.to_numeric(df[column], errors="coerce")

        if "stress" in df.columns:
            st.metric("Average stress", round(df["stress"].mean(), 1))
        if "sleep" in df.columns:
            st.metric("Average sleep", f'{round(df["sleep"].mean(), 1)} h')

        numeric_cols = [
            col for col in ["stress", "energy", "sleep", "study"]
            if col in df.columns
        ]
        if numeric_cols:
            chart_df = df[["date"] + numeric_cols].set_index("date")
            st.line_chart(chart_df)

        if "mood" in df.columns:
            st.bar_chart(df["mood"].value_counts())

        st.info("These charts show recorded patterns only, not medical conclusions.")
    else:
        st.info("Copy mood_logs.json from an earlier session or add test data.")

# Global AI chat shown below the full content area.
render_bottom_ai_chat("session_07_v5_planner_dashboard")
