# Smart Assistant 

It uses LangChain tool calls (no agent framework), a model-based router, Python-enforced upgrade estimates, HTTPX for product lookup, and PostgreSQL conversation history.

## Requirements

- Python 3.11+
- Running PostgreSQL database
- OpenAI API key

## Setup

1. Create and activate a Python virtual environment.
2. `python -m pip install -r requirements.txt`
3. `cp .env.example .env`; fill in `OPENAI_API_KEY` and `DATABASE_URL`.
4. Create the database named by `DATABASE_URL` if it does not exist. The database account needs permission to create tables in the selected schema.
5. `python main.py`
6. Keep the displayed conversation UUID. Set `CONVERSATION_ID` in `.env` to resume it as the same demo customer on a later run.

## Demo dialogue

```
Customer: Where is my order ORD-102?
Customer: Can I upgrade it to express shipping?
```

`ORD-102` belongs to the simulated user `customer-2` and is Processing; the upgrade estimate is $21.00. `ORD-101` belongs to `customer-1`, so the simulated user is not allowed to read it.

## Modules

- `config.py`: read/validate configuration at start
- `schemas.py`: Pydantic input/output models and request context
- `services/orders.py`: sample order data + ownership checks
- `services/shipping.py`: shared shipping calculation
- `services/products.py`: HTTP client + bounded retry + response validation
- `tools.py`: per-request LangChain tools wrapping services
- `executor.py`: tool registry dispatch and safe errors
- `routing.py`: structured-output request classification and order references
- `workflows.py`: Python-enforced estimate-only upgrade workflow
- `memory.py`: PostgreSQL chat messages and conversation ownership
- `assistant.py`: model routing and non-agent tool loop
- `main.py`: composition root + interactive CLI

## Tests

Run `python -m pytest -q`. Unit tests focus on business-rule enforcement and request reference resolution, not exact LLM wording.
