"""Classify customer requests and resolve user-supplied order references."""
import re
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from app.schemas import RequestRoute

ROUTER_PROMPT = """Classify the customer's latest request.
shipping_upgrade: wants to change an EXISTING order to express shipping.
general: order status, product facts, standalone shipping quotes, other questions.
Use conversation history only to interpret follow-ups.
Never invent an order ID. Do not calculate prices or approve eligibility.
"""


def extract_order_ids(text: str) -> set[str]:
    return set(re.findall(r"\bORD-\d{3}\b", text.upper()))


def resolve_order_id(question: str, history: list[BaseMessage]) -> str | None:
    """Prefer the current customer message, else the latest unambiguous past one."""
    current = extract_order_ids(question)
    if current:
        return next(iter(current)) if len(current) == 1 else None

    for message in reversed(history):
        if isinstance(message, HumanMessage) and isinstance(message.content, str):
            matches = extract_order_ids(message.content)
            if matches:
                return next(iter(matches)) if len(matches) == 1 else None
    return None


async def classify_request(router, question: str, history: list[BaseMessage]) -> RequestRoute:
    return await router.ainvoke([
        SystemMessage(content=ROUTER_PROMPT),
        *history,
        HumanMessage(content=question),
    ])
