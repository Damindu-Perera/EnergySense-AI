
from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.forecast import (
    EnergyForecastResponse,
    MultiHorizonForecastResponse,
)
from backend.app.services.forecasting_service import (
    ForecastModelUnavailableError,
    ForecastingService,
    InsufficientForecastDataError,
)

router = APIRouter(
    prefix="/forecast",
    tags=["Forecast"],
)


@router.get(
    "/next-hour",
    response_model=EnergyForecastResponse,
)
def get_next_hour_forecast():
    service = ForecastingService()

    try:
        return service.get_next_hour_forecast()

    except (
        ForecastModelUnavailableError,
        InsufficientForecastDataError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    finally:
        service.close()


def generate_forecast(horizon: int):
    service = ForecastingService()

    try:
        return service.get_multi_horizon_forecast(horizon=horizon)

    except (
        ForecastModelUnavailableError,
        InsufficientForecastDataError,
    ) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    finally:
        service.close()


@router.get(
    "/next-24-hours",
    response_model=MultiHorizonForecastResponse,
)
def get_next_24_hours_forecast():
    return generate_forecast(24)


@router.get(
    "/next-7-days",
    response_model=MultiHorizonForecastResponse,
)
def get_next_7_days_forecast():
    return generate_forecast(168)


@router.get(
    "/next-30-days",
    response_model=MultiHorizonForecastResponse,
)
def get_next_30_days_forecast():
    return generate_forecast(720)
