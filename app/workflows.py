"""Python-enforced upgrade eligibility; never modifies orders."""
from app.schemas import RequestContext
from app.services.orders import OrderService
from app.services.shipping import calculate_shipping_cost
from pydantic import ValidationError


async def shipping_upgrade_workflow(
    order_id: str,
    context: RequestContext,
    orders: OrderService,
) -> str:
    try:
        order = orders.get_for_customer(order_id, context.user_id)
    except PermissionError:
        return "Order not found or access denied."

    if order["status"] != "Processing":
        return "Express upgrades are available only for processing orders."

    try:
        amount = calculate_shipping_cost(order["weight_kg"], "express")
    except (ValidationError, TypeError, KeyError):
        return "Stored package weight is invalid. Estimate unavailable."

    return (
        f"Order {order_id} is eligible for an express shipping estimate "
        f"of ${amount:.2f}. No changes were made to the order."
    )
