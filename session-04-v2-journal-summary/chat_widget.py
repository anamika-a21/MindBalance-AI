
from __future__ import annotations

import streamlit as st

from ai_service import generate_text
from safety import CRISIS_MESSAGE, contains_crisis_language


def _normalise_ai_result(result):
    """Support both tuple results and AIResult objects used across sessions."""
    if isinstance(result, tuple):
        text = result[0]
        model = result[1] if len(result) > 1 else ""
        return text, model

    text = getattr(result, "text", str(result))
    model = getattr(result, "model", "")
    return text, model


def render_bottom_ai_chat(session_key: str) -> None:
    """Show a persistent chat below the main page content."""
    st.markdown("---")
    st.markdown(
        """
        <div class="mb-bottom-chat-header">
            <div class="mb-bottom-chat-icon">✦</div>
            <div>
                <div class="mb-bottom-chat-title">Ask MindBalance AI</div>
                <div class="mb-bottom-chat-caption">
                    Ask questions about studying, time management, healthy routines,
                    summaries, or how to use this session.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    state_key = f"chat_messages_{session_key}"

    if state_key not in st.session_state:
        st.session_state[state_key] = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I’m available below the content area. "
                    "What would you like help with?"
                ),
            }
        ]

    chat_box = st.container(height=340, border=True)
    with chat_box:
        for message in st.session_state[state_key]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    user_prompt = st.chat_input(
        "Ask MindBalance AI anything...",
        key=f"chat_input_{session_key}",
    )

    clear_col, note_col = st.columns([1, 4])
    if clear_col.button(
        "Clear chat",
        key=f"clear_chat_{session_key}",
        use_container_width=True,
    ):
        st.session_state[state_key] = [
            {
                "role": "assistant",
                "content": "Chat cleared. What would you like help with?",
            }
        ]
        st.rerun()

    note_col.caption(
        "General student support only • No medical or mental-health diagnosis"
    )

    if user_prompt:
        st.session_state[state_key].append(
            {"role": "user", "content": user_prompt}
        )

        if contains_crisis_language(user_prompt):
            reply = CRISIS_MESSAGE
            model_name = ""
        else:
            recent = st.session_state[state_key][-8:]
            conversation = "\n".join(
                f"{item['role'].title()}: {item['content']}"
                for item in recent
            )

            prompt = f"""
You are the chat assistant inside MindBalance AI.

Recent conversation:
{conversation}

Answer the latest user message.

You may help with:
- Study questions and explanations
- Time management and planning
- Note organization and summaries
- Healthy study routines and general wellbeing
- How to use the current MindBalance AI session

Rules:
- Give general wellness and study support only.
- Do not diagnose medical or mental-health conditions.
- Do not prescribe medication or treatment.
- Keep the answer clear, supportive, and age-appropriate.
- Encourage trusted-adult or professional support when distress sounds serious.
"""
            try:
                result = generate_text(prompt)
                reply, model_name = _normalise_ai_result(result)
            except Exception as exc:
                reply = (
                    "I could not connect to Gemini right now. Please check your "
                    "API key, internet connection, model access, or quota.\n\n"
                    f"{exc}"
                )
                model_name = ""

        if model_name:
            reply = f"{reply}\n\n*Model: {model_name}*"

        st.session_state[state_key].append(
            {"role": "assistant", "content": reply}
        )
        st.rerun()
