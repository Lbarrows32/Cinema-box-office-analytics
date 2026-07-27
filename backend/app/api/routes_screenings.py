"""
API routes for Screening CRUD operations.
"""
from __future__ import annotations

import datetime as dt
import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Screening
from app.schemas import ScreeningCreate, ScreeningOut, ScreeningUpdate
from app.services import screening_service as svc

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/screenings", tags=["Screenings"])


def _to_out(screening: Screening) -> ScreeningOut:
    return ScreeningOut(
        id=screening.id,
        screening_code=screening.screening_code,
        show_date=screening.show_date,
        show_time=screening.show_time,
        genre=screening.genre.name,
        screen_name=screening.screen.name,
        film_title=screening.film_title,
        seat_capacity=screening.seat_capacity,
        tickets_sold=screening.tickets_sold,
        gross_revenue=screening.gross_revenue,
        budgeted_revenue=screening.budgeted_revenue,
        avg_ticket_price=screening.avg_ticket_price,
        customer_type=screening.customer_type,
        format_premium=screening.format_premium,
        notes=screening.notes,
        occupancy_pct=round(screening.occupancy_pct, 4),
        revenue_variance=round(screening.revenue_variance, 2),
        estimated_concession_revenue=round(screening.estimated_concession_revenue, 2),
    )


@router.get("", response_model=List[ScreeningOut])
def list_screenings(
    genre: Optional[str] = None,
    screen_name: Optional[str] = None,
    date_from: Optional[dt.date] = None,
    date_to: Optional[dt.date] = None,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    items = svc.list_screenings(
        db,
        genre=genre,
        screen_name=screen_name,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )
    return [_to_out(i) for i in items]


@router.get("/{screening_id}", response_model=ScreeningOut)
def get_screening(screening_id: int, db: Session = Depends(get_db)):
    try:
        screening = svc.get_screening(db, screening_id)
    except svc.ScreeningNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _to_out(screening)


@router.post("", response_model=ScreeningOut, status_code=status.HTTP_201_CREATED)
def create_screening(payload: ScreeningCreate, db: Session = Depends(get_db)):
    try:
        screening = svc.create_screening(db, payload)
    except svc.DuplicateScreeningCodeError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return _to_out(screening)


@router.patch("/{screening_id}", response_model=ScreeningOut)
def update_screening(
    screening_id: int, payload: ScreeningUpdate, db: Session = Depends(get_db)
):
    try:
        screening = svc.update_screening(db, screening_id, payload)
    except svc.ScreeningNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _to_out(screening)


@router.delete("/{screening_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_screening(screening_id: int, db: Session = Depends(get_db)):
    try:
        svc.delete_screening(db, screening_id)
    except svc.ScreeningNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return None
