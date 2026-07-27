"""
ORM models describing the cinema box-office domain.

Entity design was reverse-engineered from the source workbook's
Screening_Log sheet, with Screen and Genre normalised into their own
lookup tables (the spreadsheet repeated these values as free text on
every row).
"""
from __future__ import annotations

import enum

from sqlalchemy import (
    Column,
    Date,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class CustomerType(str, enum.Enum):
    GENERAL_PUBLIC = "General Public"
    STUDENT = "Student"
    SENIOR = "Senior"
    MEMBER = "Member"
    CARER_COMPANION = "Carer + Companion"
    SCHOOL_GROUP = "School Group"


class FormatPremium(str, enum.Enum):
    STANDARD_2D = "Standard 2D"
    THREE_D = "3D"
    IMAX = "IMAX"
    DOLBY_ATMOS = "Dolby Atmos"
    FOUR_DX = "4DX"


class Screen(Base):
    """A physical auditorium. Capacity is fixed per screen."""

    __tablename__ = "screens"

    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)
    seat_capacity = Column(Integer, nullable=False)
    screen_type = Column(String(32), nullable=False, default="Standard")

    screenings = relationship("Screening", back_populates="screen")

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Screen {self.name} cap={self.seat_capacity}>"


class Genre(Base):
    """Film genre lookup table."""

    __tablename__ = "genres"

    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)

    screenings = relationship("Screening", back_populates="genre")

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Genre {self.name}>"


class Screening(Base):
    """
    A single scheduled showing of a film. Mirrors one row of the
    Screening_Log worksheet.
    """

    __tablename__ = "screenings"
    __table_args__ = (UniqueConstraint("screening_code", name="uq_screening_code"),)

    id = Column(Integer, primary_key=True)
    screening_code = Column(String(32), nullable=False, index=True)
    show_date = Column(Date, nullable=False, index=True)
    show_time = Column(String(8), nullable=False)

    genre_id = Column(Integer, ForeignKey("genres.id"), nullable=False)
    screen_id = Column(Integer, ForeignKey("screens.id"), nullable=False)

    film_title = Column(String(128), nullable=False)

    seat_capacity = Column(Integer, nullable=False)
    tickets_sold = Column(Integer, nullable=False)
    gross_revenue = Column(Float, nullable=False)
    budgeted_revenue = Column(Float, nullable=False)
    avg_ticket_price = Column(Float, nullable=False)

    customer_type = Column(Enum(CustomerType), nullable=False)
    format_premium = Column(Enum(FormatPremium), nullable=False)
    notes = Column(Text, nullable=True)

    genre = relationship("Genre", back_populates="screenings")
    screen = relationship("Screen", back_populates="screenings")

    @property
    def occupancy_pct(self) -> float:
        """
        Occupancy = Tickets Sold / Seat Capacity.

        Mirrors Screening_Log column K:
            =IFERROR(H2/G2,0)
        """
        if not self.seat_capacity:
            return 0.0
        return self.tickets_sold / self.seat_capacity

    @property
    def revenue_variance(self) -> float:
        """Gross revenue minus budgeted revenue for this screening."""
        return self.gross_revenue - self.budgeted_revenue

    @property
    def estimated_concession_revenue(self) -> float:
        """Estimated F&B revenue at 28% of ticket revenue (see config)."""
        from app.config import settings

        return self.gross_revenue * settings.concession_revenue_ratio

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Screening {self.screening_code} {self.film_title}>"
