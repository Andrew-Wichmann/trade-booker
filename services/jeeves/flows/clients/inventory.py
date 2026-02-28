import os
import httpx
from urllib.parse import urljoin

from tradebooker_contracts.inventory.schemas import BookResponse, PositionsResponse

INVENTORY_API_URL = os.environ["INVENTORY_API_URL"]


def get_client_book(client_id: str) -> list[BookResponse]:
    response = httpx.get(urljoin(INVENTORY_API_URL, f"positions/{client_id}"))
    response.raise_for_status()
    return PositionsResponse.model_validate(response.json()).positions
