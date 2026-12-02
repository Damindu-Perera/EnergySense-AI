
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.energy import (
    EnergyHistoryResponse,
    EnergySummaryResponse,
)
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


@router.get(
    "/history",
    response_model=EnergyHistoryResponse,
)
def get_energy_history(
    start: Literal["-1h", "-24h", "-7d", "-30d"] = Query(
        default="-24h",
        description="Historical time range.",
    ),
    window: Literal["15m", "1h", "6h", "1d"] = Query(
        default="1h",
        description="Energy aggregation interval.",
    ),
    device_id: Optional[str] = Query(
        default=None,
        min_length=1,
        max_length=64,
        pattern=r"^[A-Za-z0-9_-]+$",
        description="Optional device identifier.",
    ),
):
    """Get aggregated historical energy consumption."""

    service = EnergyService()

    try:
        records = service.get_energy_history(
            start=start,
            window=window,
            device_id=device_id,
        )

        return {
            "start": start,
            "window": window,
            "device_id": device_id,
            "records": records,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve historical energy data.",
        ) from exc

    finally:
        service.close()
