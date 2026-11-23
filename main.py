"""CLI entry point: initialize and reuse dependencies, then run the chat loop."""
import asyncio
import logging
import os
import httpx
from app.config import load_settings
from app.schemas import RequestContext
from app.services.orders import OrderService
from app.services.products import ProductCatalog
from app.memory import ConversationStore
from app.assistant import SmartAssistant


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    settings = load_settings()
    memory = ConversationStore(settings.database_url, settings.chat_table)
    await memory.setup()

    # Local demo only: real identity must come from verified authentication.
    context = RequestContext(user_id="customer-2")
    conversation_id = os.getenv("CONVERSATION_ID")
    if not conversation_id:
        conversation_id = await memory.create(context.user_id)

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(8.0, connect=3.0)
    ) as http_client:
        catalog = ProductCatalog(http_client, settings.product_api_url)
        assistant = SmartAssistant(settings, OrderService(), catalog, memory)

        print("Conversation ID:", conversation_id)
        print("Type 'exit' to quit.\n")
        while True:
            question = input("Customer: ").strip()
            if question.lower() == "exit":
                break
            if not question:
                continue
            try:
                answer = await assistant.chat(context, conversation_id, question)
            except PermissionError:
                print("Assistant: Conversation access denied.")
                continue
            except Exception:
                logging.getLogger(__name__).exception("request_failed")
                print("Assistant: Service temporarily unavailable.")
                continue
            print("Assistant:", answer, "\n")


if __name__ == "__main__":
    asyncio.run(main())
