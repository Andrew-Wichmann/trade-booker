from decimal import Decimal
import os
import httpx
from urllib.parse import urljoin

from tradebooker_contracts.mantis.schemas import MarginRequest, MarginResponse

MANTIS_API_URL = os.environ["MANTIS_API_URL"]


def calculate_margin(symbol: str, quantity: float) -> MarginResponse:
    response = httpx.post(
        urljoin(MANTIS_API_URL, "margin"),
        json=MarginRequest(symbol=symbol, quantity=quantity).model_dump(),
    )
    response.raise_for_status()
    return MarginResponse.model_validate(response.json())
