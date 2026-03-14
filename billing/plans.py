from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    name: str
    datasets_uploaded: int
    chat_queries: int
    analysis_runs: int


FREE = Plan(name="free", datasets_uploaded=5, chat_queries=200, analysis_runs=20)
PRO = Plan(name="pro", datasets_uploaded=1000, chat_queries=20000, analysis_runs=5000)
