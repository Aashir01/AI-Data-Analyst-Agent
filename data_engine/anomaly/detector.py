from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


NUMERIC_DTYPES = {"int64", "float64", "int32", "float32"}


def detect_anomalies(df: pd.DataFrame) -> dict[str, Any]:
    numeric_cols = [c for c in df.columns if str(df[c].dtype) in NUMERIC_DTYPES]
    if not numeric_cols or len(df) < 10:
        return {"anomaly_ratio": 0.0, "anomaly_count": 0, "indices": []}

    subset = df[numeric_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
    model = IsolationForest(n_estimators=100, contamination="auto", random_state=42)
    preds = model.fit_predict(subset)
    idx = np.where(preds == -1)[0].tolist()
    return {
        "anomaly_ratio": round(len(idx) / max(len(df), 1), 4),
        "anomaly_count": len(idx),
        "indices": idx[:200],
    }
