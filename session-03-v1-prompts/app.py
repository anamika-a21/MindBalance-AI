
from datetime import date

import streamlit as st

from ai_service import generate_text
from safety import CRISIS_MESSAGE, contains_crisis_language
from storage import append_record

from chat_widget import render_bottom_ai_chat

st.set_page_config(page_title="MindBalance AI v1", page_icon="🧠", layout="wide")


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

st.title("🧠 MindBalance AI — Personalized Support")
st.warning("General wellness and study support only. Not a diagnosis tool.")

left, right = st.columns([1, 1])

with left:
    st.subheader("Personalization")
    school_level = st.selectbox(
        "School level",
        ["Middle School", "High School", "University"],
    )
    support_style = st.selectbox(
        "Support style",
        ["Gentle", "Practical", "Motivational"],
    )
    available_time = st.selectbox(
        "Available time",
        ["5 minutes", "10 minutes", "20 minutes", "30 minutes"],
    )
    priority = st.selectbox(
        "Current priority",
        ["Study", "Sleep", "Stress", "Exercise", "Confidence"],
    )
    response_length = st.selectbox(
        "Response length",
        ["Short", "Medium", "Detailed"],
    )

with right:
    st.subheader("Daily check-in")
    check_date = st.date_input("Date", value=date.today())
    mood = st.selectbox(
        "Mood",
        ["Happy", "Calm", "Neutral", "Tired", "Stressed",
         "Anxious", "Sad", "Overwhelmed"],
    )
    stress = st.slider("Stress level", 1, 10, 5)
    sleep = st.number_input("Sleep hours", 0.0, 14.0, 7.0, 0.5)
    student_text = st.text_area(
        "What is happening today?",
        height=180,
    )

if st.button("Create personalized response", use_container_width=True):
    if not student_text.strip():
        st.warning("Please enter some information.")
    elif contains_crisis_language(student_text):
        st.error(CRISIS_MESSAGE)
    else:
        append_record("mood_logs", {
            "date": check_date.isoformat(),
            "mood": mood,
            "stress": stress,
            "sleep": sleep,
            "priority": priority,
            "notes": student_text,
        })

        system_prompt = f"""
You are MindBalance AI, a student wellness and study-balance assistant.

Student level: {school_level}
Preferred style: {support_style}
Available time: {available_time}
Priority: {priority}
Response length: {response_length}

Rules:
- Do not diagnose.
- Do not prescribe medication.
- Use age-appropriate language.
- Give practical and safe suggestions.
- Encourage trusted-adult support when distress appears serious.
"""

        prompt = f"""
Student information:
Mood: {mood}
Stress: {stress}/10
Sleep: {sleep} hours
Message: {student_text}

Return:
1. What may be affecting the student, using cautious wording
2. One immediate action
3. One study adjustment
4. One rest or wellness activity
5. One follow-up question
"""
        try:
            with st.spinner("Preparing personalized support..."):
                answer, model = generate_text(prompt, system_prompt)
            st.markdown(answer)
            st.caption(f"Generated with {model}")
        except RuntimeError as exc:
            st.error(str(exc))

# Global AI chat shown below the full content area.
render_bottom_ai_chat("session_03_v1_prompts")
