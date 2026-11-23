"""Execute only registered model-requested tools; report errors safely."""
import logging
import httpx
from pydantic import ValidationError
from langchain_core.messages import ToolMessage
from langchain_core.tools import BaseTool
from app.services.products import ProductAPIError

logger = logging.getLogger(__name__)


async def execute_tool_call(
    tool_call: dict,
    tool_registry: dict[str, BaseTool],
) -> ToolMessage:
    name = tool_call["name"]
    status = "success"

    try:
        selected_tool = tool_registry.get(name)
        if selected_tool is None:
            raise ValueError("Unknown tool")
        result = await selected_tool.ainvoke(tool_call["args"])

    except PermissionError:
        status, result = "error", "Order not found or access denied."
    except (ValidationError, ValueError, TypeError):
        status, result = "error", "Invalid or unsupported tool request."
    except (httpx.HTTPError, ProductAPIError):
        status, result = "error", "Product service unavailable."

    logger.info("tool=%s status=%s", name, status)
    return ToolMessage(
        content=str(result),
        tool_call_id=tool_call["id"],
        status=status,
    )
