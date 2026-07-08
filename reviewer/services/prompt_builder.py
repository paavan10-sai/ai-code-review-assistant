"""
prompt_builder.py

Assembles the final prompt string sent to Gemini by combining the system
instructions, the required JSON schema, and the user's submitted code.
"""

from .prompts import SYSTEM_INSTRUCTIONS, TASK_TEMPLATE, get_schema_json


def build_review_prompt(code: str, language: str) -> str:
    """
    Build the full review prompt for a given code snippet and language.
    """
    task = TASK_TEMPLATE.format(
        schema=get_schema_json(),
        language=language or "Python",
        code=code,
    )
    return f"{SYSTEM_INSTRUCTIONS}\n\n{task}"


def build_fix_only_prompt(code: str, language: str) -> str:
    """
    Lighter-weight prompt for when only a corrected version of the code is
    needed (available for future use, e.g. a standalone "Fix Code" action).
    """
    return (
        "You are a senior software engineer. Rewrite the following "
        f"{language or ''} code to fix all bugs, security issues, and style "
        "problems, while preserving its original behavior. Return ONLY the "
        "raw corrected code with no explanation and no markdown fences.\n\n"
        f"---BEGIN SOURCE CODE---\n{code}\n---END SOURCE CODE---"
    )
