
# Theme and Global AI Chat

## Colour palette
- Puffball: `#CCBDC9`
- Crocus Petal: `#BD97C6`
- Jubilee: `#805C98`
- Supporting dark text: `#382842`

## Global chat
The chat is displayed in the Streamlit sidebar and remains accessible while
the user moves between Home, Mood Check-in, Journal, Study Planner, Image
Reader, Document Q&A, and Progress.

The chat:
- keeps recent messages in `st.session_state`;
- uses the same Gemini fallback service as the rest of the app;
- shows the safety response when serious-distress language is detected;
- can be cleared using the `Clear chat` button.

Run the final app with:

```powershell
streamlit run app.py
```
