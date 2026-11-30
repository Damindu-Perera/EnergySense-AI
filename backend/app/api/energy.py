from fastapi import APIRouter, HTTPException

from backend.app.schemas.energy import EnergySummaryResponse
from backend.app.services.energy_service import EnergyService


router = APIRouter(
    prefix="/energy",
    tags=["Energy"],
)


@router.get(
    "/current",
    response_model=EnergySummaryResponse,
)
def get_current_energy():
    """Get the current energy consumption summary."""

    service = EnergyService()

    try:
        summary = service.get_current_power_summary(
            lookback="-24h",
        )

        return summary

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve energy data.",
        ) from exc

    finally:
        service.close()