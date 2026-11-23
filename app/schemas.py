"""Validated inputs, outputs, and trusted request context."""
from dataclasses import dataclass
from typing import Literal
from pydantic import BaseModel, Field


@dataclass(frozen=True)
class RequestContext:
    user_id: str


class RequestRoute(BaseModel):
    intent: Literal["shipping_upgrade", "general"]
    order_id: str | None = Field(
        description="Order ID in the request or context; null if missing"
    )


class ShippingCostInput(BaseModel):
    weight_kg: float = Field(gt=0, le=20, description="Package weight in kilograms")
    speed: Literal["standard", "express"]


class ProductLookupInput(BaseModel):
    product_id: int = Field(gt=0, description="Numeric product ID")


class ProductAPIResponse(BaseModel):
    id: int
    title: str
    price: float = Field(ge=0)
    stock: int = Field(ge=0)
