from typing import Any


def explain_answer(question: str, result: dict[str, Any]) -> str:
    summary = result.get("summary", "No summary")
    rows = result.get("rows", [])
    if not rows:
        return (
            f"I processed your question: '{question}'. {summary}. "
            "I could not find sufficient evidence in the current safe query scope."
        )
    return (
        f"I analyzed your question: '{question}'. {summary}. "
        f"I found {len(rows)} result rows and used them to generate this answer."
    )
