import datetime as dt

import pytest

from app.models import CustomerType, FormatPremium
from app.schemas import ScreeningCreate, ScreeningUpdate
from app.services import screening_service as svc


def _valid_payload(**overrides) -> ScreeningCreate:
    data = dict(
        screening_code="SCR-TEST-0001",
        show_date=dt.date(2024, 5, 1),
        show_time="19:30",
        genre="Sci-Fi",
        screen_name="Screen 1 – IMAX",
        film_title="Test Film",
        seat_capacity=300,
        tickets_sold=150,
        gross_revenue=2000.0,
        budgeted_revenue=1900.0,
        avg_ticket_price=13.3,
        customer_type=CustomerType.GENERAL_PUBLIC,
        format_premium=FormatPremium.IMAX,
    )
    data.update(overrides)
    return ScreeningCreate(**data)


def test_create_and_get_screening(db_session):
    payload = _valid_payload()
    created = svc.create_screening(db_session, payload)

    fetched = svc.get_screening(db_session, created.id)
    assert fetched.screening_code == "SCR-TEST-0001"
    assert fetched.genre.name == "Sci-Fi"
    assert fetched.screen.name == "Screen 1 – IMAX"
    assert round(fetched.occupancy_pct, 4) == round(150 / 300, 4)


def test_duplicate_screening_code_rejected(db_session):
    svc.create_screening(db_session, _valid_payload())
    with pytest.raises(svc.DuplicateScreeningCodeError):
        svc.create_screening(db_session, _valid_payload())


def test_tickets_sold_cannot_exceed_capacity():
    with pytest.raises(Exception):
        _valid_payload(seat_capacity=100, tickets_sold=150)


def test_update_screening_changes_fields(db_session):
    created = svc.create_screening(db_session, _valid_payload())
    updated = svc.update_screening(
        db_session, created.id, ScreeningUpdate(tickets_sold=200, notes="sold out")
    )
    assert updated.tickets_sold == 200
    assert updated.notes == "sold out"


def test_delete_screening(db_session):
    created = svc.create_screening(db_session, _valid_payload())
    svc.delete_screening(db_session, created.id)
    with pytest.raises(svc.ScreeningNotFoundError):
        svc.get_screening(db_session, created.id)


def test_get_missing_screening_raises(db_session):
    with pytest.raises(svc.ScreeningNotFoundError):
        svc.get_screening(db_session, 9999)
