from app.core.config import get_settings


settings = get_settings()


PLAN_LIMITS = {
    "free": {"datasets_uploaded": 5, "chat_queries": 200, "analysis_runs": 20},
    "pro": {"datasets_uploaded": 1000, "chat_queries": 20000, "analysis_runs": 5000},
}


def get_plan_limits(plan: str) -> dict[str, int]:
    return PLAN_LIMITS.get(plan, PLAN_LIMITS["free"])


def get_price_id(plan: str) -> str:
    if plan == "pro":
        return settings.stripe_price_pro
    return settings.stripe_price_free
