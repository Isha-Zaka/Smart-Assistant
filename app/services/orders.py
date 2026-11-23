"""Demo order repository. Replace this with an authorized data source later."""

ORDER_DATA = {
    "ORD-101": {
        "owner_id": "customer-1",
        "status": "Shipped",
        "estimated_delivery": "2 business days",
        "weight_kg": 2.5,
    },
    "ORD-102": {
        "owner_id": "customer-2",
        "status": "Processing",
        "estimated_delivery": "Not available yet",
        "weight_kg": 3.0,
    },
}


class OrderService:
    def get_for_customer(self, order_id: str, user_id: str) -> dict:
        order = ORDER_DATA.get(order_id.strip().upper())
        if order is None or order["owner_id"] != user_id:
            raise PermissionError("Order not found or access denied")
        return order
