"""JSON contract shared with the partner application."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SharedTrip(BaseModel):
    """One item of the common format. Both applications return a list of these."""

    id: str
    name: str = Field(min_length=1)
    description: str | None = None
    image_url: str | None = None
    url: str | None = None

    # The partner may use numeric ids and send extra fields.
    model_config = ConfigDict(coerce_numbers_to_str=True, extra="ignore")

    @field_validator("image_url", "url")
    @classmethod
    def only_http_links(cls, value: str | None) -> str | None:
        # These values end up in href/src, so "javascript:" etc. must not pass.
        if value and value.lower().startswith(("http://", "https://")):
            return value
        return None


class PartnerTripsResponse(BaseModel):
    source: str
    status: Literal["ok", "unavailable", "not_configured"]
    items: list[SharedTrip]
