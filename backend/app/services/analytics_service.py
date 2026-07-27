"""
Analytics service.

This module re-implements, in code, the two reporting worksheets found in
the original spreadsheet:

* Executive_Summary  -> `get_executive_summary()`
* Genre_Monthly       -> `get_genre_monthly_rollup()`

Every calculation below documents the exact spreadsheet formula/cell it
replaces, so the mapping between workbook and code stays auditable.
"""
from __future__ import annotations

import logging
from collections import defaultdict
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import CustomerType, Genre, Screening
from app.schemas import ExecutiveSummary, GenreMonthlyRow

logger = logging.getLogger(__name__)


def _all_screenings(db: Session) -> List[Screening]:
    return list(db.execute(select(Screening)).scalars().all())


def get_executive_summary(db: Session) -> ExecutiveSummary:
    """
    Recreates the Executive_Summary worksheet.

    Cell mapping (Screening_Log!A2:O121 is the source range):
        C6  Total Screenings Logged        = COUNTA(A2:A121)
        C7  Total Tickets Sold             = SUM(H2:H121)
        C8  Total Box Office Revenue       = SUM(I2:I121)
        D8  Budget                         = SUM(J2:J121)
        E8  Variance                       = C7 - D7  (kept as-is; see
                                              docs/ASSUMPTIONS.md for the
                                              note on this being ticket
                                              counts rather than revenue
                                              in the original sheet)
        C9  Avg Screen Occupancy %         = AVERAGE(K2:K121)
        C10 Avg Revenue per Screening      = AVERAGE(I2:I121)
        C11 Concession Revenue (est.)      = SUM(I2:I121) * 0.28
        C12 Best Performing Genre          = INDEX/MATCH on MAX(I2:I121)
        C13 Memberships / Loyalty Cards    = COUNTIF(M2:M121, "Member")
    """
    screenings = _all_screenings(db)

    total_screenings = len(screenings)
    total_tickets = sum(s.tickets_sold for s in screenings)
    total_revenue = sum(s.gross_revenue for s in screenings)
    total_budget = sum(s.budgeted_revenue for s in screenings)

    avg_occupancy = (
        sum(s.occupancy_pct for s in screenings) / total_screenings
        if total_screenings
        else 0.0
    )
    avg_revenue_per_screening = total_revenue / total_screenings if total_screenings else 0.0
    concession_revenue = total_revenue * settings.concession_revenue_ratio

    best_genre: Optional[str] = None
    if screenings:
        best = max(screenings, key=lambda s: s.gross_revenue)
        best_genre = best.genre.name

    membership_count = sum(
        1 for s in screenings if s.customer_type == CustomerType.MEMBER
    )

    return ExecutiveSummary(
        total_screenings_logged=total_screenings,
        total_tickets_sold=total_tickets,
        total_box_office_revenue=round(total_revenue, 2),
        total_budgeted_revenue=round(total_budget, 2),
        revenue_variance=round(total_revenue - total_budget, 2),
        avg_screen_occupancy_pct=round(avg_occupancy, 4),
        avg_revenue_per_screening=round(avg_revenue_per_screening, 2),
        estimated_concession_revenue=round(concession_revenue, 2),
        best_performing_genre=best_genre,
        membership_screenings_count=membership_count,
    )


def get_genre_monthly_rollup(db: Session) -> List[GenreMonthlyRow]:
    """
    Recreates the Genre_Monthly worksheet by grouping Screening_Log rows
    by (Month, Genre) and aggregating:

        Screenings          = COUNT of rows in group
        Tickets Sold         = SUM(Tickets Sold)
        Gross Revenue         = SUM(Gross Revenue)
        Budget                = SUM(Budgeted Revenue)
        Avg Occupancy %      = AVERAGE(Occupancy %)
        Avg Ticket Price     = AVERAGE(Avg Ticket Price)
        Concession Revenue   = Gross Revenue * concession_revenue_ratio

    Rows are returned sorted by month then genre for stable, readable
    output (the original sheet is manually curated in a similar order).
    """
    screenings = _all_screenings(db)

    groups: dict[tuple[str, str], list[Screening]] = defaultdict(list)
    for s in screenings:
        month_key = s.show_date.strftime("%Y-%m")
        groups[(month_key, s.genre.name)].append(s)

    rows: List[GenreMonthlyRow] = []
    for (month, genre_name), items in sorted(groups.items()):
        screenings_count = len(items)
        tickets_sold = sum(i.tickets_sold for i in items)
        gross_revenue = sum(i.gross_revenue for i in items)
        budgeted_revenue = sum(i.budgeted_revenue for i in items)
        avg_occupancy = sum(i.occupancy_pct for i in items) / screenings_count
        avg_ticket_price = sum(i.avg_ticket_price for i in items) / screenings_count
        concession_revenue = gross_revenue * settings.concession_revenue_ratio

        rows.append(
            GenreMonthlyRow(
                month=month,
                genre=genre_name,
                screenings=screenings_count,
                tickets_sold=tickets_sold,
                gross_revenue=round(gross_revenue, 2),
                budgeted_revenue=round(budgeted_revenue, 2),
                avg_occupancy_pct=round(avg_occupancy, 4),
                avg_ticket_price=round(avg_ticket_price, 2),
                estimated_concession_revenue=round(concession_revenue, 2),
            )
        )

    return rows


def get_monthly_revenue_trend(db: Session) -> List[dict]:
    """
    Recreates the '_bar_cine' worksheet: total ticket revenue and budget
    per calendar month, used to drive the executive dashboard's revenue
    vs. budget chart.
    """
    screenings = _all_screenings(db)
    groups: dict[str, list[Screening]] = defaultdict(list)
    for s in screenings:
        groups[s.show_date.strftime("%Y-%m")].append(s)

    trend = []
    for month, items in sorted(groups.items()):
        trend.append(
            {
                "month": month,
                "ticket_revenue": round(sum(i.gross_revenue for i in items), 2),
                "budget": round(sum(i.budgeted_revenue for i in items), 2),
            }
        )
    return trend
