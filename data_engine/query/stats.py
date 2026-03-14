from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


NUMERIC_DTYPES = {"int64", "float64", "int32", "float32"}


def correlation_summary(df: pd.DataFrame) -> dict[str, Any]:
    numeric_cols = [c for c in df.columns if str(df[c].dtype) in NUMERIC_DTYPES]
    if len(numeric_cols) < 2:
        return {"matrix": {}, "top_pairs": []}

    corr = df[numeric_cols].corr(numeric_only=True).fillna(0)
    pairs = []
    for i, col1 in enumerate(numeric_cols):
        for col2 in numeric_cols[i + 1 :]:
            pairs.append({"left": col1, "right": col2, "value": float(corr.loc[col1, col2])})
    pairs = sorted(pairs, key=lambda x: abs(x["value"]), reverse=True)
    return {"matrix": corr.to_dict(), "top_pairs": pairs[:10]}


def trend_summary(df: pd.DataFrame) -> dict[str, Any]:
    datetime_cols = [c for c in df.columns if "datetime" in str(df[c].dtype).lower()]
    numeric_cols = [c for c in df.columns if str(df[c].dtype) in NUMERIC_DTYPES]
    if not datetime_cols or not numeric_cols:
        return {"trend": "insufficient temporal data"}

    dt_col = datetime_cols[0]
    metric = numeric_cols[0]
    temp = df[[dt_col, metric]].copy()
    temp[dt_col] = pd.to_datetime(temp[dt_col], errors="coerce")
    temp = temp.dropna().sort_values(dt_col)
    if len(temp) < 2:
        return {"trend": "insufficient temporal data"}

    first = float(temp[metric].iloc[0])
    last = float(temp[metric].iloc[-1])
    change_pct = round(((last - first) / max(abs(first), 1e-6)) * 100, 2)
    return {"date_column": dt_col, "metric": metric, "change_pct": change_pct}


def simple_forecast(df: pd.DataFrame, horizon: int = 7) -> dict[str, Any]:
    datetime_cols = [c for c in df.columns if "datetime" in str(df[c].dtype).lower()]
    numeric_cols = [c for c in df.columns if str(df[c].dtype) in NUMERIC_DTYPES]
    if not datetime_cols or not numeric_cols:
        return {"forecast": [], "note": "No datetime+numeric pair for forecasting"}

    dt_col = datetime_cols[0]
    metric = numeric_cols[0]
    temp = df[[dt_col, metric]].copy()
    temp[dt_col] = pd.to_datetime(temp[dt_col], errors="coerce")
    temp = temp.dropna().sort_values(dt_col)
    if len(temp) < 5:
        return {"forecast": [], "note": "Not enough records for forecast"}

    temp = temp.tail(120)
    x = np.arange(len(temp)).reshape(-1, 1)
    y = temp[metric].astype(float).values

    model = LinearRegression()
    model.fit(x, y)

    future_x = np.arange(len(temp), len(temp) + horizon).reshape(-1, 1)
    pred = model.predict(future_x)
    return {
        "metric": metric,
        "horizon_days": horizon,
        "forecast": [round(float(v), 2) for v in pred],
    }
