import pytest
from app.schemas import RequestContext
from app.services.orders import OrderService
from app.services.shipping import calculate_shipping_cost
from app.workflows import shipping_upgrade_workflow
from app.routing import resolve_order_id
from langchain_core.messages import HumanMessage


def test_shipping_calculation():
    assert calculate_shipping_cost(3.0, "express") == 21.0


def test_order_authorization():
    orders = OrderService()
    assert orders.get_for_customer("ORD-102", "customer-2")["status"] == "Processing"
    with pytest.raises(PermissionError):
        orders.get_for_customer("ORD-102", "customer-1")


@pytest.mark.asyncio
async def test_upgrade_allowed():
    result = await shipping_upgrade_workflow(
        "ORD-102", RequestContext("customer-2"), OrderService()
    )
    assert "$21.00" in result
    assert "No changes were made" in result


@pytest.mark.asyncio
async def test_upgrade_denied():
    result = await shipping_upgrade_workflow(
        "ORD-102", RequestContext("customer-1"), OrderService()
    )
    assert "access denied" in result.lower()


def test_followup_order_resolution():
    history = [HumanMessage(content="Where is ORD-102?")]
    assert resolve_order_id("Can I upgrade it?", history) == "ORD-102"
