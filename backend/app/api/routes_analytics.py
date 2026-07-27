"""
API routes for the Executive Summary and Genre Monthly analytics reports.
"""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ExecutiveSummary, GenreMonthlyRow
from app.services import analytics_service as svc

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/executive-summary", response_model=ExecutiveSummary)
def executive_summary(db: Session = Depends(get_db)):
    return svc.get_executive_summary(db)


@router.get("/genre-monthly", response_model=List[GenreMonthlyRow])
def genre_monthly(db: Session = Depends(get_db)):
    return svc.get_genre_monthly_rollup(db)


@router.get("/monthly-revenue-trend")
def monthly_revenue_trend(db: Session = Depends(get_db)):
    return svc.get_monthly_revenue_trend(db)
