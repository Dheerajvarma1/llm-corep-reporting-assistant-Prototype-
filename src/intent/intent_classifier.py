# src/intent/intent_classifier.py

def classify_intent(question: str) -> str:
    """
    Classify user intent into:
    - 'reporting'
    - 'explanation'
    """
    reporting_keywords = [
        "where",
        "which row",
        "which column",
        "corep",
        "template",
        "report"
    ]

    q = question.lower()

    for kw in reporting_keywords:
        if kw in q:
            return "reporting"

    return "explanation"