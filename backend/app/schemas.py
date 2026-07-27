"""
Pydantic schemas used for request validation and API responses.
"""
from __future__ import annotations

import datetime as dt
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import CustomerType, FormatPremium


# ---------------------------------------------------------------------------
# Screening
# ---------------------------------------------------------------------------
class ScreeningBase(BaseModel):
    screening_code: str = Field(..., min_length=1, max_length=32)
    show_date: dt.date
    show_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    genre: str = Field(..., min_length=1, max_length=64)
    screen_name: str = Field(..., min_length=1, max_length=64)
    film_title: str = Field(..., min_length=1, max_length=128)
    seat_capacity: int = Field(..., gt=0)
    tickets_sold: int = Field(..., ge=0)
    gross_revenue: float = Field(..., ge=0)
    budgeted_revenue: float = Field(..., ge=0)
    avg_ticket_price: float = Field(..., ge=0)
    customer_type: CustomerType
    format_premium: FormatPremium
    notes: Optional[str] = None

    @field_validator("tickets_sold")
    @classmethod
    def tickets_not_exceed_capacity(cls, v: int, info) -> int:
        capacity = info.data.get("seat_capacity")
        if capacity is not None and v > capacity:
            raise ValueError("tickets_sold cannot exceed seat_capacity")
        return v


class ScreeningCreate(ScreeningBase):
    pass


class ScreeningUpdate(BaseModel):
    show_date: Optional[dt.date] = None
    show_time: Optional[str] = Field(None, pattern=r"^\d{2}:\d{2}$")
    genre: Optional[str] = None
    screen_name: Optional[str] = None
    film_title: Optional[str] = None
    seat_capacity: Optional[int] = Field(None, gt=0)
    tickets_sold: Optional[int] = Field(None, ge=0)
    gross_revenue: Optional[float] = Field(None, ge=0)
    budgeted_revenue: Optional[float] = Field(None, ge=0)
    avg_ticket_price: Optional[float] = Field(None, ge=0)
    customer_type: Optional[CustomerType] = None
    format_premium: Optional[FormatPremium] = None
    notes: Optional[str] = None


class ScreeningOut(ScreeningBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    occupancy_pct: float
    revenue_variance: float
    estimated_concession_revenue: float


# ---------------------------------------------------------------------------
# Executive summary
# ---------------------------------------------------------------------------
class ExecutiveSummary(BaseModel):
    total_screenings_logged: int
    total_tickets_sold: int
    total_box_office_revenue: float
    total_budgeted_revenue: float
    revenue_variance: float
    avg_screen_occupancy_pct: float
    avg_revenue_per_screening: float
    estimated_concession_revenue: float
    best_performing_genre: Optional[str]
    membership_screenings_count: int


# ---------------------------------------------------------------------------
# Genre monthly rollup
# ---------------------------------------------------------------------------
class GenreMonthlyRow(BaseModel):
    month: str
    genre: str
    screenings: int
    tickets_sold: int
    gross_revenue: float
    budgeted_revenue: float
    avg_occupancy_pct: float
    avg_ticket_price: float
    estimated_concession_revenue: float


# ---------------------------------------------------------------------------
# Scenario model
# ---------------------------------------------------------------------------
class ScenarioInput(BaseModel):
    annual_screenings: int = Field(..., gt=0)
    avg_seat_capacity: int = Field(..., gt=0)
    current_occupancy_pct: float = Field(..., ge=0, le=1)
    target_occupancy_pct: float = Field(..., ge=0, le=1)
    avg_ticket_price: float = Field(..., ge=0)
    concession_revenue_ratio: float = Field(..., ge=0, le=1)
    annual_fixed_costs: float = Field(..., ge=0)
    film_hire_ratio: float = Field(..., ge=0, le=1)


class ScenarioOutput(BaseModel):
    annual_tickets_current: int
    annual_tickets_target: int
    box_office_revenue_current: float
    box_office_revenue_target: float
    revenue_uplift: float
    concession_revenue_current: float
    concession_revenue_target: float
    film_hire_cost_current: float
    film_hire_cost_target: float
    gross_profit_current: float
    gross_profit_target: float
    gross_profit_uplift: float
