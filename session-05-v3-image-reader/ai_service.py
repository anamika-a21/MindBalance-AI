from __future__ import annotations

import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load .env explicitly from this file's own folder. Plain load_dotenv() finds
# the .env next to whatever script/frame called it, which can silently miss
# the file if the app is launched from a different working directory (a
# common source of "API key is missing" even when the .env file is right
# there). Anchoring to this file's location removes that ambiguity.
load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

# Google has been retiring / quota-throttling free-tier Gemini models faster
# than their official shutdown dates suggest. Rather than hardcode one model
# name, we try a short list of currently free-tier-eligible models and fall
# through automatically if one is missing (404 Not Found) or its daily quota
# is used up (429 Resource Exhausted) -- you don't have to notice, diagnose,
# or edit code when Google changes what's available.
MODEL_CANDIDATES = (
    "gemini-2.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
    "gemini-3.5-flash",
)

DEFAULT_SYSTEM = """
You are MindBalance AI, a supportive student wellness and study-balance assistant.

Rules:
- Give general wellness and study-support information only.
- Do not diagnose medical or mental-health conditions.
- Do not prescribe medication or treatment.
- Use calm, age-appropriate, non-judgmental language.
- Suggest small, realistic and safe actions.
- Encourage speaking with a trusted adult when distress sounds serious.
"""


def _client():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Gemini API key is missing. Add GEMINI_API_KEY to the .env file."
        )
    return genai.Client(api_key=api_key, vertexai=False)


def _classify(exc: Exception) -> tuple[str, str]:
    """Returns (kind, message). kind is 'not_found', 'quota', or 'error'."""
    code = getattr(exc, "code", None)
    if code is None:
        # Fallback for exception shapes without a numeric .code attribute --
        # sniff the message text instead.
        text = str(exc).lower()
        if "404" in text or "not found" in text:
            return "not_found", str(exc)
        if "429" in text or "resource_exhausted" in text or "resource exhausted" in text:
            return "quota", str(exc)
        if "401" in text or "403" in text or "unauthenticated" in text or "permission_denied" in text:
            return "auth", str(exc)
        return "error", str(exc)
    if code == 404:
        return "not_found", str(exc)
    if code == 429:
        return "quota", str(exc)
    if code == 401 or code == 403:
        return "auth", str(exc)
    return "error", str(exc)


def _diagnose_all_failed(failures: list[tuple[str, str, str]]) -> RuntimeError:
    """failures: list of (model_name, kind, message) where kind is
    'not_found', 'quota', or 'error'.

    Tells the difference between "every model's own separate daily quota is
    used up" (expected free-tier behavior, resets at midnight Pacific -- not
    a broken key) and "something is wrong at the project/key level" (billing,
    suspension, a spend-based rate limit -- waiting won't fix it).
    """
    quota = [m for _, kind, m in failures if kind == "quota"]
    not_found = [m for _, kind, m in failures if kind == "not_found"]
    auth = [m for _, kind, m in failures if kind == "auth"]

    if failures and len(auth) == len(failures):
        return RuntimeError(
            "Every model failed with an AUTHENTICATION error (401/403), not a "
            "missing-model or quota error -- this points to the API key/credentials "
            "themselves, not model availability.\n\n"
            "Common causes:\n"
            "1. GEMINI_API_KEY is missing, misspelled, or has stray quotes/spaces in "
            "your .env file.\n"
            "2. The key isn't a Gemini API (AI Studio) key -- generate one at "
            "https://aistudio.google.com/apikey (not a Vertex AI / service-account "
            "key).\n"
            "3. A Google Cloud credential in your environment (GOOGLE_APPLICATION_"
            "CREDENTIALS, or a local `gcloud auth application-default login` session) "
            "is silently overriding your API key and forcing OAuth/Vertex auth "
            "instead. This app now sets vertexai=False explicitly to prevent that, "
            "but if you still see this, unset GOOGLE_APPLICATION_CREDENTIALS in your "
            "shell/deployment environment and restart the app."
        )

    if failures and len(quota) == len(failures) == len(MODEL_CANDIDATES):
        return RuntimeError(
            "You've used up today's free daily quota on EVERY model this app "
            "tries (each model tracks its own separate daily allowance). This "
            "is expected free-tier behavior, not a broken or blocked API key "
            "-- it resets at midnight Pacific time. To keep working sooner, "
            "enable billing on this project at https://aistudio.google.com."
        )

    if failures and len(not_found) == len(failures) == len(MODEL_CANDIDATES):
        return RuntimeError(
            "None of the models this app knows about are available on this "
            "project (all returned 404). Google may have changed model names "
            "again, or this API key/project can't reach the Gemini API at "
            "all. Check https://aistudio.google.com for this project's "
            "current model access."
        )

    joined = "\n".join(f"- {model}: {message}" for model, _, message in failures)
    return RuntimeError(
        "All configured Gemini models failed. Check the API key, internet "
        "connection, model access, and quota.\n\n" + joined
    )


def generate_text(prompt: str, system_instruction: str = DEFAULT_SYSTEM, retries: int = 2) -> tuple[str, str]:
    client = _client()
    failures: list[tuple[str, str, str]] = []

    for model_name in MODEL_CANDIDATES:
        for attempt in range(retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.4,
                    ),
                )
                text = (response.text or "").strip()
                if not text:
                    raise RuntimeError("The model returned an empty response.")
                return text, model_name
            except Exception as exc:
                kind, message = _classify(exc)
                if kind == "not_found":
                    failures.append((model_name, kind, message))
                    break  # not available on this project -- try the next model
                if kind == "quota":
                    if attempt < retries - 1:
                        time.sleep(10 * (attempt + 1))
                        continue
                    failures.append((model_name, kind, message))
                    break
                failures.append((model_name, kind, message))
                break

    raise _diagnose_all_failed(failures)


def analyze_image(image_bytes: bytes, mime_type: str, instruction: str, retries: int = 2) -> tuple[str, str]:
    client = _client()
    failures: list[tuple[str, str, str]] = []
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)

    for model_name in MODEL_CANDIDATES:
        for attempt in range(retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[instruction, image_part],
                    config=types.GenerateContentConfig(temperature=0.2),
                )
                text = (response.text or "").strip()
                if not text:
                    raise RuntimeError("The model returned no readable text.")
                return text, model_name
            except Exception as exc:
                kind, message = _classify(exc)
                if kind == "not_found":
                    failures.append((model_name, kind, message))
                    break
                if kind == "quota":
                    if attempt < retries - 1:
                        time.sleep(10 * (attempt + 1))
                        continue
                    failures.append((model_name, kind, message))
                    break
                failures.append((model_name, kind, message))
                break

    raise _diagnose_all_failed(failures)
