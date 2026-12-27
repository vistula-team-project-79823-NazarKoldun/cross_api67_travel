"""Endpoints of the cross-application integration. None of them needs a login."""
import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.clients.partner_client import PartnerUnavailable, fetch_partner_trips
from app.core.config.config import settings
from app.core.deps import get_project_service
from app.model.travelproject import TravelProject
from app.schemas.exchange import PartnerTripsResponse, SharedTrip
from app.service.project_service import ProjectService

router = APIRouter(tags=["exchange"])


def to_shared(project: TravelProject) -> SharedTrip:
    site = settings.SITE_URL.rstrip("/")
    return SharedTrip(
        id=str(project.id),
        name=project.name,
        description=project.description,
        image_url=project.cover_url,
        url=f"{site}/explore#{project.id}" if site else None,
    )


# Only local data here, never the partner's: otherwise the two applications
# would call each other in a loop.
@router.get("/public/trips", response_model=list[SharedTrip])
async def list_public_trips(
    project_service: ProjectService = Depends(get_project_service),
):
    return [to_shared(p) for p in await project_service.list_public()]


@router.get("/public/trips/{trip_id}", response_model=SharedTrip)
async def get_public_trip(
    trip_id: uuid.UUID,
    project_service: ProjectService = Depends(get_project_service),
):
    try:
        return to_shared(await project_service.get_public(trip_id))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/partner/trips", response_model=PartnerTripsResponse)
async def list_partner_trips():
    """Always 200: an unavailable partner is a normal state, not our error."""
    source = settings.PARTNER_NAME
    if not settings.PARTNER_API_URL:
        return PartnerTripsResponse(source=source, status="not_configured", items=[])
    try:
        items = await fetch_partner_trips(settings.PARTNER_API_URL)
    except PartnerUnavailable:
        return PartnerTripsResponse(source=source, status="unavailable", items=[])
    return PartnerTripsResponse(source=source, status="ok", items=items)
