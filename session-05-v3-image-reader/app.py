
import streamlit as st
from PIL import Image

from ai_service import analyze_image

from chat_widget import render_bottom_ai_chat

st.set_page_config(page_title="MindBalance AI v3", page_icon="🧠", layout="wide")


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

st.title("🧠 MindBalance AI — Image Reader")
st.warning("General wellness and study support only. Not a diagnosis tool.")

uploaded = st.file_uploader(
    "Upload a timetable, handwritten note, homework list, or school notice",
    type=["png", "jpg", "jpeg"],
)

if uploaded:
    image = Image.open(uploaded)
    st.image(image, caption="Uploaded image", width=750)

    if st.button("Extract and analyse text"):
        instruction = """
Extract all readable text from this image.

Preserve:
- Dates
- Times
- Subjects
- Tasks
- Deadlines

Do not add information that is not visible.

Then provide:
1. Extracted text
2. Important deadlines or commitments
3. Any visibly overloaded day or time
4. One possible study-balance adjustment

Do not make medical or psychological conclusions.
"""
        try:
            with st.spinner("Reading image..."):
                answer, model = analyze_image(
                    uploaded.getvalue(),
                    uploaded.type,
                    instruction,
                )
            st.markdown(answer)
            st.caption(f"Generated with {model}")
        except RuntimeError as exc:
            st.error(str(exc))

# Global AI chat shown below the full content area.
render_bottom_ai_chat("session_05_v3_image_reader")
