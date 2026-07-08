from django.shortcuts import render

from .services.ai_service import review_code

LANGUAGES = ["Python", "Java", "C", "C++", "JavaScript", "TypeScript", "Go"]


def home(request):

    context = {
        "code": "",
        "language": "Python",
        "result": None,
    }

    language = "Python"

    if request.method == "POST":

        language = request.POST.get("language", "Python")
        code = request.POST.get("code", "")

        uploaded_file = request.FILES.get("code_file")

        if uploaded_file:
            try:
                code = uploaded_file.read().decode("utf-8")
            except Exception:
                code = ""

        context["language"] = language
        context["code"] = code

        if code.strip():

            try:
                result = review_code(code, language)

            except Exception as e:

                result = {
                    "ai_score": 0,
                    "code_health": "Error",
                    "summary": str(e),
                    "code_smells": [],
                    "security_issues": [],
                    "performance_issues": [],
                    "time_complexity": "N/A",
                    "space_complexity": "N/A",
                    "best_practices": [],
                    "edge_cases": [],
                    "pep8_suggestions": [],
                    "fixed_code": code,
                    "static_report": {},
                }

            context["result"] = result

    context["language_options"] = [
        {"name": lang, "selected": lang == language} for lang in LANGUAGES
    ]

    return render(request, "reviewer/home.html", context)
