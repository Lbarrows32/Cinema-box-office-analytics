"""
Service layer for Screening CRUD operations.

Keeps ORM/session concerns out of the API layer and centralises the
lookup-or-create behaviour for Screen and Genre reference data.
"""
from __future__ import annotations

import logging
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Genre, Screen, Screening
from app.schemas import ScreeningCreate, ScreeningUpdate

logger = logging.getLogger(__name__)


class ScreeningNotFoundError(Exception):
    pass


class DuplicateScreeningCodeError(Exception):
    pass


def _get_or_create_genre(db: Session, name: str) -> Genre:
    genre = db.execute(select(Genre).where(Genre.name == name)).scalar_one_or_none()
    if genre is None:
        genre = Genre(name=name)
        db.add(genre)
        db.flush()
        logger.info("Created new genre: %s", name)
    return genre


def _get_or_create_screen(db: Session, name: str, seat_capacity: int) -> Screen:
    screen = db.execute(select(Screen).where(Screen.name == name)).scalar_one_or_none()
    if screen is None:
        screen = Screen(name=name, seat_capacity=seat_capacity)
        db.add(screen)
        db.flush()
        logger.info("Created new screen: %s (capacity=%s)", name, seat_capacity)
    return screen


def list_screenings(
    db: Session,
    *,
    genre: Optional[str] = None,
    screen_name: Optional[str] = None,
    date_from=None,
    date_to=None,
    limit: int = 100,
    offset: int = 0,
) -> Sequence[Screening]:
    stmt = select(Screening).join(Genre).join(Screen)

    if genre:
        stmt = stmt.where(Genre.name == genre)
    if screen_name:
        stmt = stmt.where(Screen.name == screen_name)
    if date_from:
        stmt = stmt.where(Screening.show_date >= date_from)
    if date_to:
        stmt = stmt.where(Screening.show_date <= date_to)

    stmt = stmt.order_by(Screening.show_date).offset(offset).limit(limit)
    return db.execute(stmt).scalars().all()


def get_screening(db: Session, screening_id: int) -> Screening:
    screening = db.get(Screening, screening_id)
    if screening is None:
        raise ScreeningNotFoundError(f"Screening {screening_id} not found")
    return screening


def create_screening(db: Session, payload: ScreeningCreate) -> Screening:
    existing = db.execute(
        select(Screening).where(Screening.screening_code == payload.screening_code)
    ).scalar_one_or_none()
    if existing is not None:
        raise DuplicateScreeningCodeError(
            f"Screening code {payload.screening_code!r} already exists"
        )

    genre = _get_or_create_genre(db, payload.genre)
    screen = _get_or_create_screen(db, payload.screen_name, payload.seat_capacity)

    screening = Screening(
        screening_code=payload.screening_code,
        show_date=payload.show_date,
        show_time=payload.show_time,
        genre_id=genre.id,
        screen_id=screen.id,
        film_title=payload.film_title,
        seat_capacity=payload.seat_capacity,
        tickets_sold=payload.tickets_sold,
        gross_revenue=payload.gross_revenue,
        budgeted_revenue=payload.budgeted_revenue,
        avg_ticket_price=payload.avg_ticket_price,
        customer_type=payload.customer_type,
        format_premium=payload.format_premium,
        notes=payload.notes,
    )
    db.add(screening)
    db.commit()
    db.refresh(screening)
    logger.info("Created screening %s", screening.screening_code)
    return screening


def update_screening(db: Session, screening_id: int, payload: ScreeningUpdate) -> Screening:
    screening = get_screening(db, screening_id)
    data = payload.model_dump(exclude_unset=True)

    if "genre" in data:
        genre = _get_or_create_genre(db, data.pop("genre"))
        screening.genre_id = genre.id
    if "screen_name" in data:
        name = data.pop("screen_name")
        capacity = data.get("seat_capacity", screening.seat_capacity)
        screen = _get_or_create_screen(db, name, capacity)
        screening.screen_id = screen.id

    for field, value in data.items():
        setattr(screening, field, value)

    db.commit()
    db.refresh(screening)
    logger.info("Updated screening %s", screening.screening_code)
    return screening


def delete_screening(db: Session, screening_id: int) -> None:
    screening = get_screening(db, screening_id)
    db.delete(screening)
    db.commit()
    logger.info("Deleted screening id=%s", screening_id)
