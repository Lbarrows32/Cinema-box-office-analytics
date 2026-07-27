"""
API routes for the revenue scenario planner.
"""
from __future__ import annotations

from fastapi import APIRouter

from app.config import settings
from app.schemas import ScenarioInput, ScenarioOutput
from app.services import scenario_service as svc

router = APIRouter(prefix="/scenario", tags=["Scenario Model"])


@router.get("/defaults", response_model=ScenarioInput)
def scenario_defaults():
    """Returns the default assumptions taken from the original workbook."""
    return ScenarioInput(
        annual_screenings=settings.default_annual_screenings,
        avg_seat_capacity=settings.default_avg_seat_capacity,
        current_occupancy_pct=settings.default_current_occupancy,
        target_occupancy_pct=settings.default_target_occupancy,
        avg_ticket_price=settings.default_avg_ticket_price,
        concession_revenue_ratio=settings.concession_revenue_ratio,
        annual_fixed_costs=settings.default_annual_fixed_costs,
        film_hire_ratio=settings.default_film_hire_ratio,
    )


@router.post("/run", response_model=ScenarioOutput)
def run_scenario(payload: ScenarioInput):
    return svc.run_scenario(payload)
