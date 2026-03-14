from pydantic import BaseModel


class CheckoutRequest(BaseModel):
    plan: str
    success_url: str
    cancel_url: str
