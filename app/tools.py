"""Expose business capabilities as LangChain tools for one authenticated request."""
from langchain.tools import tool
from langchain_core.tools import BaseTool, StructuredTool
from app.schemas import RequestContext, ShippingCostInput, ProductLookupInput
from app.services.orders import OrderService
from app.services.shipping import calculate_shipping_cost
from app.services.products import ProductCatalog


def build_tools(
    orders: OrderService,
    catalog: ProductCatalog,
    context: RequestContext,
) -> list[BaseTool]:
    # Closures bind the trusted user's ID at tool construction time.
    @tool
    def get_order_status(order_id: str) -> str:
        """Get the current status of one of the authenticated customer's orders."""
        order = orders.get_for_customer(order_id, context.user_id)
        return (
            f"Order {order_id.upper()} status: {order['status']}. "
            f"Estimated delivery: {order['estimated_delivery']}."
        )

    @tool
    def get_order_package_weight(order_id: str) -> str:
        """Get package weight for an order owned by the authenticated customer."""
        order = orders.get_for_customer(order_id, context.user_id)
        return f"Package weight for order {order_id.upper()}: {order['weight_kg']} kg."

    def estimate_shipping_cost(weight_kg: float, speed: str) -> str:
        price = calculate_shipping_cost(weight_kg, speed)
        return f"Estimated {speed} shipping for {weight_kg} kg: ${price:.2f}."

    async def get_product_details(product_id: int) -> str:
        return await catalog.get_details(product_id)

    shipping_tool = StructuredTool.from_function(
        func=estimate_shipping_cost,
        name="estimate_shipping_cost",
        description="Estimate standard or express shipping from package weight in kg.",
        args_schema=ShippingCostInput,
    )
    product_tool = StructuredTool.from_function(
        coroutine=get_product_details,
        name="get_product_details",
        description="Look up current product title, price and stock from product ID.",
        args_schema=ProductLookupInput,
    )
    return [get_order_status, get_order_package_weight, shipping_tool, product_tool]
