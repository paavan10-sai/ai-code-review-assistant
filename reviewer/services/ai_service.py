import json
import logging
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from .prompt_builder import build_review_prompt
from .static_analyzer import analyze_source

load_dotenv()

logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

_client = genai.Client(api_key=API_KEY)

REQUIRED_KEYS = (
    "ai_score",
    "code_health",
    "summary",
    "code_smells",
    "security_issues",
    "performance_issues",
    "time_complexity",
    "space_complexity",
    "best_practices",
    "edge_cases",
    "pep8_suggestions",
    "fixed_code",
)

LIST_KEYS = (
    "code_smells",
    "security_issues",
    "performance_issues",
    "best_practices",
    "edge_cases",
    "pep8_suggestions",
)

VALID_HEALTH = {"Excellent", "Good", "Needs Improvement", "Poor"}


def _extract_json(text):
    """
    Gemini sometimes wraps JSON inside ```json ... ```
    This removes the markdown wrapper if present.
    """
    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "", 1)

    if text.startswith("```"):
        text = text.replace("```", "", 1)

    if text.endswith("```"):
        text = text[:-3]

    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start:end + 1])
        raise


def _normalize(data, fallback_code):
    """
    Guarantee every expected key exists with the correct type, filling in
    safe defaults for anything missing or malformed rather than crashing.
    """
    normalized = {}

    for key in REQUIRED_KEYS:
        value = data.get(key)

        if key in LIST_KEYS:
            normalized[key] = value if isinstance(value, list) else []
        elif key == "ai_score":
            try:
                score = int(value)
            except (TypeError, ValueError):
                score = 0
            normalized[key] = max(0, min(100, score))
        elif key == "code_health":
            normalized[key] = value if value in VALID_HEALTH else "Unknown"
        elif key == "fixed_code":
            normalized[key] = value if isinstance(value, str) and value.strip() else fallback_code
        else:
            normalized[key] = value if isinstance(value, str) else ""

    return normalized


def review_code(code, language):
    """
    Send the given source code to Gemini for a full professional review
    and merge in local static-analysis metrics.

    Returns a dict matching REVIEW_SCHEMA (see prompts.py) plus a
    "static_report" key.
    """
    prompt = build_review_prompt(code, language)

    response = _client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            response_mime_type="application/json",
        ),
    )

    raw = response.text or ""

    try:
        data = _extract_json(raw)
        result = _normalize(data, code)
    except Exception:
        logger.exception("Failed to parse Gemini response as JSON")
        result = {
            "ai_score": 0,
            "code_health": "Unknown",
            "summary": raw.strip() or "The AI response could not be parsed.",
            "code_smells": [],
            "security_issues": [],
            "performance_issues": [],
            "time_complexity": "N/A",
            "space_complexity": "N/A",
            "best_practices": [],
            "edge_cases": [],
            "pep8_suggestions": [],
            "fixed_code": code,
        }

    result["static_report"] = analyze_source(code, language)
    return result
