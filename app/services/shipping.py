"""Business calculation shared by both tool calls and fixed workflows."""
from app.schemas import ShippingCostInput


def calculate_shipping_cost(weight_kg: float, speed: str) -> float:
    valid = ShippingCostInput.model_validate(
        {"weight_kg": weight_kg, "speed": speed}
    )
    total = 5.0 + valid.weight_kg * 2.0
    if valid.speed == "express":
        total += 10.0
    return round(total, 2)
