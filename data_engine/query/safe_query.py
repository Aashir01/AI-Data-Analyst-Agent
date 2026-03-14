from typing import Any

import pandas as pd


ALLOWED_KEYWORDS = {
    "highest",
    "top",
    "revenue",
    "sales",
    "count",
    "average",
    "sum",
    "drop",
    "increase",
}


def execute_safe_question(df: pd.DataFrame, question: str) -> dict[str, Any]:
    q = question.lower()
    if not any(word in q for word in ALLOWED_KEYWORDS):
        return {"summary": "Question not supported by safe planner", "rows": []}

    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    object_cols = [c for c in df.columns if pd.api.types.is_object_dtype(df[c])]

    if "highest" in q or "top" in q:
        if numeric_cols and object_cols:
            metric = numeric_cols[0]
            dim = object_cols[0]
            result = (
                df.groupby(dim, dropna=False)[metric]
                .sum()
                .sort_values(ascending=False)
                .head(10)
                .reset_index()
            )
            return {
                "summary": f"Top {dim} by {metric}",
                "rows": result.to_dict(orient="records"),
            }

    if "average" in q and numeric_cols:
        metric = numeric_cols[0]
        return {
            "summary": f"Average {metric}",
            "rows": [{metric: float(df[metric].mean())}],
        }

    if "count" in q:
        return {"summary": "Total rows", "rows": [{"count": int(len(df))}]}

    return {"summary": "Fallback summary", "rows": []}
