import asyncio
import logging

import httpx
from pydantic import ValidationError

from app.schemas.exchange import SharedTrip

logger = logging.getLogger("app")

TIMEOUT_SECONDS = 5
MAX_ITEMS = 100


class PartnerUnavailable(Exception):
    """The partner API did not answer, or answered with something unusable."""


async def fetch_partner_trips(url: str) -> list[SharedTrip]:
    try:
        # httpx limits each phase separately; asyncio.timeout caps the whole call.
        async with asyncio.timeout(TIMEOUT_SECONDS):
            async with httpx.AsyncClient(follow_redirects=True, timeout=TIMEOUT_SECONDS) as client:
                resp = await client.get(url, headers={"Accept": "application/json"})
                resp.raise_for_status()
                data = resp.json()
    except (httpx.HTTPError, httpx.InvalidURL, TimeoutError, ValueError) as exc:
        logger.warning("Partner API request failed: %s: %s", type(exc).__name__, exc)
        raise PartnerUnavailable from exc

    if not isinstance(data, list):
        logger.warning("Partner API returned %s instead of a list", type(data).__name__)
        raise PartnerUnavailable

    trips = []
    for item in data[:MAX_ITEMS]:
        try:
            trips.append(SharedTrip.model_validate(item))
        except ValidationError as exc:
            # One broken item should not hide the rest.
            logger.warning("Skipped an invalid partner item: %s", exc)
    return trips
