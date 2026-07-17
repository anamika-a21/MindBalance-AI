
CRISIS_TERMS = (
    "hurt myself",
    "kill myself",
    "end my life",
    "do not want to live",
    "don't want to live",
    "feel unsafe",
    "someone is hurting me",
)

CRISIS_MESSAGE = """
### Please seek immediate human support

I’m sorry you’re dealing with this. Please contact a trusted adult, parent,
teacher, school counsellor, local emergency service, or crisis support service
now. Do not stay alone if you feel unsafe.

This app cannot provide emergency or medical support.
"""


def contains_crisis_language(text: str) -> bool:
    normalized = " ".join(text.lower().split())
    return any(term in normalized for term in CRISIS_TERMS)
