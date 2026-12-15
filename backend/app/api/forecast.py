
"""API endpoints for energy forecasting."""

from fastapi import APIRouter, HTTPException

from backend.app.schemas.forecast import EnergyForecastResponse
from backend.app.services.forecasting_service import (
    ForecastModelUnavailableError,
    ForecastingService,
    InsufficientForecastDataError,
)


router = APIRouter(
    prefix="/forecast",
    tags=["Forecasting"],
)


@router.get(
    "/next-hour",
    response_model=EnergyForecastResponse,
)
def get_next_hour_forecast():
    """Predict household energy consumption for the next hour."""

    service = ForecastingService()

    try:
        return service.get_next_hour_forecast()

    except ForecastModelUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except InsufficientForecastDataError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to generate the energy forecast.",
        ) from exc

    finally:
        service.close()
