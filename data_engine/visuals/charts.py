from typing import Any

import pandas as pd


NUMERIC_DTYPES = {"int64", "float64", "int32", "float32"}


def build_chart_specs(df: pd.DataFrame) -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    numeric_cols = [c for c in df.columns if str(df[c].dtype) in NUMERIC_DTYPES]
    cat_cols = [c for c in df.columns if str(df[c].dtype) == "object"]

    if numeric_cols:
        metric = numeric_cols[0]
        specs.append(
            {
                "chart_type": "bar",
                "title": f"Distribution of {metric}",
                "spec": {
                    "labels": list(range(min(len(df), 50))),
                    "datasets": [{"label": metric, "data": df[metric].head(50).fillna(0).tolist()}],
                },
            }
        )

    if cat_cols and numeric_cols:
        dim = cat_cols[0]
        metric = numeric_cols[0]
        grouped = df.groupby(dim, dropna=False)[metric].sum().sort_values(ascending=False).head(10)
        specs.append(
            {
                "chart_type": "pie",
                "title": f"{metric} share by {dim}",
                "spec": {
                    "labels": [str(v) for v in grouped.index.tolist()],
                    "datasets": [{"label": metric, "data": grouped.fillna(0).tolist()}],
                },
            }
        )

    return specs
