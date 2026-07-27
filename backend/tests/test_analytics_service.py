import datetime as dt

from app.models import CustomerType
from app.services import analytics_service as svc
from tests.conftest import make_screening


def test_executive_summary_empty(db_session):
    result = svc.get_executive_summary(db_session)
    assert result.total_screenings_logged == 0
    assert result.total_tickets_sold == 0
    assert result.best_performing_genre is None


def test_executive_summary_basic_aggregation(db_session):
    make_screening(
        db_session, code="A1", genre="Comedy", screen="Screen 1",
        capacity=100, tickets=50, revenue=1000.0, budget=900.0,
        ticket_price=20.0,
    )
    make_screening(
        db_session, code="A2", genre="Drama", screen="Screen 1",
        capacity=100, tickets=80, revenue=2000.0, budget=1800.0,
        ticket_price=25.0, customer_type=CustomerType.MEMBER,
    )

    summary = svc.get_executive_summary(db_session)

    assert summary.total_screenings_logged == 2
    assert summary.total_tickets_sold == 130
    assert summary.total_box_office_revenue == 3000.0
    assert summary.total_budgeted_revenue == 2700.0
    assert summary.revenue_variance == 300.0
    # occupancy = average(50/100, 80/100) = 0.65
    assert summary.avg_screen_occupancy_pct == 0.65
    assert summary.avg_revenue_per_screening == 1500.0
    # concession = 3000 * 0.28
    assert summary.estimated_concession_revenue == 840.0
    assert summary.best_performing_genre == "Drama"  # higher revenue
    assert summary.membership_screenings_count == 1


def test_genre_monthly_rollup_groups_by_month_and_genre(db_session):
    make_screening(
        db_session, code="B1", genre="Comedy", screen="Screen 1",
        capacity=100, tickets=40, revenue=800.0, budget=750.0,
        ticket_price=20.0, show_date=dt.date(2024, 1, 5),
    )
    make_screening(
        db_session, code="B2", genre="Comedy", screen="Screen 1",
        capacity=100, tickets=60, revenue=1200.0, budget=1100.0,
        ticket_price=20.0, show_date=dt.date(2024, 1, 20),
    )
    make_screening(
        db_session, code="B3", genre="Drama", screen="Screen 1",
        capacity=100, tickets=30, revenue=750.0, budget=700.0,
        ticket_price=25.0, show_date=dt.date(2024, 2, 1),
    )

    rows = svc.get_genre_monthly_rollup(db_session)
    assert len(rows) == 2

    jan_comedy = next(r for r in rows if r.month == "2024-01" and r.genre == "Comedy")
    assert jan_comedy.screenings == 2
    assert jan_comedy.tickets_sold == 100
    assert jan_comedy.gross_revenue == 2000.0
    assert jan_comedy.estimated_concession_revenue == 560.0  # 2000 * 0.28

    feb_drama = next(r for r in rows if r.month == "2024-02" and r.genre == "Drama")
    assert feb_drama.screenings == 1
    assert feb_drama.tickets_sold == 30


def test_monthly_revenue_trend(db_session):
    make_screening(
        db_session, code="C1", genre="Action", screen="Screen 1",
        capacity=100, tickets=40, revenue=800.0, budget=750.0,
        ticket_price=20.0, show_date=dt.date(2024, 3, 10),
    )
    trend = svc.get_monthly_revenue_trend(db_session)
    assert trend == [{"month": "2024-03", "ticket_revenue": 800.0, "budget": 750.0}]
