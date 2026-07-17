from __future__ import annotations

from datetime import date, datetime
import json

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from PIL import Image

from ai_service import analyze_image, generate_text
from planner import create_study_plan
from rag import ask_document, extract_pdf_text, index_document
from safety import CRISIS_MESSAGE, contains_crisis_language
from storage import append_record, load_records
from text_analysis import analyze_text


from chat_widget import render_bottom_ai_chat

st.set_page_config(
    page_title="MindBalance AI",
    page_icon="🧠",
    layout="wide",
)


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


st.title("🧠 MindBalance AI")
st.caption("Student wellness and study-balance assistant")

st.warning(
    "This application provides general wellness and study-support suggestions. "
    "It is not a medical or mental-health diagnosis tool."
)

tabs = st.tabs([
    "Home",
    "Mood Check-in",
    "Journal",
    "Study Planner",
    "Image Reader",
    "Document Q&A",
    "Progress",
])

with tabs[0]:
    st.header("Welcome")
    st.write(
        "Use MindBalance AI to record your mood, summarize journal entries, "
        "create balanced study plans, read text from images, and ask questions "
        "from uploaded documents."
    )
    c1, c2, c3 = st.columns(3)
    mood_logs = load_records("mood_logs")
    journals = load_records("journal_entries")
    plans = load_records("study_plans")
    c1.metric("Mood check-ins", len(mood_logs))
    c2.metric("Journal entries", len(journals))
    c3.metric("Saved study plans", len(plans))

    st.subheader("Safe use")
    st.markdown(
        """
        - Do not enter confidential information.
        - Verify important information with a teacher, counsellor or reliable source.
        - Use the app for general support, not diagnosis or emergency help.
        """
    )

with tabs[1]:
    st.header("Daily mood check-in")
    with st.form("mood_form"):
        col1, col2, col3 = st.columns(3)
        check_date = col1.date_input("Date", value=date.today())
        mood = col2.selectbox(
            "Mood",
            ["Very Happy", "Happy", "Calm", "Neutral", "Tired",
             "Stressed", "Anxious", "Sad", "Overwhelmed"],
        )
        category = col3.selectbox(
            "Main area",
            ["School", "Exams", "Friends", "Family", "Sleep",
             "Time Management", "Confidence", "Other"],
        )
        col4, col5, col6 = st.columns(3)
        stress = col4.slider("Stress level", 1, 10, 5)
        energy = col5.slider("Energy level", 1, 10, 5)
        sleep = col6.number_input("Sleep hours", 0.0, 14.0, 7.0, 0.5)
        study = st.number_input("Study hours today", 0.0, 16.0, 2.0, 0.5)
        concern = st.text_input("Main concern")
        notes = st.text_area("Additional notes", height=130)
        submitted = st.form_submit_button("Save and analyse")

    if submitted:
        combined = f"{concern}\n{notes}"
        record = {
            "date": check_date.isoformat(),
            "mood": mood,
            "category": category,
            "stress": stress,
            "energy": energy,
            "sleep": sleep,
            "study": study,
            "concern": concern,
            "notes": notes,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        append_record("mood_logs", record)
        st.success("Mood check-in saved.")

        if contains_crisis_language(combined):
            st.error(CRISIS_MESSAGE)
        else:
            prompt = f"""
Student check-in:
Mood: {mood}
Main area: {category}
Stress: {stress}/10
Energy: {energy}/10
Sleep: {sleep} hours
Study: {study} hours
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
                with st.spinner("Preparing a supportive response..."):
                    result = generate_text(prompt)
                st.markdown(result.text)
                st.caption(f"Generated with {result.model}")
            except RuntimeError as exc:
                st.error(str(exc))

with tabs[2]:
    st.header("Journal summary and analysis")
    journal_title = st.text_input("Journal title")
    journal_category = st.selectbox(
        "Journal category",
        ["School", "Exams", "Friends", "Family", "Sleep",
         "Time Management", "Confidence", "Other"],
        key="journal_category",
    )
    journal_text = st.text_area(
        "Write or paste your journal entry",
        height=240,
        placeholder="Write what happened, how you felt, and what may help next.",
    )

    col_a, col_b = st.columns(2)
    summarize_clicked = col_a.button("Summarize and analyse", use_container_width=True)
    save_only_clicked = col_b.button("Save without AI", use_container_width=True)

    if journal_text:
        stats = analyze_text(journal_text)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Words", stats["word_count"])
        m2.metric("Unique words", stats["unique_words"])
        m3.metric("Sentences", stats["sentence_count"])
        m4.metric("Reading time", f'{stats["reading_time_minutes"]} min')

        if stats["top_keywords"]:
            keyword_df = pd.DataFrame(stats["top_keywords"], columns=["Keyword", "Count"])
            st.bar_chart(keyword_df.set_index("Keyword"))

    if save_only_clicked and journal_text.strip():
        append_record("journal_entries", {
            "date": date.today().isoformat(),
            "title": journal_title or "Untitled entry",
            "category": journal_category,
            "entry": journal_text,
            "summary": "",
        })
        st.success("Journal entry saved.")

    if summarize_clicked:
        if not journal_text.strip():
            st.warning("Please enter a journal entry.")
        elif contains_crisis_language(journal_text):
            st.error(CRISIS_MESSAGE)
        else:
            prompt = f"""
Journal category: {journal_category}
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
                with st.spinner("Analysing the journal..."):
                    result = generate_text(prompt)
                st.markdown(result.text)
                append_record("journal_entries", {
                    "date": date.today().isoformat(),
                    "title": journal_title or "Untitled entry",
                    "category": journal_category,
                    "entry": journal_text,
                    "summary": result.text,
                })
                st.success("Journal entry and summary saved.")
            except RuntimeError as exc:
                st.error(str(exc))

    st.subheader("Repeated themes from saved entries")
    if st.button("Review saved journal patterns"):
        entries = load_records("journal_entries")
        if not entries:
            st.info("No journal entries have been saved.")
        else:
            combined = "\n\n".join(
                f"Entry {i+1} ({e.get('date')}): {e.get('entry', '')}"
                for i, e in enumerate(entries[-20:])
            )
            prompt = f"""
Review these journal entries for repeated general themes.

{combined}

Return:
- Repeated themes and how often they appear approximately
- Common school or time-management concerns
- Positive patterns
- Two practical non-medical suggestions

State clearly that these are text patterns, not medical conclusions.
"""
            try:
                result = generate_text(prompt)
                st.markdown(result.text)
            except RuntimeError as exc:
                st.error(str(exc))

with tabs[3]:
    st.header("Balanced study planner")
    with st.form("planner_form"):
        c1, c2 = st.columns(2)
        wake_time = c1.text_input("Wake-up time", "6:30 AM")
        commitments = c2.text_input("School/fixed commitments", "School 8:00 AM–3:00 PM")
        study_hours = c1.number_input("Available study hours", 0.5, 10.0, 3.0, 0.5)
        sleep_hours = c2.number_input("Sleep target", 5.0, 12.0, 8.0, 0.5)
        subjects = st.text_input("Subjects", "Mathematics, Biology, English")
        difficult = st.text_input("Difficult subjects", "Mathematics")
        deadlines = st.text_area("Homework and deadlines", "Biology assignment due Friday")
        c3, c4, c5 = st.columns(3)
        break_minutes = c3.selectbox("Break duration", [5, 10, 15])
        movement_minutes = c4.selectbox("Movement time", [10, 20, 30, 45])
        plan_type = c5.selectbox("Plan type", ["One day", "Weekday plan", "One week"])
        make_plan = st.form_submit_button("Create plan")

    if make_plan:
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
            with st.spinner("Creating a balanced plan..."):
                plan = create_study_plan(details)
            st.markdown(plan)
            append_record("study_plans", {
                "date": date.today().isoformat(),
                "details": details,
                "plan": plan,
            })
            st.success("Study plan saved.")
        except RuntimeError as exc:
            st.error(str(exc))

with tabs[4]:
    st.header("Image reader")
    st.write(
        "Upload a timetable, handwritten note, school notice, homework list, "
        "or study schedule."
    )
    image_file = st.file_uploader(
        "Choose an image",
        type=["png", "jpg", "jpeg"],
        key="image_upload",
    )

    if image_file:
        image = Image.open(image_file)
        st.image(image, caption="Uploaded image", width=700)

        if st.button("Extract and analyse text"):
            instruction = """
Extract all readable text from this image.

Preserve dates, times, subjects, tasks and deadlines.
Do not add information that is not visible.

Then provide:
1. Extracted text
2. Important deadlines or commitments
3. Any visibly overloaded day or time period
4. One possible study-balance adjustment

Do not make medical or psychological conclusions.
"""
            try:
                with st.spinner("Reading the image..."):
                    result = analyze_image(
                        image_file.getvalue(),
                        image_file.type,
                        instruction,
                    )
                st.markdown(result.text)
                st.caption(f"Generated with {result.model}")
            except RuntimeError as exc:
                st.error(str(exc))

with tabs[5]:
    st.header("Document Q&A")
    st.write(
        "Upload a PDF or TXT study-skills guide, exam timetable, school "
        "wellness handbook, or revision document."
    )
    document = st.file_uploader(
        "Upload document",
        type=["pdf", "txt"],
        key="document_upload",
    )

    if document:
        if st.button("Index document"):
            try:
                if document.type == "application/pdf":
                    text = extract_pdf_text(document)
                else:
                    text = document.getvalue().decode("utf-8", errors="ignore")
                with st.spinner("Creating the document knowledge base..."):
                    chunks = index_document(document.name, text)
                st.success(f"Indexed {chunks} document sections.")
            except Exception as exc:
                st.error(f"Could not index the document: {exc}")

    question = st.text_input(
        "Ask a question from the indexed document",
        placeholder="What does the guide recommend for study breaks?",
    )
    if st.button("Answer from document"):
        if not question.strip():
            st.warning("Enter a question first.")
        else:
            try:
                with st.spinner("Searching the document..."):
                    answer, sources = ask_document(question)
                st.markdown(answer)
                with st.expander("Retrieved source passages"):
                    for source in sources:
                        st.markdown(
                            f"**Source {source['source']} — "
                            f"{source['document']}, chunk {source['chunk']}**"
                        )
                        st.write(source["text"])
            except Exception as exc:
                st.error(str(exc))

with tabs[6]:
    st.header("Progress dashboard")
    logs = load_records("mood_logs")
    entries = load_records("journal_entries")
    saved_plans = load_records("study_plans")

    c1, c2, c3 = st.columns(3)
    c1.metric("Check-ins", len(logs))
    c2.metric("Journal entries", len(entries))
    c3.metric("Plans", len(saved_plans))

    if logs:
        df = pd.DataFrame(logs)
        for column in ["stress", "energy", "sleep", "study"]:
            df[column] = pd.to_numeric(df[column], errors="coerce")

        m1, m2, m3 = st.columns(3)
        m1.metric("Average stress", round(df["stress"].mean(), 1))
        m2.metric("Average sleep", f'{round(df["sleep"].mean(), 1)} h')
        m3.metric("Average study", f'{round(df["study"].mean(), 1)} h')

        st.subheader("Recent trends")
        chart_df = df[["date", "stress", "energy", "sleep", "study"]].copy()
        chart_df = chart_df.set_index("date")
        st.line_chart(chart_df[["stress", "energy"]])
        st.line_chart(chart_df[["sleep", "study"]])

        st.subheader("Mood distribution")
        mood_counts = df["mood"].value_counts()
        st.bar_chart(mood_counts)

        st.info(
            "These charts show recorded patterns only. They are not medical "
            "or psychological conclusions."
        )
    else:
        st.info("Complete a mood check-in to see progress charts.")

# Global AI chat shown below the full content area.
render_bottom_ai_chat("session_08_v6_final_ui")
