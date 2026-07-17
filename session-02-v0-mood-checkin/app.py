
from datetime import date

import streamlit as st

from ai_service import generate_text
from safety import CRISIS_MESSAGE, contains_crisis_language
from storage import append_record

from chat_widget import render_bottom_ai_chat

st.set_page_config(page_title="MindBalance AI v0", page_icon="🧠")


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

st.title("🧠 MindBalance AI — Mood Check-in")
st.warning(
    "General wellness and study support only. This is not a diagnosis tool."
)

with st.form("mood_form"):
    check_date = st.date_input("Date", value=date.today())
    mood = st.selectbox(
        "Mood",
        ["Very Happy", "Happy", "Calm", "Neutral", "Tired",
         "Stressed", "Anxious", "Sad", "Overwhelmed"],
    )
    stress = st.slider("Stress level", 1, 10, 5)
    energy = st.slider("Energy level", 1, 10, 5)
    sleep = st.number_input("Sleep hours", 0.0, 14.0, 7.0, 0.5)
    concern = st.text_input("Main concern")
    notes = st.text_area("Additional notes")
    submitted = st.form_submit_button("Save and analyse")

if submitted:
    append_record("mood_logs", {
        "date": check_date.isoformat(),
        "mood": mood,
        "stress": stress,
        "energy": energy,
        "sleep": sleep,
        "concern": concern,
        "notes": notes,
    })
    st.success("Mood check-in saved.")

    combined = f"{concern}\n{notes}"
    if contains_crisis_language(combined):
        st.error(CRISIS_MESSAGE)
    else:
        prompt = f"""
Student check-in:
Mood: {mood}
Stress: {stress}/10
Energy: {energy}/10
Sleep: {sleep} hours
Concern: {concern or 'Not provided'}
Notes: {notes or 'Not provided'}

Return:
1. A careful observation without diagnosis
2. A supportive message
3. One small wellness action
4. One study-balance action
5. One reflection question
"""
        try:
            with st.spinner("Preparing response..."):
                answer, model = generate_text(prompt)
            st.markdown(answer)
            st.caption(f"Generated with {model}")
        except RuntimeError as exc:
            st.error(str(exc))

# Global AI chat shown below the full content area.
render_bottom_ai_chat("session_02_v0_mood_checkin")
