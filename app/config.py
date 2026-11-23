"""Read application settings once at startup."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    database_url: str
    model_name: str
    max_tool_rounds: int = 3
    max_calls_per_round: int = 4
    product_api_url: str = "https://dummyjson.com"
    chat_table: str = "chat_history"


def load_settings() -> Settings:
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is missing")
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is missing")
    return Settings(
        database_url=database_url,
        model_name=os.getenv("MODEL_NAME", "gpt-4.1-mini"),
    )
