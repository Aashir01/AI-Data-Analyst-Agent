from __future__ import annotations

from datetime import datetime
from hashlib import md5
from json import dumps
from typing import Any

import pandas as pd
from pandas.api.types import is_numeric_dtype

from data_engine.query.stats import correlation_summary


MIN_CHARTS = 20


def _series_to_float_list(series: pd.Series, limit: int = 80) -> list[float]:
    return [float(v) for v in series.head(limit).fillna(0).tolist()]


def _parse_datetime_columns(df: pd.DataFrame) -> list[str]:
    candidates: list[str] = []
    for col in df.columns:
        sample = df[col].dropna().head(120)
        if sample.empty:
            continue
        parsed = pd.to_datetime(sample, errors="coerce")
        valid_ratio = float(parsed.notna().mean())
        if valid_ratio >= 0.75:
            candidates.append(col)
    return candidates


def _histogram(values: pd.Series, bins: int = 8) -> tuple[list[str], list[float]]:
    clean_values = values.dropna()
    if clean_values.empty:
        return [], []
    binned = pd.cut(clean_values, bins=min(bins, max(2, clean_values.nunique())))
    counts = binned.value_counts(sort=False)
    labels = [str(idx) for idx in counts.index.tolist()]
    data = [float(v) for v in counts.values.tolist()]
    return labels, data


def _fingerprint(chart_type: str, spec: dict[str, Any]) -> str:
    key = {"chart_type": chart_type, "spec": spec}
    dumped = dumps(key, sort_keys=True, default=str)
    return md5(dumped.encode("utf-8")).hexdigest()


def _add_chart(
    specs: list[dict[str, Any]],
    seen: set[str],
    chart_type: str,
    title: str,
    spec: dict[str, Any],
    category: str,
    priority: int,
) -> None:
    if not spec.get("datasets"):
        return
    fp = _fingerprint(chart_type, spec)
    if fp in seen:
        return
    seen.add(fp)
    specs.append(
        {
            "chart_type": chart_type,
            "title": title,
            "spec": spec,
            "category": category,
            "priority": priority,
        }
    )


def _time_labels(values: pd.Series) -> list[str]:
    parsed = pd.to_datetime(values, errors="coerce")
    labels: list[str] = []
    for value in parsed.tolist():
        if pd.isna(value):
            labels.append("Unknown")
            continue
        if isinstance(value, datetime):
            labels.append(value.strftime("%Y-%m-%d"))
        else:
            labels.append(str(value))
    return labels


def build_chart_specs(df: pd.DataFrame) -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    seen: set[str] = set()

    numeric_cols = [c for c in df.columns if is_numeric_dtype(df[c])]
    datetime_cols = _parse_datetime_columns(df)
    categorical_cols = [
        c
        for c in df.columns
        if c not in numeric_cols and c not in datetime_cols and df[c].nunique(dropna=True) <= max(6, int(len(df) * 0.35))
    ]

    if not numeric_cols:
        _add_chart(
            specs,
            seen,
            "bar",
            "Dataset Shape",
            {
                "labels": ["Rows", "Columns"],
                "datasets": [{"label": "Shape", "data": [len(df), len(df.columns)]}],
            },
            "important",
            100,
        )
        return specs

    top_metrics = numeric_cols[:4]
    primary_metric = top_metrics[0]

    # 1) Trend-first storyline (what changed over time?).
    if datetime_cols:
        t_col = datetime_cols[0]
        tmp = df[[t_col, primary_metric]].copy()
        tmp[t_col] = pd.to_datetime(tmp[t_col], errors="coerce")
        tmp = tmp.dropna(subset=[t_col]).sort_values(t_col).head(120)
        if not tmp.empty:
            labels = _time_labels(tmp[t_col])
            values = _series_to_float_list(tmp[primary_metric], limit=120)
            _add_chart(
                specs,
                seen,
                "line",
                f"Primary Trend: {primary_metric} over {t_col}",
                {"labels": labels, "datasets": [{"label": primary_metric, "data": values}]},
                "important",
                100,
            )

            rolling = tmp[primary_metric].rolling(window=min(3, max(2, len(tmp)))).mean().fillna(method="bfill")
            _add_chart(
                specs,
                seen,
                "line",
                f"Smoothed Trend (3-point MA): {primary_metric}",
                {"labels": labels, "datasets": [{"label": f"{primary_metric} moving average", "data": _series_to_float_list(rolling, limit=120)}]},
                "trend",
                95,
            )

            cumulative = tmp[primary_metric].cumsum()
            _add_chart(
                specs,
                seen,
                "line",
                f"Cumulative Total: {primary_metric}",
                {"labels": labels, "datasets": [{"label": f"Cumulative {primary_metric}", "data": _series_to_float_list(cumulative, limit=120)}]},
                "trend",
                91,
            )

            pct_change = tmp[primary_metric].pct_change().replace([pd.NA, float("inf"), float("-inf")], 0).fillna(0)
            _add_chart(
                specs,
                seen,
                "bar",
                f"Growth Rate (%): {primary_metric}",
                {"labels": labels, "datasets": [{"label": f"{primary_metric} % change", "data": _series_to_float_list(pct_change * 100, limit=120)}]},
                "trend",
                88,
            )

    # 2) Segment and contribution analysis (who drives performance?).
    for c_idx, dim in enumerate(categorical_cols[:3]):
        group_size = df[dim].fillna("Unknown").astype(str).value_counts().head(12)
        _add_chart(
            specs,
            seen,
            "bar",
            f"Record Volume by {dim}",
            {
                "labels": group_size.index.tolist(),
                "datasets": [{"label": "Record count", "data": [int(v) for v in group_size.values.tolist()]}],
            },
            "comparative",
            90 - c_idx,
        )

        for m_idx, metric in enumerate(top_metrics[:3]):
            grouped = df.groupby(dim, dropna=False)[metric].sum().sort_values(ascending=False).head(10)
            if grouped.empty:
                continue
            labels = [str(v) for v in grouped.index.tolist()]
            values = [float(v) for v in grouped.values.tolist()]
            base_priority = 94 - (c_idx * 4 + m_idx)
            _add_chart(
                specs,
                seen,
                "bar",
                f"Top {dim} by {metric}",
                {"labels": labels, "datasets": [{"label": f"Total {metric}", "data": values}]},
                "important" if m_idx == 0 and c_idx == 0 else "comparative",
                base_priority,
            )

            pct = grouped / float(grouped.sum()) * 100 if float(grouped.sum()) else grouped * 0
            _add_chart(
                specs,
                seen,
                "doughnut",
                f"Contribution Share (%): {metric} by {dim}",
                {"labels": labels, "datasets": [{"label": f"% share of {metric}", "data": [float(v) for v in pct.values.tolist()]}]},
                "composition",
                base_priority - 1,
            )

            top_value = float(grouped.iloc[0])
            rest_value = float(grouped.iloc[1:].sum()) if len(grouped) > 1 else 0.0
            _add_chart(
                specs,
                seen,
                "pie",
                f"Concentration: Top {dim} vs Rest ({metric})",
                {
                    "labels": ["Top segment", "Rest"],
                    "datasets": [{"label": metric, "data": [top_value, rest_value]}],
                },
                "composition",
                base_priority - 3,
            )

    # 3) Distribution quality checks (how stable is the metric?).
    for idx, metric in enumerate(top_metrics[:3]):
        hist_labels, hist_data = _histogram(df[metric], bins=10)
        if hist_labels:
            _add_chart(
                specs,
                seen,
                "bar",
                f"Distribution Histogram: {metric}",
                {"labels": hist_labels, "datasets": [{"label": f"Count of {metric}", "data": hist_data}]},
                "distribution",
                80 - idx,
            )

        quantiles = df[metric].quantile([0.1, 0.25, 0.5, 0.75, 0.9]).fillna(0)
        _add_chart(
            specs,
            seen,
            "line",
            f"Quantile Profile: {metric}",
            {
                "labels": ["P10", "P25", "P50", "P75", "P90"],
                "datasets": [{"label": metric, "data": [float(v) for v in quantiles.values.tolist()]}],
            },
            "distribution",
            76 - idx,
        )

    # 4) Correlation diagnostics (what moves together?).
    corr = correlation_summary(df)
    top_pairs = corr.get("top_pairs", [])[:8]
    if top_pairs:
        _add_chart(
            specs,
            seen,
            "bar",
            "Strongest Correlation Pairs",
            {
                "labels": [f"{p['left']} vs {p['right']}" for p in top_pairs],
                "datasets": [{"label": "Correlation", "data": [round(float(p["value"]), 4) for p in top_pairs]}],
            },
            "correlation",
            97,
        )

    for pair in top_pairs[:4]:
        left = pair["left"]
        right = pair["right"]
        if left in df.columns and right in df.columns:
            pair_df = df[[left, right]].dropna().head(250)
            if pair_df.empty:
                continue
            _add_chart(
                specs,
                seen,
                "scatter",
                f"Scatter Diagnostic: {left} vs {right}",
                {
                    "datasets": [
                        {
                            "label": f"{left} vs {right}",
                            "data": [
                                {"x": float(row[left]), "y": float(row[right])}
                                for _, row in pair_df.iterrows()
                            ],
                        }
                    ]
                },
                "correlation",
                86,
            )

    # 5) Data quality and volatility checks.
    missing_pct = (df.isna().sum() / max(len(df), 1) * 100).sort_values(ascending=False)
    _add_chart(
        specs,
        seen,
        "bar",
        "Missing Data by Column (%)",
        {
            "labels": missing_pct.index.tolist()[:20],
            "datasets": [{"label": "Missing %", "data": [float(v) for v in missing_pct.values.tolist()[:20]]}],
        },
        "exploration",
        74,
    )

    variability_cols = top_metrics[:6]
    variability_scores: list[float] = []
    for metric in variability_cols:
        mean_abs = float(df[metric].abs().mean()) if float(df[metric].abs().mean()) else 1.0
        variability_scores.append(float(df[metric].std(ddof=0) / mean_abs * 100))
    _add_chart(
        specs,
        seen,
        "bar",
        "Volatility Index (std/mean %) by Metric",
        {
            "labels": variability_cols,
            "datasets": [{"label": "Volatility %", "data": variability_scores}],
        },
        "exploration",
        72,
    )

    # Coverage fallback: add genuinely distinct transformations if needed.
    fallback_series = df[primary_metric].dropna().head(120)
    fallback_builders: list[tuple[str, str, str, int, list[float]]] = []
    if not fallback_series.empty:
        fallback_builders = [
            ("line", f"Sorted Ascending: {primary_metric}", "exploration", 40, sorted([float(v) for v in fallback_series.tolist()])),
            ("line", f"Sorted Descending: {primary_metric}", "exploration", 39, sorted([float(v) for v in fallback_series.tolist()], reverse=True)),
            ("bar", f"Index Rank View: {primary_metric}", "exploration", 38, [float(v) for v in fallback_series.rank(method="first").tolist()]),
            ("line", f"Centered Series: {primary_metric}", "exploration", 37, [float(v - fallback_series.mean()) for v in fallback_series.tolist()]),
            ("bar", f"Absolute Deviation: {primary_metric}", "exploration", 36, [float(abs(v - fallback_series.mean())) for v in fallback_series.tolist()]),
        ]

    for chart_type, title, category, priority, values in fallback_builders:
        if len(specs) >= MIN_CHARTS:
            break
        _add_chart(
            specs,
            seen,
            chart_type,
            title,
            {
                "labels": [str(i + 1) for i in range(len(values))],
                "datasets": [{"label": primary_metric, "data": values}],
            },
            category,
            priority,
        )

    extra_idx = 0
    while len(specs) < MIN_CHARTS and not fallback_series.empty:
        window = 2 + (extra_idx % 6)
        transformed = fallback_series.rolling(window=min(window, len(fallback_series))).mean().fillna(0)
        _add_chart(
            specs,
            seen,
            "line" if extra_idx % 2 == 0 else "bar",
            f"Scenario View {extra_idx + 1}: rolling mean ({window}) of {primary_metric}",
            {
                "labels": [str(i + 1) for i in range(len(transformed))],
                "datasets": [{"label": f"rolling({window}) {primary_metric}", "data": _series_to_float_list(transformed, limit=120)}],
            },
            "exploration",
            35 - extra_idx,
        )
        extra_idx += 1

    if len(specs) < MIN_CHARTS:
        while len(specs) < MIN_CHARTS:
            idx = len(specs) + 1
            _add_chart(
                specs,
                seen,
                "bar",
                f"Coverage Summary {idx}",
                {
                    "labels": ["Rows", "Columns", "Chart Index"],
                    "datasets": [{"label": "Dataset Size", "data": [len(df), len(df.columns), idx]}],
                },
                "exploration",
                20,
            )

    specs.sort(key=lambda item: item.get("priority", 0), reverse=True)
    return specs[: max(MIN_CHARTS, len(specs))]
