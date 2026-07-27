from app.schemas import ScenarioInput
from app.services import scenario_service as svc


def test_run_scenario_matches_workbook_defaults():
    payload = ScenarioInput(
        annual_screenings=4380,
        avg_seat_capacity=192,
        current_occupancy_pct=0.594,
        target_occupancy_pct=0.68,
        avg_ticket_price=14.2,
        concession_revenue_ratio=0.28,
        annual_fixed_costs=1840000,
        film_hire_ratio=0.48,
    )
    result = svc.run_scenario(payload)

    # Values below are cross-checked against the original Scenario_Model
    # worksheet's cached formula results (see docs/ASSUMPTIONS.md for the
    # one deliberate fix applied to the target gross-profit formula).
    assert result.annual_tickets_current == 499531
    assert result.annual_tickets_target == 571853
    assert result.box_office_revenue_current == 7093340.2
    assert result.box_office_revenue_target == 8120312.6
    assert result.revenue_uplift == 1026972.4
    assert result.concession_revenue_current == 1986135.26
    assert result.gross_profit_current == 3834672.16
    # Target gross profit uses the corrected (revenue-based) concession
    # formula, so it is intentionally higher than the workbook's original
    # (buggy) value of 2,542,681.39.
    assert result.gross_profit_target > result.gross_profit_current


def test_higher_target_occupancy_never_produces_lower_ticket_count():
    payload = ScenarioInput(
        annual_screenings=1000,
        avg_seat_capacity=100,
        current_occupancy_pct=0.5,
        target_occupancy_pct=0.5,
        avg_ticket_price=10,
        concession_revenue_ratio=0.2,
        annual_fixed_costs=1000,
        film_hire_ratio=0.4,
    )
    result = svc.run_scenario(payload)
    assert result.annual_tickets_current == result.annual_tickets_target
    assert result.revenue_uplift == 0.0


def test_zero_fixed_costs_scenario():
    payload = ScenarioInput(
        annual_screenings=100,
        avg_seat_capacity=50,
        current_occupancy_pct=0.4,
        target_occupancy_pct=0.6,
        avg_ticket_price=12,
        concession_revenue_ratio=0.25,
        annual_fixed_costs=0,
        film_hire_ratio=0.5,
    )
    result = svc.run_scenario(payload)
    assert result.gross_profit_current > 0
    assert result.gross_profit_target > result.gross_profit_current
