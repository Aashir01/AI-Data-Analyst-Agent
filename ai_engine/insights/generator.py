from typing import Any


def generate_insights(
    metadata: dict[str, Any],
    profile: dict[str, Any],
    anomalies: dict[str, Any],
    correlations: dict[str, Any],
    trends: dict[str, Any],
    forecast: dict[str, Any],
) -> dict[str, Any]:
    rows = metadata.get("rows", 0)
    cols = metadata.get("columns", 0)
    anomaly_ratio = anomalies.get("anomaly_ratio", 0)
    change = trends.get("change_pct")

    trend_line = "No reliable trend detected."
    if isinstance(change, (int, float)):
        direction = "increased" if change >= 0 else "decreased"
        trend_line = f"Primary metric {direction} {abs(change)}% over the observed period."

    summary = (
        f"Dataset contains {rows} rows and {cols} columns. "
        f"Detected anomaly ratio is {round(anomaly_ratio * 100, 2)}%. {trend_line}"
    )

    return {
        "summary": summary,
        "key_insights": [
            summary,
            f"Top correlation candidates: {correlations.get('top_pairs', [])[:3]}",
            f"Forecast preview: {forecast.get('forecast', [])[:5]}",
        ],
        "warnings": [
            "Review anomaly records before strategic decisions" if anomaly_ratio > 0.05 else "No high anomaly concern"
        ],
        "opportunities": [
            "Use top correlated variables for campaign targeting",
            "Track trend shifts weekly in dashboard",
        ],
        "recommendations": [
            "Set alert thresholds around forecasted downtrends",
            "Segment high-value categories for growth experiments",
        ],
        "confidence_score": 0.84,
        "model_name": "deterministic-insight-engine-v1",
    }
