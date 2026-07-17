
from datetime import date

import pandas as pd
import streamlit as st

from ai_service import generate_text
from safety import CRISIS_MESSAGE, contains_crisis_language
from storage import append_record, load_records
from text_analysis import analyze_text

from chat_widget import render_bottom_ai_chat

st.set_page_config(page_title="MindBalance AI v2", page_icon="🧠", layout="wide")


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

st.title("🧠 MindBalance AI — Journal Summary")
st.warning("General wellness and study support only. Not a diagnosis tool.")

journal_title = st.text_input("Journal title")
category = st.selectbox(
    "Category",
    ["School", "Exams", "Friends", "Family", "Sleep",
     "Time Management", "Confidence", "Other"],
)
journal_text = st.text_area("Journal entry", height=260)

if journal_text:
    stats = analyze_text(journal_text)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Words", stats["word_count"])
    c2.metric("Unique words", stats["unique_words"])
    c3.metric("Sentences", stats["sentence_count"])
    c4.metric("Reading time", f'{stats["reading_time"]} min')

    if stats["keywords"]:
        df = pd.DataFrame(stats["keywords"], columns=["Keyword", "Count"])
        st.bar_chart(df.set_index("Keyword"))

if st.button("Summarize and analyse"):
    if not journal_text.strip():
        st.warning("Please enter a journal entry.")
    elif contains_crisis_language(journal_text):
        st.error(CRISIS_MESSAGE)
    else:
        prompt = f"""
Category: {category}
Journal entry:
{journal_text}

Return:
1. Short summary
2. Main themes
3. Feelings expressed, using cautious language
4. Possible stress triggers, without claiming certainty
5. Positive or hopeful points
6. One healthy next step
7. One reflection question

Do not diagnose.
"""
        try:
            answer, model = generate_text(prompt)
            st.markdown(answer)
            append_record("journal_entries", {
                "date": date.today().isoformat(),
                "title": journal_title or "Untitled",
                "category": category,
                "entry": journal_text,
                "summary": answer,
            })
            st.success("Entry and summary saved.")
        except RuntimeError as exc:
            st.error(str(exc))

st.subheader("Repeated themes")
if st.button("Review saved journal patterns"):
    entries = load_records("journal_entries")
    if not entries:
        st.info("No saved entries.")
    else:
        combined = "\n\n".join(
            f"Entry {i+1}: {entry.get('entry', '')}"
            for i, entry in enumerate(entries[-20:])
        )
        prompt = f"""
Review these journal entries for repeated general themes:

{combined}

Return:
- Repeated themes
- Common school or time-management concerns
- Positive patterns
- Two practical, non-medical suggestions

State clearly that these are text patterns, not medical conclusions.
"""
        try:
            answer, _ = generate_text(prompt)
            st.markdown(answer)
        except RuntimeError as exc:
            st.error(str(exc))

# Global AI chat shown below the full content area.
render_bottom_ai_chat("session_04_v2_journal_summary")
