from pathlib import Path
import sys
from typing import Any

from sqlalchemy.orm import Session

from app.models.analysis import AnalysisJob, ChartSpec, Insight
from app.models.dataset import Dataset

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from ai_engine.insights.generator import generate_insights
from data_engine.anomaly.detector import detect_anomalies
from data_engine.ingestion.cleaning import clean_dataframe
from data_engine.profiling.profiler import profile_dataframe
from data_engine.query.loader import load_dataframe_from_file
from data_engine.query.stats import correlation_summary, simple_forecast, trend_summary
from data_engine.visuals.charts import build_chart_specs


def run_analysis_pipeline(db: Session, dataset: Dataset, local_file_path: str) -> dict[str, Any]:
    job = AnalysisJob(tenant_id=dataset.tenant_id, dataset_id=dataset.id, job_type="profile", status="running")
    db.add(job)
    db.commit()

    raw_df = load_dataframe_from_file(Path(local_file_path))
    df, cleaning_report = clean_dataframe(raw_df)
    profile = profile_dataframe(df)
    profile["cleaning_report"] = cleaning_report
    anomalies = detect_anomalies(df)
    correlations = correlation_summary(df)
    trends = trend_summary(df)
    forecast = simple_forecast(df)
    charts = build_chart_specs(df)

    insight_payload = generate_insights(
        metadata={"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        profile=profile,
        anomalies=anomalies,
        correlations=correlations,
        trends=trends,
        forecast=forecast,
    )

    dataset.status = "completed"
    dataset.row_count = int(df.shape[0])
    dataset.column_count = int(df.shape[1])
    dataset.schema_json = profile.get("schema")
    dataset.profile_json = profile

    insight = Insight(
        tenant_id=dataset.tenant_id,
        dataset_id=dataset.id,
        summary=insight_payload["summary"],
        key_insights=insight_payload["key_insights"],
        warnings=insight_payload["warnings"],
        opportunities=insight_payload["opportunities"],
        recommendations=insight_payload["recommendations"],
        confidence_score=insight_payload["confidence_score"],
        model_name=insight_payload["model_name"],
    )
    db.add(insight)

    # Replace prior chart artifacts for this dataset so repeated EDA runs do not stack duplicates.
    (
        db.query(ChartSpec)
        .filter(ChartSpec.dataset_id == dataset.id, ChartSpec.tenant_id == dataset.tenant_id)
        .delete(synchronize_session=False)
    )

    for chart in charts:
        db.add(
            ChartSpec(
                tenant_id=dataset.tenant_id,
                dataset_id=dataset.id,
                chart_type=chart["chart_type"],
                title=chart["title"],
                spec_json={
                    "spec": chart["spec"],
                    "category": chart.get("category"),
                    "priority": chart.get("priority"),
                },
            )
        )

    job.status = "completed"
    db.commit()

    return {
        "profile": profile,
        "anomalies": anomalies,
        "correlations": correlations,
        "trends": trends,
        "forecast": forecast,
        "insight": insight_payload,
        "charts": charts,
    }


def run_analysis_pipeline_local(local_file_path: str) -> dict[str, Any]:
    raw_df = load_dataframe_from_file(Path(local_file_path))
    df, cleaning_report = clean_dataframe(raw_df)
    profile = profile_dataframe(df)
    profile["cleaning_report"] = cleaning_report
    anomalies = detect_anomalies(df)
    correlations = correlation_summary(df)
    trends = trend_summary(df)
    forecast = simple_forecast(df)
    charts = build_chart_specs(df)

    insight_payload = generate_insights(
        metadata={"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        profile=profile,
        anomalies=anomalies,
        correlations=correlations,
        trends=trends,
        forecast=forecast,
    )

    return {
        "profile": profile,
        "anomalies": anomalies,
        "correlations": correlations,
        "trends": trends,
        "forecast": forecast,
        "insight": insight_payload,
        "charts": charts,
    }
