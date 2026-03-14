from typing import Any

import pandas as pd


NUMERIC_DTYPES = {"int64", "float64", "int32", "float32"}


def _infer_column_type(dtype_name: str) -> str:
    if dtype_name in NUMERIC_DTYPES:
        return "numeric"
    if "datetime" in dtype_name:
        return "datetime"
    if dtype_name == "bool":
        return "boolean"
    return "categorical"


def profile_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    schema = []
    null_percentage = {}
    unique_percentage = {}
    numeric_summary = {}

    for col in df.columns:
        dtype_name = str(df[col].dtype)
        schema.append(
            {
                "name": col,
                "dtype": dtype_name,
                "inferred_type": _infer_column_type(dtype_name),
            }
        )
        null_percentage[col] = round(float(df[col].isna().mean() * 100), 2)
        unique_percentage[col] = round(float(df[col].nunique(dropna=True) / max(len(df), 1) * 100), 2)

    numeric_cols = [c for c in df.columns if str(df[c].dtype) in NUMERIC_DTYPES]
    if numeric_cols:
        desc = df[numeric_cols].describe().to_dict()
        numeric_summary = desc

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "schema": schema,
        "null_percentage": null_percentage,
        "unique_percentage": unique_percentage,
        "numeric_summary": numeric_summary,
    }
