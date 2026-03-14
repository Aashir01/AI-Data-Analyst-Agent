from typing import Any

import pandas as pd


NUMERIC_KINDS = {"i", "u", "f"}


def _numeric_columns(df: pd.DataFrame) -> list[str]:
    cols: list[str] = []
    for col in df.columns:
        kind = getattr(df[col].dtype, "kind", "")
        if kind in NUMERIC_KINDS:
            cols.append(col)
    return cols


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    cleaned = df.copy()

    # Normalize column names and trim text values for consistent analysis.
    cleaned.columns = [str(c).strip().replace(" ", "_") for c in cleaned.columns]

    for col in cleaned.columns:
        if cleaned[col].dtype == "object":
            cleaned[col] = cleaned[col].astype(str).str.strip()

    report: dict[str, Any] = {
        "rows_before": int(len(df)),
        "rows_after": int(len(df)),
        "missing_filled": {},
        "outliers_removed": 0,
    }

    num_cols = _numeric_columns(cleaned)
    cat_cols = [c for c in cleaned.columns if c not in num_cols]

    for col in num_cols:
        missing = int(cleaned[col].isna().sum())
        if missing:
            median = float(cleaned[col].median()) if not cleaned[col].dropna().empty else 0.0
            cleaned[col] = cleaned[col].fillna(median)
            report["missing_filled"][col] = missing

    for col in cat_cols:
        missing = int(cleaned[col].isna().sum())
        if missing:
            mode = cleaned[col].mode(dropna=True)
            fill_value = str(mode.iloc[0]) if not mode.empty else "Unknown"
            cleaned[col] = cleaned[col].fillna(fill_value)
            report["missing_filled"][col] = missing

    # IQR-based outlier removal across numeric columns.
    if num_cols and len(cleaned) > 6:
        mask = pd.Series([True] * len(cleaned), index=cleaned.index)
        for col in num_cols:
            q1 = cleaned[col].quantile(0.25)
            q3 = cleaned[col].quantile(0.75)
            iqr = q3 - q1
            if iqr == 0:
                continue
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            mask = mask & cleaned[col].between(lower, upper)

        outliers_removed = int((~mask).sum())
        if outliers_removed > 0:
            cleaned = cleaned[mask].reset_index(drop=True)
            report["outliers_removed"] = outliers_removed

    report["rows_after"] = int(len(cleaned))
    return cleaned, report
