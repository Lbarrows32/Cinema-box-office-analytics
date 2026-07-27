"""
Scenario modelling service.

Recreates the Scenario_Model worksheet, which lets management compare a
"current" occupancy scenario against a "target" occupancy scenario and see
the resulting revenue, concession income, film-hire cost and gross profit
impact.

Cell mapping (Scenario_Model sheet):
    C15 Annual Tickets (current)          = ROUNDUP(C6*C7*C8, 0)
    C16 Annual Tickets (target)           = ROUNDUP(C6*C7*C9, 0)
    C17 Box Office Revenue - Current      = C15*C10
    C18 Box Office Revenue - Target       = C16*C10
    C19 Revenue Uplift                    = C18-C17
    C20 Concession Revenue - Current      = C17*C11
    C21 Film Hire Cost - Current          = C17*C13
    C22 Gross Profit - Current            = C17+C20-C21-C12
    C23 Gross Profit - Target             = C18 + C16*C11 - C18*C13 - C12

NOTE on a spreadsheet inconsistency (see docs/ASSUMPTIONS.md):
    The original C23 formula multiplies *ticket count* (C16) by the
    concession ratio (C11) instead of *target box-office revenue* (C18),
    which is inconsistent with how the "current" scenario computes
    concession revenue in C20 (revenue-based). This service uses the
    revenue-based formula consistently for both scenarios, since that is
    the more defensible calculation and matches C20's own logic.
"""
from __future__ import annotations

import math

from app.schemas import ScenarioInput, ScenarioOutput


def run_scenario(payload: ScenarioInput) -> ScenarioOutput:
    annual_tickets_current = math.ceil(
        payload.annual_screenings * payload.avg_seat_capacity * payload.current_occupancy_pct
    )
    annual_tickets_target = math.ceil(
        payload.annual_screenings * payload.avg_seat_capacity * payload.target_occupancy_pct
    )

    box_office_current = annual_tickets_current * payload.avg_ticket_price
    box_office_target = annual_tickets_target * payload.avg_ticket_price
    revenue_uplift = box_office_target - box_office_current

    concession_current = box_office_current * payload.concession_revenue_ratio
    concession_target = box_office_target * payload.concession_revenue_ratio

    film_hire_current = box_office_current * payload.film_hire_ratio
    film_hire_target = box_office_target * payload.film_hire_ratio

    gross_profit_current = (
        box_office_current
        + concession_current
        - film_hire_current
        - payload.annual_fixed_costs
    )
    gross_profit_target = (
        box_office_target
        + concession_target
        - film_hire_target
        - payload.annual_fixed_costs
    )

    return ScenarioOutput(
        annual_tickets_current=annual_tickets_current,
        annual_tickets_target=annual_tickets_target,
        box_office_revenue_current=round(box_office_current, 2),
        box_office_revenue_target=round(box_office_target, 2),
        revenue_uplift=round(revenue_uplift, 2),
        concession_revenue_current=round(concession_current, 2),
        concession_revenue_target=round(concession_target, 2),
        film_hire_cost_current=round(film_hire_current, 2),
        film_hire_cost_target=round(film_hire_target, 2),
        gross_profit_current=round(gross_profit_current, 2),
        gross_profit_target=round(gross_profit_target, 2),
        gross_profit_uplift=round(gross_profit_target - gross_profit_current, 2),
    )
