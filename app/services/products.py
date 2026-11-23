"""Product catalog client: HTTP, retry, response validation."""
import asyncio
import httpx
from pydantic import ValidationError
from app.schemas import ProductAPIResponse


class ProductAPIError(Exception):
    pass


class ProductCatalog:
    RETRYABLE = {429, 502, 503, 504}

    def __init__(self, client: httpx.AsyncClient, base_url: str):
        self.client = client
        self.base_url = base_url.rstrip("/")

    async def get_details(self, product_id: int) -> str:
        url = f"{self.base_url}/products/{product_id}"

        for attempt in range(1, 4):
            try:
                response = await self.client.get(url)
                response.raise_for_status()

                try:
                    payload = response.json()
                    product = ProductAPIResponse.model_validate(payload)
                except (ValueError, ValidationError) as exc:
                    raise ProductAPIError("Invalid product data") from exc

                if product.id != product_id:
                    raise ProductAPIError("Unexpected product ID")

                return (
                    f"Product {product.id}: {product.title}. "
                    f"Price: ${product.price:.2f}. "
                    f"Units in stock: {product.stock}."
                )

            except httpx.HTTPStatusError as exc:
                code = exc.response.status_code
                if code == 404:
                    return f"Product {product_id} was not found."
                if code not in self.RETRYABLE or attempt == 3:
                    raise
            except (httpx.TimeoutException, httpx.ConnectError):
                if attempt == 3:
                    raise

            # Only retry selected temporary failures. The client is reused.
            await asyncio.sleep(0.5 * 2 ** (attempt - 1))

        raise ProductAPIError("Product lookup failed")
