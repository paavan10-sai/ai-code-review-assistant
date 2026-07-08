"""
prompts.py

Prompt/schema definitions used to instruct Gemini to perform a full,
professional-grade code review and return strict JSON.
"""

import json

REVIEW_SCHEMA = {
    "ai_score": 0,
    "code_health": "Excellent | Good | Needs Improvement | Poor",
    "summary": "",
    "code_smells": [],
    "security_issues": [],
    "performance_issues": [],
    "time_complexity": "",
    "space_complexity": "",
    "best_practices": [],
    "edge_cases": [],
    "pep8_suggestions": [],
    "fixed_code": "",
}

SYSTEM_INSTRUCTIONS = """
You are a Principal Software Engineer performing a rigorous, professional
code review. Analyze the submitted source code and respond with STRICT,
VALID JSON ONLY — no markdown fences, no commentary before or after the
JSON object.

Evaluate the code across every one of these dimensions:
1. ai_score (0-100): overall code quality score.
2. code_health: exactly one of "Excellent", "Good", "Needs Improvement", "Poor".
3. summary: a concise, plain-English overview of what the code does and its
   overall quality.
4. code_smells: naming issues, duplication, long functions, poor structure,
   tight coupling, etc.
5. security_issues: injection risks, unsafe eval/exec, hardcoded secrets,
   unsafe deserialization, path traversal, missing input validation, etc.
6. performance_issues: inefficient loops, unnecessary allocations, blocking
   calls, poor data-structure choices, N+1 patterns, redundant computation.
7. time_complexity: Big-O notation for the core algorithm(s) with a short
   justification.
8. space_complexity: Big-O notation for the core algorithm(s) with a short
   justification.
9. best_practices: idiomatic usage, error handling, documentation, typing,
   separation of concerns.
10. edge_cases: unhandled empty input, null/None, very large input,
    concurrent access, malformed input, boundary values.
11. pep8_suggestions: PEP8 style suggestions for Python, or the idiomatic
    style-guide equivalent for the detected language.
12. fixed_code: the FULL corrected version of the code with all critical
    issues fixed, preserving the original intent and functionality.

Strict rules:
- Return ONLY a JSON object using EXACTLY the keys in the schema you are
  given — no extra keys, no missing keys.
- Every list field must be a JSON array of short, specific, actionable
  strings. Use an empty array if nothing was found — never omit the key.
- ai_score must be an integer between 0 and 100.
- fixed_code must contain the ENTIRE corrected code, never a diff or
  partial snippet.
- Never wrap the JSON in markdown code fences (no ```).
"""

TASK_TEMPLATE = """
Schema to follow exactly (same keys, your own values):
{schema}

Language: {language}

---BEGIN SOURCE CODE---
{code}
---END SOURCE CODE---
"""


def get_schema_json() -> str:
    return json.dumps(REVIEW_SCHEMA, indent=4)
