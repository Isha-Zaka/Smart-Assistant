"""Conversation ownership and persistent LangChain messages in PostgreSQL."""
from uuid import uuid4
import psycopg
from langchain_core.messages import BaseMessage
from langchain_postgres import PostgresChatMessageHistory


class ConversationStore:
    def __init__(self, database_url: str, table_name: str = "chat_history"):
        self.database_url = database_url
        self.table_name = table_name

    async def setup(self) -> None:
        async with await psycopg.AsyncConnection.connect(self.database_url) as conn:
            await PostgresChatMessageHistory.acreate_tables(conn, self.table_name)
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    session_id UUID PRIMARY KEY,
                    owner_id TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)

    async def create(self, owner_id: str) -> str:
        conversation_id = str(uuid4())
        async with await psycopg.AsyncConnection.connect(self.database_url) as conn:
            await conn.execute(
                "INSERT INTO conversations (session_id, owner_id) VALUES (%s, %s)",
                (conversation_id, owner_id),
            )
        return conversation_id

    @staticmethod
    async def _check_access(conn, conversation_id: str, owner_id: str) -> None:
        cur = await conn.execute(
            "SELECT 1 FROM conversations WHERE session_id=%s AND owner_id=%s",
            (conversation_id, owner_id),
        )
        if await cur.fetchone() is None:
            raise PermissionError("Conversation not found or access denied")

    async def load(self, conversation_id: str, owner_id: str) -> list[BaseMessage]:
        async with await psycopg.AsyncConnection.connect(self.database_url) as conn:
            await self._check_access(conn, conversation_id, owner_id)
            store = PostgresChatMessageHistory(
                self.table_name, conversation_id, async_connection=conn
            )
            return await store.aget_messages()

    async def append(
        self, conversation_id: str, owner_id: str, messages: list[BaseMessage]
    ) -> None:
        async with await psycopg.AsyncConnection.connect(self.database_url) as conn:
            await self._check_access(conn, conversation_id, owner_id)
            store = PostgresChatMessageHistory(
                self.table_name, conversation_id, async_connection=conn
            )
            await store.aadd_messages(messages)
