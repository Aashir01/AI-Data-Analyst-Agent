from fastapi import APIRouter, Depends, HTTPException, Request
import stripe

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.schemas.billing import CheckoutRequest
from app.services.billing_service import get_price_id, get_plan_limits

settings = get_settings()
router = APIRouter()

if settings.stripe_secret_key:
    stripe.api_key = settings.stripe_secret_key


@router.post("/checkout-session")
def create_checkout_session(payload: CheckoutRequest, current_user=Depends(get_current_user)) -> dict:
    if not settings.stripe_secret_key:
        raise HTTPException(status_code=503, detail="Stripe is not configured")

    price_id = get_price_id(payload.plan)
    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=payload.success_url,
        cancel_url=payload.cancel_url,
        customer_email=current_user.email,
        metadata={"tenant_id": str(current_user.tenant_id), "plan": payload.plan},
    )
    return {"checkout_url": session.url}


@router.get("/subscription")
def subscription(current_user=Depends(get_current_user)) -> dict:
    limits = get_plan_limits("pro" if current_user.role == "admin" else "free")
    return {"plan": "pro" if current_user.role == "admin" else "free", "limits": limits}


@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request) -> dict:
    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=503, detail="Stripe webhook secret not configured")

    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    try:
        stripe.Webhook.construct_event(payload, sig_header, settings.stripe_webhook_secret)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Invalid webhook: {exc}") from exc
    return {"received": True}
