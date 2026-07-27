"""
Shared pytest fixtures: an isolated in-memory SQLite database per test,
plus a FastAPI TestClient wired to that database.
"""
from __future__ import annotations

import datetime as dt

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import CustomerType, FormatPremium, Genre, Screen, Screening


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    from fastapi.testclient import TestClient

    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_screening(
    db_session,
    *,
    code: str,
    genre: str,
    screen: str,
    capacity: int,
    tickets: int,
    revenue: float,
    budget: float,
    ticket_price: float,
    customer_type: CustomerType = CustomerType.GENERAL_PUBLIC,
    show_date: dt.date = dt.date(2024, 1, 15),
) -> Screening:
    g = db_session.query(Genre).filter_by(name=genre).first()
    if g is None:
        g = Genre(name=genre)
        db_session.add(g)
        db_session.flush()

    s = db_session.query(Screen).filter_by(name=screen).first()
    if s is None:
        s = Screen(name=screen, seat_capacity=capacity)
        db_session.add(s)
        db_session.flush()

    screening = Screening(
        screening_code=code,
        show_date=show_date,
        show_time="18:00",
        genre_id=g.id,
        screen_id=s.id,
        film_title=f"Film {code}",
        seat_capacity=capacity,
        tickets_sold=tickets,
        gross_revenue=revenue,
        budgeted_revenue=budget,
        avg_ticket_price=ticket_price,
        customer_type=customer_type,
        format_premium=FormatPremium.STANDARD_2D,
    )
    db_session.add(screening)
    db_session.commit()
    return screening
